<!--
SPDX-FileCopyrightText: 2026 7Severian
SPDX-License-Identifier: CC-BY-SA-4.0
-->

# Fork-Setup: Stand, Baseline, Toolchain

Stand dieser Datei: Setup-Durchlauf in der Cloud-Session. Alles hier ist entweder
**verifiziert** (in der Session ausgeführt/gelesen) oder ausdrücklich als *nicht verifiziert*
markiert.

## 1. Repo- und Branch-Stand

| Punkt | Ergebnis |
|---|---|
| Fork | `https://github.com/7Severian/7os` (`origin`), war beim Start identisch mit `upstream/main` (`840348c7`) |
| Klon | war flach (22 Commits); mit `git fetch upstream --unshallow` vervollständigt (2374 Commits) – sonst gibt es keine Merge-Basis zu den PR-Ständen |
| Remote `upstream` | `https://github.com/InfiniTimeOrg/InfiniTime`, `git fetch upstream --tags` ok |
| Tag `1.16.1` | **vorhanden** (`e172b9b3`, 2026‑07‑05). `main` liegt 30 Commits davor (u. a. Multi-Alarm `5f2d5668`, AI-Policy, GCC‑15.3‑Umstellung) |
| Submodule | `arduinoFFT`, `littlefs` (v2.4.1), `lvgl` (v7.11.0+57) initialisiert; identische SHAs auf 1.16.1 und `main` |
| Arbeitsbranch | `claude/cool-hypatia-ey0rrs`, abgezweigt von Tag `1.16.1` |

### Branch-Strategie (Vorschlag, lokal angelegt)

```
upstream/main ──ff──▶ main            reiner Spiegel, nie committen
1.16.1 (Tag)  ──────▶ 7os/dev         Integrationsbranch, trägt Fork-Doku + Tools
                       └─ feature/health-core, feature/sleep, feature/workout, …
```

* `main` folgt `upstream/main` nur per Fast-Forward. Damit ist jeder Upstream-Diff ein sauberer `git diff main..7os/dev`.
* Feature-Branches basieren auf **Release-Tags**, nicht auf `main`: ein Tag ist ein getesteter Stand, `main` kann zwischen Releases brechen. Pro neuem Upstream-Release: `git rebase --onto <neuer-tag> <alter-tag> feature/*`, danach `7os/dev` neu zusammensetzen. Aktivieren: `git config rerere.enabled true`.
* Gestapelte Features (Smart-Wake baut auf Sleep, Sleep auf Core) werden als Kette gerebased, nicht gemergt.
* Gepusht wird in dieser Session nur auf den Session-Branch; `main` wird nie angefasst. Zusätzliche Branches (`7os/dev`, `feature/*`) liegen bisher nur lokal – zum Pushen brauche ich deine Freigabe.

## 2. Toolchain – was tatsächlich vorhanden ist

| Werkzeug | Status |
|---|---|
| `cmake` 3.28.3, `ninja` 1.11.1, `git`, Host-`g++`, Node 22, Python 3 | vorhanden |
| Python `click`, `cryptography`, `pillow` | vorhanden |
| Python `cbor`, `intelhex`, `adafruit-nrfutil` | **fehlt** (PyPI ist erreichbar → per `pip`) |
| `lv_font_conv` | per `npm install lv_font_conv@1.5.2` erreichbar (npm-Registry ok) |
| **`arm-none-eabi-gcc`** | **fehlt** |
| **nRF5 SDK 15.3.0** | **fehlt** |
| Docker | nur Client; **kein Daemon** (`/var/run/docker.sock` fehlt) |

### Was das Projekt (Tag 1.16.1) erwartet – aus `doc/buildAndProgram.md` und `docker/build.sh`

* Compiler: **GNU Arm Embedded 10.3‑2021.10** (`gcc-arm-none-eabi-10.3-2021.10`)
  `https://developer.arm.com/-/media/Files/downloads/gnu-rm/10.3-2021.10/gcc-arm-none-eabi-10.3-2021.10-x86_64-linux.tar.bz2`
* SDK: **nRF5 SDK 15.3.0 (`nRF5_SDK_15.3.0_59ac345`)**
  `https://nsscprodmedia.blob.core.windows.net/prod/software-and-other-downloads/sdks/nrf5/binaries/nrf5sdk153059ac345.zip`
* Hinweis: `main` erwartet bereits GCC 15.3 – wer später auf einen neuen Release rebased, wechselt die Toolchain mit. Flash-Zahlen sind **nur innerhalb derselben Compiler-Version vergleichbar**.

### Netzwerk-Blocker (HTTP 403 vom Egress-Proxy)

**Stand Runde 2:** Freigabe von `developer.arm.com`, `nsscprodmedia.blob.core.windows.net` und `codeberg.org` ist vom Nutzer zugesagt, aber noch nicht wirksam (Test: HTTP 000). Die Tabelle gilt bis zur Bestätigung unverändert. `github.com`-HTML/API bleibt gesperrt und ist nach der neuen Strategie (ARCHITECTURE.md §U) nachrangig.

| Domain | wofür | Pflicht? |
|---|---|---|
| `developer.arm.com` | ARM-GCC 10.3 | **ja** (Firmware-Build) |
| `nsscprodmedia.blob.core.windows.net` | nRF5 SDK 15.3.0 | **ja** (Firmware-Build) |
| `codeberg.org` | Gadgetbridge-Hauptrepo, `Gadgetbridge-infinisleep-tracking` | für die GB-Recherche |
| `github.com` (HTML) und `api.github.com` | PR-Diskussionen/Reviews von InfiniTime #2174, #2304, Projekt-Board | für die „warum nicht gemergt"-Frage |

Der Docker-Fallback scheitert an denselben Hosts (die `Dockerfile`-Schritte `GetGcc`/`GetNrfSdk` laden von den beiden Pflicht-Domains, zusätzlich `deb.nodesource.com`) und bräuchte einen laufenden Daemon. Ich habe keine Mirror-/apt-Umgehung versucht.

### Setup-Script-Zeilen für dein Environment

Nach Freigabe der beiden Pflicht-Domains:

```bash
apt-get install -y libsdl2-dev xvfb xdotool libpng-dev
pip install cbor intelhex adafruit-nrfutil
npm install -g lv_font_conv@1.5.2
mkdir -p /opt && cd /opt
curl -fsSL https://developer.arm.com/-/media/Files/downloads/gnu-rm/10.3-2021.10/gcc-arm-none-eabi-10.3-2021.10-x86_64-linux.tar.bz2 | tar -xj
curl -fsSL -o /tmp/nrf.zip https://nsscprodmedia.blob.core.windows.net/prod/software-and-other-downloads/sdks/nrf5/binaries/nrf5sdk153059ac345.zip && unzip -q /tmp/nrf.zip -d /opt && rm /tmp/nrf.zip
```

Die ersten drei Zeilen (InfiniSim headless + Python/npm-Tools) funktionieren schon jetzt; die Session-Installation geht beim nächsten Start verloren.

Configure/Build danach (nicht ausgeführt, siehe unten):

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release \
  -DARM_NONE_EABI_TOOLCHAIN_PATH=/opt/gcc-arm-none-eabi-10.3-2021.10 \
  -DNRF5_SDK_PATH=/opt/nRF5_SDK_15.3.0_59ac345 -DBUILD_DFU=1 -DBUILD_RESOURCES=1
cmake --build build --target pinetime-mcuboot-app -j4
```

## 3. Firmware-Build: **nicht gelaufen** (blockiert)

Es gibt in dieser Session **keine selbst gebaute DFU-Datei**. Ohne GCC 10.3 und SDK 15.3.0 kann ich nicht bauen, und ein Build mit einer anderen Compiler-Version (z. B. aus apt) würde die Baseline-Zahlen verfälschen und SDK 15.3.0 gibt es ohnehin nur bei Nordic.

### Baseline (Referenz, **kein** eigener Build)

Ich habe das offizielle Release-Artefakt `pinetime-mcuboot-app-dfu-1.16.1.zip` von der GitHub-Release-Seite geladen (Standard-App-/Watchface-Liste, offizielle Toolchain) und daraus die Flash-Größe gelesen. RAM lässt sich aus einem Binary **nicht** ableiten (`.bss`/Heap stehen nur in der Map-Datei).

| Größe | Wert | Quelle |
|---|---|---|
| App-Slot (Primary) | 475 136 B (464 KiB), `0x8000–0x7C000` | `gcc_nrf52-mcuboot.ld`, `imgtool … --slot-size 475136` |
| Nutzbar für Code+RO-Daten (`APP_SIZE`) | 474 632 B | Linkerskript (Slot − Header 0x20 − Trailer 0x1B0 − TLV 0x28) |
| Offizielles 1.16.1-Image | 386 248 B (inkl. 32 B Header, ~40 B TLV) → Anwendung ≈ 386 176 B | `.bin` aus dem DFU-Zip |
| **Freier Flash (Headroom)** | **≈ 88 456 B ≈ 86 KiB (18,6 %)** | Differenz |
| RAM gesamt | 65 536 B; `.data`+`.bss` statisch, Rest = FreeRTOS-Heap (`heap_4_infinitime.c` nimmt `__HeapLimit…__StackLimit`) | `nrf_common.ld` |
| RAM Baseline `.data`/`.bss`/freier Heap | **unbekannt bis zum ersten eigenen Build** (`arm-none-eabi-size` auf `pinetime-mcuboot-app.out`; Laufzeit-Heap steht in der SystemInfo-App) | – |

Bottom-up-Bausteine aus dem Quelltext (nur Teilsumme, keine Baseline): LVGL-Pool 14 KiB (`LV_MEM_SIZE`), Display-Puffer 2 × 240 × 4 × 2 B = 3,75 KiB, Task-Stacks (Worte → Bytes ×4): displayapp 800 w = 3,2 KB, Heartrate 500 w = 2 KB, MAIN 350 w = 1,4 KB, Timer 300 w = 1,2 KB, Logger 200 w = 0,8 KB; PPG-Puffer ≈ 0,85 KB.

## 4. InfiniSim

* Baubar und lauffähig: **ja**. Wichtig: InfiniSim `master` passt nur zu Upstream-`main` (der Bau bricht an API-Änderungen, z. B. am Notification-Typ in `main.cpp`). Für 1.16.1 gibt es den InfiniSim-Tag **`v1.16.1`**; gebaut mit `-DInfiniTime_DIR=/home/user/7os`.
* Headless: **ja**, unter `Xvfb` + `xdotool`. Screenshots entstehen über die InfiniSim-Taste `i` (PNG aus dem LVGL-Framebuffer – der X-Root-Screenshot bleibt schwarz, der Weg ist daher *nicht* `import -window root`).
* Stolperstellen (gelöst in `tools/fork/sim-screenshot.sh`): InfiniSim pollt `SDL_GetMouseState`/`GetKeyboardState` einmal pro Frame – ein sofortiges Press+Release von `xdotool` geht verloren, daher Tasten ≥ 250 ms halten; der Simulator bootet erst nach den ersten Eingaben fertig; Screenshot-Dateinamen haben 1‑s-Auflösung.
* Verifiziert: Watchface-Screenshot und ein Wisch nach oben (App-Launcher) wurden als PNG erzeugt und angesehen.
* **Grenze:** InfiniSim ersetzt `HeartRateController`, `HeartRateTask` und andere Teile durch eigene Stand-ins (`sim/…`), kompiliert `src/displayapp/screens/*.cpp` per Glob (nur diese Ebene + `settings/`), aber `src/components/**` über eine **explizite Dateiliste**. Konsequenzen für den Plan: (1) neue Screens flach nach `src/displayapp/screens/` legen, (2) neue Controller-Dateien brauchen einen Patch an InfiniSim (separates Repo; geplant als `tools/fork/infinisim-fork.patch`, siehe ARCHITECTURE §10), (3) Algorithmen als reine C++-Module ohne FreeRTOS testen wir als Host-Unit-Tests, nicht im Simulator.

Nutzung:

```bash
tools/fork/sim-screenshot.sh /pfad/zu/InfiniSim/build /pfad/zu/ausgabe shot swipe-up shot
```

## 5. Was ich selbst prüfen kann und was nicht

| Prüfbar in der Cloud | Nur lokal (du) | Nur auf Hardware |
|---|---|---|
| Host-Unit-Tests der reinen Logik, InfiniSim-Screenshots (Layout, Zustandsautomat) – **nach** Freigabe der Domains auch der Firmware-Build, Flash-/RAM-Zahlen, DFU-Datei | Interaktives Bedienen, Gefühl/Animation, Vibrationsmuster per Taste `m`/`M` nur grob | Sensorik (BMA425, HRS3300), Akkulaufzeit, SPI-Flash im Dauerbetrieb, BLE/GB-Sync, Vibration, Boot/Validate |
