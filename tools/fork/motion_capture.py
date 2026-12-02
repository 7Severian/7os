#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 7Severian
# SPDX-License-Identifier: GPL-3.0-or-later
"""Record labelled raw accelerometer runs from an unmodified InfiniTime 1.16.1.

Uses the stock Motion service (UUIDs 0003xxxx-78fc-48fe-8e23-433b3a1942d0):
  00030001  step count, u32 little endian, read + notify
  00030002  accelerometer x,y,z, 3 x int16 little endian, notify
            (sent from SystemTask every 100 ms, but only when the triple changed)

Limits (see doc/fork/CALIBRATION.md): timestamps are the host receive time and
carry BLE jitter; samples are point-sampled at 10 Hz (that is exactly what the
firmware's own polling path sees); no sample is sent when x, y and z are all
unchanged. Gadgetbridge or any other client must be disconnected first.

Commands:
  scan                      list nearby devices
  record  --address ...     record one run (labels via options), Enter = count marker
  check   FILE.csv          quick quality report of a recorded run
"""
import argparse
import asyncio
import csv
import json
import os
import statistics
import struct
import sys
import time

STEP_UUID = "00030001-78fc-48fe-8e23-433b3a1942d0"
ACC_UUID = "00030002-78fc-48fe-8e23-433b3a1942d0"

SCHEMA_VERSION = 1
GAITS = ["walk", "run", "stairs_up", "stairs_down", "none"]
PACES = ["slow", "normal", "fast", "metronome", "n/a"]
ARMS = ["swing", "pocket", "carry_bag", "hold_phone", "push_cart", "rail", "crossed", "typing", "other", "n/a"]
WRISTS = ["left", "right"]
# negative controls: gait=none plus one of these
NEGATIVES = ["sit_still", "typing", "dishwasher_cups", "toothbrush", "talking_gesturing", "car_passenger", "cooking", "other", "n/a"]


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    sc = sub.add_parser("scan")
    sc.add_argument("--seconds", type=float, default=8.0)

    r = sub.add_parser("record")
    r.add_argument("--address", required=True, help="BLE address (Linux: MAC) of the watch")
    r.add_argument("--run-id", required=True, help="unique id, e.g. R001")
    r.add_argument("--out-dir", default="runs")
    r.add_argument("--gait", required=True, choices=GAITS)
    r.add_argument("--pace", default="n/a", choices=PACES)
    r.add_argument("--metronome-spm", type=int, default=0, help="metronome steps per minute (0 = none)")
    r.add_argument("--arm", required=True, choices=ARMS)
    r.add_argument("--wrist", required=True, choices=WRISTS)
    r.add_argument("--negative", default="n/a", choices=NEGATIVES, help="for gait=none")
    r.add_argument("--surface", default="", help="e.g. pavement, treadmill, track, stairs")
    r.add_argument("--note", default="")
    r.add_argument("--max-seconds", type=float, default=0.0, help="stop automatically (0 = until 'q' + Enter)")

    c = sub.add_parser("check")
    c.add_argument("file")
    return p.parse_args(argv)


async def cmd_scan(args):
    from bleak import BleakScanner
    devices = await BleakScanner.discover(timeout=args.seconds)
    for d in sorted(devices, key=lambda d: d.name or ""):
        print(f"{d.address}  {d.name}")


class Recorder:
    def __init__(self, path):
        self.t0 = time.monotonic_ns()
        self.f = open(path, "w", newline="", buffering=1)
        self.w = csv.writer(self.f)
        self.w.writerow(["t_ns", "kind", "a", "b", "c"])
        self.n_acc = 0
        self.last_steps = None

    def now(self):
        return time.monotonic_ns() - self.t0

    def on_acc(self, _handle, data):
        t = self.now()
        if len(data) != 6:
            self.w.writerow([t, "event", f"bad_acc_len_{len(data)}", "", ""])
            return
        x, y, z = struct.unpack("<hhh", data)
        self.w.writerow([t, "acc", x, y, z])
        self.n_acc += 1

    def on_steps(self, _handle, data):
        t = self.now()
        if len(data) >= 4:
            self.last_steps = struct.unpack("<I", data[:4])[0]
            self.w.writerow([t, "steps", self.last_steps, "", ""])

    def mark(self, name):
        self.w.writerow([self.now(), "mark", name, "", ""])

    def event(self, name):
        self.w.writerow([self.now(), "event", name, "", ""])

    def close(self):
        self.f.close()


async def read_steps(client):
    try:
        data = await client.read_gatt_char(STEP_UUID)
        return struct.unpack("<I", bytes(data[:4]))[0]
    except Exception as e:  # characteristic not readable or link problem
        print(f"note: could not read chip step count: {e}", file=sys.stderr)
        return None


async def stdin_lines():
    loop = asyncio.get_running_loop()
    q = asyncio.Queue()

    def on_ready():
        line = sys.stdin.readline()
        q.put_nowait(line.strip())

    loop.add_reader(sys.stdin.fileno(), on_ready)
    return q, lambda: loop.remove_reader(sys.stdin.fileno())


async def cmd_record(args):
    from bleak import BleakClient
    os.makedirs(args.out_dir, exist_ok=True)
    base = os.path.join(args.out_dir, args.run_id)
    if os.path.exists(base + ".csv"):
        sys.exit(f"{base}.csv exists, refusing to overwrite")

    meta = {
        "schema": SCHEMA_VERSION,
        "run_id": args.run_id,
        "start_wall_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "gait": args.gait,
        "pace": args.pace,
        "metronome_spm": args.metronome_spm,
        "arm": args.arm,
        "wrist": args.wrist,
        "negative": args.negative,
        "surface": args.surface,
        "note": args.note,
        "firmware": "unmodified 1.16.1 (assumed, not read from the device)",
        "source": "BLE motion service notify, host receive time",
        "true_steps": None,
        "true_steps_basis": None,
        "chip_steps_start": None,
        "chip_steps_end": None,
        "count_segments_ns": [],
        "completed": False,
    }
    rec = Recorder(base + ".csv")
    print(f"connecting to {args.address} ...")
    try:
        async with BleakClient(args.address, disconnected_callback=lambda _c: rec.event("disconnected")) as client:
            meta["chip_steps_start"] = await read_steps(client)
            await client.start_notify(ACC_UUID, rec.on_acc)
            await client.start_notify(STEP_UUID, rec.on_steps)
            q, stop_reader = await stdin_lines()
            print("recording. Enter = toggle COUNT segment (start/stop counting your steps), 'q' + Enter = finish.")
            if args.max_seconds:
                print(f"auto stop after {args.max_seconds:.0f} s")
            counting = False
            seg_start = 0
            deadline = time.monotonic() + args.max_seconds if args.max_seconds else None
            try:
                while client.is_connected:
                    timeout = None if deadline is None else max(0.0, deadline - time.monotonic())
                    try:
                        line = await asyncio.wait_for(q.get(), timeout=timeout if timeout is not None else 1.0)
                    except asyncio.TimeoutError:
                        if deadline is not None and time.monotonic() >= deadline:
                            break
                        continue
                    if line.lower() == "q":
                        break
                    counting = not counting
                    if counting:
                        seg_start = rec.now()
                        rec.mark("count_start")
                        print("  count segment STARTED")
                    else:
                        rec.mark("count_stop")
                        meta["count_segments_ns"].append([seg_start, rec.now()])
                        print("  count segment STOPPED")
            finally:
                stop_reader()
            if counting:
                rec.mark("count_stop")
                meta["count_segments_ns"].append([seg_start, rec.now()])
            if client.is_connected:
                meta["chip_steps_end"] = await read_steps(client)
                await client.stop_notify(ACC_UUID)
                await client.stop_notify(STEP_UUID)
    finally:
        rec.close()

    meta["samples_acc"] = rec.n_acc
    meta["completed"] = True
    ans = input("true steps you counted (empty = none; for metronome runs leave empty): ").strip()
    if ans:
        meta["true_steps"] = int(ans)
        basis = input("counted over: [s]egments you marked / [w]hole run (s/w): ").strip().lower()
        meta["true_steps_basis"] = "segments" if basis.startswith("s") else "whole_run"
    with open(base + ".json", "w") as f:
        json.dump(meta, f, indent=2)
    print(f"wrote {base}.csv and {base}.json")
    check_file(base + ".csv")


def check_file(path):
    t, xyz, steps, marks, events = [], [], [], [], []
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            tn = int(row["t_ns"])
            if row["kind"] == "acc":
                t.append(tn / 1e9)
                xyz.append((int(row["a"]), int(row["b"]), int(row["c"])))
            elif row["kind"] == "steps":
                steps.append((tn / 1e9, int(row["a"])))
            elif row["kind"] == "mark":
                marks.append((tn / 1e9, row["a"]))
            else:
                events.append((tn / 1e9, row["a"]))
    if len(t) < 3:
        print("too few samples")
        return
    dur = t[-1] - t[0]
    dts = [b - a for a, b in zip(t, t[1:])]
    big = [d for d in dts if d > 0.15]
    mag = [(x * x + y * y + z * z) ** 0.5 for x, y, z in xyz]
    print(f"{path}")
    print(f"  samples {len(t)} in {dur:.1f} s -> {len(t) / dur:.2f} /s (nominal 10 /s, fewer if values repeat)")
    print(f"  inter-arrival ms: median {statistics.median(dts) * 1e3:.0f}, p95 {sorted(dts)[int(0.95 * len(dts))] * 1e3:.0f}, max {max(dts) * 1e3:.0f}")
    print(f"  gaps > 150 ms: {len(big)} ({100 * len(big) / len(dts):.1f} %), time inside them {sum(big):.1f} s")
    print(f"  |a| mean {statistics.mean(mag):.0f}, sd {statistics.pstdev(mag):.0f} (1 g = 1024)")
    if steps:
        print(f"  chip step notifications: {len(steps)}, last value {steps[-1][1]}")
    print(f"  marks: {marks}")
    if events:
        print(f"  events: {events}")


def main(argv):
    args = parse_args(argv)
    if args.cmd == "check":
        check_file(args.file)
    elif args.cmd == "scan":
        asyncio.run(cmd_scan(args))
    else:
        asyncio.run(cmd_record(args))


if __name__ == "__main__":
    main(sys.argv[1:])
