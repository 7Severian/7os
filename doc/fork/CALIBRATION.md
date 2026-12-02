<!--
SPDX-FileCopyrightText: 2026 7Severian
SPDX-License-Identifier: CC-BY-SA-4.0
-->

# Kalibrierläufe für den Kadenz-Schätzer (ohne Build, ohne eigene Firmware)

Ziel: gekennzeichnete Referenzläufe aufzeichnen, solange der Firmware-Build noch blockiert ist. Sie dienen (1) dem Offline-Vergleich Autokorrelation vs. FFT (ARCHITECTURE.md §1.8), (2) der Frage, ob die Periodizitäts-Schwelle Gehen von Armbewegungen trennt (§A4), (3) als Referenz für den Fehler des Chip-Schrittzählers.

## Was das Skript tut und was nicht

`tools/fork/motion_capture.py` verbindet sich per BLE mit der **unveränderten** Uhr und abonniert den eingebauten Motion-Service (`00030002-78fc-48fe-8e23-433b3a1942d0`, XYZ als 3 × int16; `00030001-…` Schrittzähler, u32). Die Firmware sendet XYZ aus dem `SystemTask` alle 100 ms, **nur wenn sich die Werte geändert haben** (`MotionController::Update`).

**Nicht getestet gegen echte Hardware** – ich habe nur Syntax, Argumente und die Auswertung an synthetischen Daten geprüft (die Cloud-Session hat kein BLE). Erwarte beim ersten Lauf Anpassungen und melde mir die Fehlermeldung wörtlich.

Grenzen der Daten **[A]**:

* **10 Hz Punktabtastung** – genau das Signal, das auch der Firmware-Pfad sieht. Die Frage, ob ein FIFO mit Anti-Alias-Filter besser ist, **kann mit diesen Läufen nicht beantwortet werden** (dafür braucht es 100-Hz-Aufnahmen, §1.8 „FIFO").
* **Zeitstempel = Empfangszeit am PC** mit BLE-Jitter; Aussetzer möglich (Paketverlust, identische Werte werden nicht gesendet). Gut für Algorithmen-Vergleich, nicht für Zeitpräzision. Das Skript meldet Lücken (`check`).
* Das Display darf ausgehen; die Notifications laufen weiter (`SystemTask` unabhängig vom Display, §A1).
* **Gadgetbridge/Handy-BLE aus**, sonst blockiert die zweite Verbindung (die Uhr hat eine Verbindung).
* Zeitstempel in der Datei sind relativ zum Start; `start_wall_utc` in der Meta-Datei verrät, wann du unterwegs warst – vor einem Teilen entfernen, falls das stört.

## Aufruf

```bash
python3 -m venv ~/venv-pt && ~/venv-pt/bin/pip install bleak
```

```bash
~/venv-pt/bin/python tools/fork/motion_capture.py scan
```

```bash
~/venv-pt/bin/python tools/fork/motion_capture.py record --address AA:BB:CC:DD:EE:FF --run-id R001 \
    --gait walk --pace metronome --metronome-spm 120 --arm swing --wrist left --surface pavement
```

* **Enter** = Zähl-Segment starten/stoppen (nur zwischen diesen Marken zählst du deine Schritte bzw. gilt die Metronom-Kadenz).
* **`q` + Enter** = Lauf beenden. Danach fragt das Skript nach deiner gezählten Schrittzahl und schreibt `runs/R001.csv` + `runs/R001.json` und eine Kurzauswertung.
* Qualität einer Datei später prüfen: `motion_capture.py check runs/R001.csv`.
* Die Uhr trägst du **am gewohnten Handgelenk**; `--wrist` entsprechend. Während der ganzen Serie dieselbe Uhr-Position/Armband-Festigkeit.

## Label-Schema (`R###.json`, Schema-Version 1)

| Feld | Werte | Bedeutung |
|---|---|---|
| `run_id` | `R001`… | eindeutig, fortlaufend |
| `gait` | `walk`, `run`, `stairs_up`, `stairs_down`, `none` | Gehart; `none` = Negativkontrolle |
| `pace` | `slow`, `normal`, `fast`, `metronome`, `n/a` | Tempo; `metronome` = Kadenz vorgegeben |
| `metronome_spm` | Zahl (0 = keiner) | Schritte/min des Metronoms (**Schritte**, nicht Stride) |
| `arm` | `swing`, `pocket`, `carry_bag`, `hold_phone`, `push_cart`, `rail`, `crossed`, `typing`, `other`, `n/a` | Armhaltung der Uhr-Seite |
| `wrist` | `left`, `right` | Handgelenk mit der Uhr |
| `negative` | `sit_still`, `typing`, `dishwasher_cups`, `toothbrush`, `talking_gesturing`, `car_passenger`, `cooking`, `other`, `n/a` | nur bei `gait=none` |
| `surface` | Freitext | Pflaster, Laufband, Bahn, Treppe … |
| `note` | Freitext | Schuhe, Gepäck, Besonderheiten |
| `true_steps` | Zahl | **von dir gezählte** Schritte (bei Negativkontrollen **0** eintragen); leer bei Metronom-Läufen |
| `true_steps_basis` | `segments` / `whole_run` | gezählt nur in den Enter-Segmenten oder im ganzen Lauf |
| `count_segments_ns` | Liste | automatisch aus den Enter-Marken |
| `chip_steps_start` / `chip_steps_end` | Zahl | Schrittzähler der Uhr vor/nach dem Lauf (Tageswert) |

**Wahrheit hat zwei Formen:** (a) **Metronom** = bekannte Kadenz (Wahrheit für den Schätzer; nimm eine Metronom-App mit Kopfhörern, gehe/laufe im Takt, Dauer ≥ 120 s, die ersten/letzten ~15 s lasse ich bei der Auswertung weg); (b) **gezählte Schritte** (Wahrheit für den Fehler des Chip-Zählers): **höchstens ~100–150 Schritte pro Segment**, laut mitzählen oder Handzähler. Beide gleichzeitig, wo es geht (Metronom *und* mitzählen in einem 100-Schritt-Segment).

## Welche Läufe ich brauche

**Mindestsatz (12 Läufe, ≈ 40 min) – falls du wenig Zeit hast:** A: 80, 100, 120, 140, 160, 180 spm; B: normal und fast gezählt; E: `dishwasher_cups`, `typing`, `sit_still`, `car_passenger` (oder `talking_gesturing`).

**Vollsatz (≈ 30 Läufe, ≈ 90 min, am besten auf zwei Tage verteilt):**

| Gruppe | Läufe | Zweck |
|---|---|---|
| **A Kadenz-Leiter** (Armschwung frei, `swing`) | Metronom 60, 80, 100, 120, 140, 160, 180, 200, 220 spm, je ≥ 120 s (≤ 130 spm Gehen, ab ~150 Laufen; Laufband wenn vorhanden) | Genauigkeit des Schätzers über den ganzen Bereich; **Verhalten bei hoher Kadenz** (Aliasing, §1.8) |
| **B Gezählt, Armschwung frei** | slow, normal, fast je 100 Schritte; **zweimal** (zwei Tage) | Fehler Chip-Zähler (Vergleich mit deinen +24 %), Streuung |
| **C Armhaltung** (normales Tempo, 100 Schritte gezählt) | `pocket`, `carry_bag`, `hold_phone`, `push_cart`, `crossed` | Fälle ohne Armschwung (Schätzer kann versagen) |
| **D Treppe** | `stairs_up`, `stairs_down`, 2 Stockwerke, gezählt | Kadenz-/Zähler-Verhalten bei unregelmäßigem Takt |
| **E Negativkontrollen** (`gait=none`, `true_steps=0`) | `sit_still` 180 s, `typing` 180 s, `dishwasher_cups` (5 Tassen, zweimal, Enter je Durchgang), `toothbrush` 120 s, `talking_gesturing` 120 s, `cooking` 180 s, `car_passenger` 300 s | **Falsch-Positiv-Rate**; Auto = periodische Schwingung ohne Gehen |
| **F Alltag, ungezählt** (optional) | 20 min normaler Gang mit Stop-and-go (Einkauf, Büro), Marken nur bei Beginn/Ende | Verhalten der Gehen-Schwelle in der Praxis |
| **G Wiederholung** | A bei 100 und 140 spm an einem anderen Tag/mit anderen Schuhen | Streuung des Schätzers |

Prioritäten, falls gekürzt wird: **A > E > B > C > D > G > F**.

## Übergabe der Daten an mich

Die Dateien sind klein (≈ 25 KB je 2-min-Lauf; Vollsatz < 1 MB). Wege (du entscheidest): (1) als **zip/Text** in den Chat, falls dort möglich; (2) in den Fork pushen unter `data/calibration/` – **das Repo ist öffentlich**, die Zeitstempel in den Meta-Dateien zeigen Aktivitätszeiten; (3) in ein eigenes privates Repo, das du mir freigibst. Rohdaten gehören nicht in den Hauptzweig.
