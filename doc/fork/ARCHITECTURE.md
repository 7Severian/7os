<!--
SPDX-FileCopyrightText: 2026 7Severian
SPDX-License-Identifier: CC-BY-SA-4.0
-->

# 7os – Architektur-Plan (Health-Tracking auf InfiniTime 1.16.1)

Basis: InfiniTime-Tag **1.16.1**. Zielgerät: PineTime (nRF52832, 64 KiB RAM, 512 KiB Flash, 4 MiB SPI-NOR), sealed, nur OTA/DFU, MCUBoot-Rollback als Sicherheitsnetz. Der Bootloader wird nie angefasst.

Dieses Dokument enthält **keinen Feature-Code**. Setup, Baseline und Toolchain-Stand stehen in [`SETUP.md`](SETUP.md).

**Stand Runde 2:** Strategie-Befunde, Schrittzähler-Messdaten und Entscheidungen sind eingearbeitet (Abschnitte **S**, **U**, **A4**); §11 ist durch die verbindliche Reihenfolge (Schritte 0–9) ersetzt. **Alles zu Gadgetbridge ist bis zum Lesen des echten Codeberg-Stands unverifiziert** (Markierung **[U]**, siehe §0).

## 0. Lesehinweise und Verlässlichkeit

**Aufbau:** Teil **S** = Entscheidungsstand und Strategie, Teil **U** = Upstream-Lage, Teil **A** = Recherche am echten Code (A1 Ist-Zustand, A2 Vorarbeiten, A3 Gadgetbridge, A4 Schrittzähler). Die **Abschnitte 1–13** folgen exakt deiner Gliederung (Datenmodell … Risiken). Teil **C** = Phase-B-Skizze, Teil **D** = offene Fragen und Entscheidungen.

Aussagen sind, wo es darauf ankommt, einer von drei Klassen zugeordnet:

* **[V]** verifiziert – im Quelltext von 1.16.1 gelesen (Dateien sind genannt) oder in der Session ausgeführt.
* **[A]** Annahme/Schätzung – begründet, aber nicht gemessen. Die Messung ist im Testplan (§12) eingeplant.
* **[?]** offene Frage – hier konnte ich es nicht herausfinden; siehe §D1.
* **[U]** unverifiziert – betrifft Gadgetbridge (Fähigkeiten, Format, Issues, Wiki). Quelle ist ein auf Dezember 2024 eingefrorener GitHub-Mirror, eine Websuche (Sekundärquelle) oder deine Angabe. **Bis der echte Codeberg-Stand gelesen ist, ist jede Aussage mit [U] nur eine Arbeitsannahme und trägt keine Entscheidung.**
* **[M]** Angabe von dir (Messung/Beobachtung/Quelle), von mir nicht wiederholt oder nicht selbst gelesen.

Zwei harte Lücken, die vieles bestimmen:

1. **Es gibt keine selbst gebaute Firmware und damit keine eigenen Flash-/RAM-Zahlen.** Die ARM-Toolchain und das nRF5-SDK liegen hinter gesperrten Domains. Die Flash-Baseline stammt aus dem offiziellen 1.16.1-Release-Binary (§8). Die RAM-Baseline ist **unbekannt**.
2. **Die Diskussionen zu den PRs und das Gadgetbridge-Hauptrepo waren nicht lesbar** (`github.com`-HTML/API und `codeberg.org` sind gesperrt; die Freigabe von `codeberg.org`, `developer.arm.com` und `nsscprodmedia.blob.core.windows.net` ist angekündigt, aber noch nicht wirksam). PR-Code konnte ich per `git fetch` lesen, die Gründe für Nicht-Merge nicht. Das GitHub-Mirror von Gadgetbridge steht auf Dezember 2024.

---

## S. Entscheidungsstand und Strategie (Runde 2)

### S.1 Zwei Befunde, die die Strategie ändern

1. **Die Vision schließt Gesundheits-Tracking aus.** `doc/InfiniTimeVision.md` (Zeile 10): „InfiniTime is not to be used for medical or other health tracking purposes." **[V]** Schlaf, Workout und Gesundheits-Logging werden damit **nie upstream gemergt**. Das Rebase-Ziel bleibt, aber mit umgekehrter Begründung: nicht beitragen, sondern **Upstream-Verbesserungen aufnehmen**. **Korrigiert in Runde 3 (§S.5, §U):** Die Trennlinie verläuft nicht zwischen „Schrittzähler / alles andere“, sondern zwischen **Schritt-/HF-Historie** (nach deiner Lesart von #749 upstream gewollt, vorhandene Funktionalität mit Verlauf) und **Schlaf/Workout** (Fork-intern). Nur für die Historie und den Schrittzähler wird mit Blick auf Upstream-Fähigkeit geplant.
2. **`AI_USAGE.md` bindet Upstream-Beiträge.** (Einführung auf `upstream/main` durch `bd5ceff2`, 2026‑08‑16, PR #2472 **[V]**.) Für diesen Fork ist sie ohne Wirkung; für jeden Upstream-PR gilt sie voll (Details in §U).

### S.2 Verbindliche Arbeitsregeln für diesen Fork

* **Keine Attribution-Zeilen:** keine Co-Authored-By-Zeilen, keine Session-Links, keine Erwähnung des KI-Werkzeugs oder seines Herstellers in Commits, PR-Texten oder Repo-Dateien.
* **Upstream-Kennzeichnung:** Baue ich etwas, das upstream gehen soll, sage ich es **ausdrücklich** und halte den Patch **klein genug, dass er vollständig gelesen werden kann**. Commit- und PR-Text schreibst du selbst.
* **Kommentare und Texte bei Upstream-Code:** Ich lasse Code **nicht unkommentiert** – unkommentierter Treiber-Code fällt im Review durch, und die Policy verlangt menschlich verfasste Kommunikation, nicht fehlende. Ich schreibe den Code vollständig und **markiere jede Stelle, die einen Kommentar braucht**; die Formulierung schreibst du. Dasselbe gilt für Commit- und PR-Text (Mechanik in §U). Für reinen Fork-Code (kein Upstream-Kandidat) kommentiere ich normal.
* **Abnahme:** Nach jedem Punkt aus §11 **stoppe ich** und warte auf deine Abnahme.
* **Sealed-Uhr-Regel:** Eigene Änderungen kommen erst auf die Uhr, nachdem ein **unveränderter 1.16.1-Build** die ganze Kette (Build → DFU → OTA → Validate/Rollback) bestanden hat (§11 Schritt 0). Nicht verhandelbar.

### S.3 Entschiedene Punkte (ersetzen die entsprechenden D2-Fragen)

| # | Entscheidung | Wirkung im Plan |
|---|---|---|
| 1 | Domains `developer.arm.com`, `nsscprodmedia.blob.core.windows.net`, `codeberg.org` werden von dir freigegeben. Gadgetbridge-Stand im Plan ist ein Dezember‑2024-Mirror, das offizielle Wiki ist ebenfalls veraltet. | Vor jeder Gadgetbridge-Aussage erst den echten Codeberg-Stand lesen; bis dahin alles **[U]** (A3, §7). |
| 2 | **Sync:** zuerst (b) BLE-FS + Linux-Tool, später (d) FS-Client in einem Gadgetbridge-Fork. **Kein privater, zu #749 inkompatibler GATT-Service.** Ein **#749-konformer** FitnessDataService ist denkbar, aber erst nach Schritt 5 (§7). #749 liegt in `InfiniTimeOrg/InfiniTime` (GitHub); Inhalt nur aus deiner Wiedergabe **[M]**, von mir nicht lesbar. | §7 – Option (a) fällt aus der Planung. |
| 3 | **Basis bleibt 1.16.1.** Vor dem Start des Smart-Wake-Alarms (§11 Schritt 7) wird neu geprüft: `main` hat Multi-Alarm, und der Wecker soll auf der Alarm-Infrastruktur aufbauen. Für alles davor ist 1.16.1 richtig. | §3, §10, §11. |
| 4 | **Workout-HF:** Display darf ausgehen, HF dünn. Dichte HF kostet Akku für Daten, die wegen Cadence-Locking unzuverlässig sind. **Neu bewerten, sobald PPGv2 gelandet ist.** | §4.3. |
| 5 | **Phase B:** keine Patentprüfung; nur publizierte akademische Verfahren, **nicht** nach Patentansprüchen implementieren. Brustgurt: keiner vorhanden; Anschaffung erst, wenn Phase B konkret wird. | §C, §D2. |
| 6 | **Copyright-Name:** der Handle `7Severian` bleibt. | §D2. |

### S.4 Rolle von Schritt 1 (Schrittzähler) für das Datenformat

Falls die BMA-Konfiguration (Schrittzähler-Parameter, ggf. Aktivitäts-Ausgabe) die **Rohdaten** beeinflusst, betrifft das auch die Schlaferkennung. **Das Datenformat (§1) wird deshalb erst nach Schritt 1 festgeschrieben** (§11 Schritt 2). Bis dahin ist §1 ein Entwurf. Meine Annahme **[A]**: Die Schrittzähler-Parameter wirken nur auf die On-Chip-Feature-Engine, nicht auf die Beschleunigungs-Ausgaberegister; Schritt 1 prüft das, indem er die Rohwerte vor und nach der Umparametrierung vergleicht.

**Zusatz Kadenz:** Auch die **Kadenz-Entscheidung (§1.8) muss vor Schritt 2 fallen**, weil sie bestimmt, welche Information im Format steht (Record `CADENCE`, Roh-Schnappschuss-Dateien). Schritt 1 liefert dafür die gekennzeichneten Aufnahmen.

### S.5 Runde 3 – Entscheidungen und Korrekturen

| # | Punkt | Wirkung |
|---|---|---|
| 1 | **Upstream-Trennlinie** neu: Schritt-/HF-Historie ist (laut #749-Wiedergabe) upstream gewollt; nur Schlaf und Workout sind Fork-intern. | §U neu geschrieben; Datenmodell in zwei Schichten (§1.9); Sync an #749-Entwurf ausgerichtet (§7.0). |
| 2 | **Record-Aufbau und Sync-Protokoll am #749-Entwurf ausrichten**, Abweichungen begründen. | §7.0 (Abgleichtabelle), §1.9 (Record `FITNESS`). |
| 3 | **Kadenz: Weg B + Schnappschuss-Ring bestätigt.** | §1.8; §11 Schritt 2. |
| 4 | **Kalibrierläufe: ja, sofort**, entkoppelt vom Build-Blocker. | `tools/fork/motion_capture.py` und `doc/fork/CALIBRATION.md` mit Label-Schema und Laufliste. |
| 5 | **FIFO statt 10-Hz-Punktabtastung** soll bewertet werden (Aliasing, Kadenz-Limit). | §1.8 „FIFO-Variante"; Empfehlung dort. |
| 6 | **Phase-B-Richtung präzisiert:** Trittfrequenz kommt aus dem Beschleunigungssignal; diese Frequenz samt Harmonischen **schließt PPG-Kandidaten aus**. Richtung Accel → PPG, nicht umgekehrt. Wiederverwendung des Schätzers auf dem PPG-Spektrum ist nur ein Nebeneffekt. | §C, §1.8 (Korrektur meiner früheren Lesart). |

---

## U. Upstream-Lage – was ist realistisch beitragbar, was nicht

**Quellen:** `doc/InfiniTimeVision.md` **[V]**, `AI_USAGE.md` **[V]** (nur auf `upstream/main`, nicht in 1.16.1) und Issue **#749** in `InfiniTimeOrg/InfiniTime` (GitHub) **[M]** – Inhalt nur aus deiner Wiedergabe, von mir nicht lesbar (`github.com` gesperrt); Alter und letzter Stand des Issues sind mir unbekannt.

**Was #749 laut deiner Wiedergabe enthält (Referenz für §7.0 und §1.9):** konfigurierbarer Erfassungszeitraum; Schritte und HF pro Periode akkumuliert; Ablage als FitnessData-Record mit Zeitstempel in einem Ringpuffer; ein FitnessDataService mit vier Characteristics (Period lesen/schreiben, Commands schreiben – „Daten ab Zeitstempel anfordern“ oder „Bereich löschen“, Data lesen, Data-available notify) plus Versionsfeld. Diskutiert, nicht entschieden: Granularität; Speicherort RAM vs. externer Flash vs. hybrid mit periodischem Flush; delta-kodierte Zeitstempel; HF als min/avg/max je Periode; getrennte Strukturen für Schritte und HF; Verweis auf die Bluetooth-Physical-Activity-Monitor-Service-Spec (von mir **nicht** gelesen). Stand: nichts finalisiert, nichts implementiert. Ein Maintainer (mark9064): Gadgetbridge-Seite möglich, aber nicht implementiert; kein Protokoll für historische Daten; Daten nur bei bestehender Verbindung.

**Deine Folgerung (übernommen):** Schritt- und HF-Historie ist vorhandene Funktionalität mit Verlauf und damit kein „Health-Tracking“ im Sinne der Vision; sie ist upstream gewollt. Nur Schlaf und Workout liegen darüber im Fork. **Meine Einordnung dazu:** Das ist plausibel, aber **eine Lesart**: Die Vision-Zeile (Zeile 10) nennt „health tracking“ ohne Abgrenzung, und #749 ist ein *Vorschlag ohne Entscheidung*, kein Maintainer-Beschluss. Ob die Maintainer Speicherung von HF-Verlauf (mit Qualitätsangaben) als „Tracking“ sehen, ist **[?]** offen. Ich plane deshalb so, dass die Historie **trennbar** ist (eigene Schicht, §1.9), nicht so, als wäre sie zugesagt.

| Teil | Upstream-Status | Begründung |
|---|---|---|
| Schlaf-Tracking, Workout-App, Statistik-App, Smart-Wake, Atemübung, Kadenz-Records, Roh-Schnappschüsse | **Fork-intern** | Vision: kein Gesundheits-Tracking; wird nicht für Upstream vorbereitet. |
| **Schrittzähler-Korrektur** (Schritt 1) | **Upstream-Kandidat**, klein | Bug-Fix an vorhandener Funktion (A4). |
| **Schritt-/HF-Historie** (Schicht „FITNESS“, §1.9) und **Sync-Protokoll** (§7.0) | **Upstream-Kandidat**, nur als Vorschlag | An #749 ausgerichtet; Entscheidung der Maintainer offen. |

**Folgen für den Ablauf:**

1. **Zuerst reden, dann Code:** Bevor ich für die Historie Upstream-Patches vorbereite, sollte **du** in #749 Rückmeldung einholen (Layout, Service, Speicherort). **Issue-Kommentare dürfen nicht KI-generiert sein** (`AI_USAGE.md` (4)); ich liefere dir höchstens Fakten und Zahlen, den Text schreibst du.
2. **Größe:** Eine Historie samt Flash-Ring und GATT-Service ist deutlich größer als eine Schrittzähler-Korrektur. `AI_USAGE.md` (6) verlangt, dass du den Code liest **und verstehst**. Ich schneide ihn deshalb in **einzeln lesbare Scheiben** (z. B. Record/Akkumulator → Flash-Ring → Service), jede als eigener Patch mit eigenem Zweck; **jeden Patch markiere ich ausdrücklich als „upstream-gedacht“** und halte ihn klein genug zum vollständigen Durchlesen.
3. **Fork zuerst:** Gebaut wird zuerst im Fork. Die Schichtung (§1.9) sorgt dafür, dass die Upstream-Scheiben ohne Schlaf-/Workout-/Kadenz-Code auskommen.

**Regeln für jeden Upstream-Patch (aus `AI_USAGE.md`, sinngemäß):**

* (1) KI-Nutzung offenlegen – auch bei Inhalten, die durch einen KI-Vorschlag motiviert waren.
* (4) **Commit-Texte, PR-Texte, Dokumentation, Code-Kommentare und Issue-Texte** dürfen nicht KI-generiert sein. Konsequenz (so festgelegt, **nicht** „Code ohne Kommentare“): Ich schreibe den Upstream-Code vollständig und setze an jede Stelle, die einen Kommentar braucht, den einheitlichen Marker `// COMMENT-NEEDED` (ohne Prosa). Die Übergabe enthält eine **Liste dieser Stellen mit dem jeweiligen *Thema*** (z. B. „Warum dieser Parameterwert“, „Einheit des Rückgabewerts“), keine Formulierungen. Die Kommentare schreibst du. Commit- und PR-Text schreibst du allein; ich liefere höchstens auf Wunsch Stichpunkte mit Fakten (Messwerte, geänderte Dateien), nie Fließtext. Vor einem Upstream-PR muss `grep COMMENT-NEEDED` leer sein.
* (6) Kein autonomes „Vibe-Coding“: Du liest und verstehst den Code; jede Änderung ist einzeln erklärbar.
* (7) Keine Co-Authored-By-Zeilen o. ä. – deckt sich mit S.2.
* (5) KI-Review ist upstream verboten; das gilt für den Upstream-Prozess, nicht für den Fork.

**Praxis:** Ich sage vor Beginn jedes Schritts und bei der Übergabe ausdrücklich, welcher Teil des Diffs upstream-gedacht ist, und halte ihn von den Fork-Teilen (Debug-Anzeige, Messhilfen, Schlaf, Workout) **getrennt** – als eigener, sauberer Commit auf einem eigenen Branch ab `main`. Ob du einreichst, entscheidest du; das Rebase-Ziel hängt davon nicht ab.

---

## A1. Ist-Zustand des Codes (Recherche, 1.16.1)

| Bereich | Befund | Konsequenz |
|---|---|---|
| Bewegungssensor | `Bma421::Init()` setzt 100 Hz ODR, ±2 g, `NORMAL_AVG4`; `Process()` liest XYZ per Polling + Hardware-Schrittzähler (`bma423_step_counter_output`) (`src/drivers/Bma421.cpp`). **Keine** Interrupts und **kein FIFO** im Einsatz; `PinMap::Bma421Irq = 8` ist deklariert, aber ungenutzt. | Alles ist 10-Hz-Polling. FIFO/Interrupt wären Hardware-Experimente. |
| Polling | `SystemTask` ruft alle 100 ms `UpdateMotion()` auf – **unabhängig vom Display-Zustand** (`SystemTask.cpp`, `stateUpdatePeriod`). Der Task wacht also 10×/s dauerhaft auf. Ein unveröffentlichter Upstream-Branch `power-optimization-increase-system-task-period` zeigt, dass das Projekt dort Strom sucht. | Wir bekommen 10-Hz-Beschleunigung **gratis und immer**. Ein Dauer-Logger kostet CPU-seitig fast nichts zusätzlich. |
| `MotionController` | Hält 8 Samples/Achse, `accumulatedSpeed` (EMA), Raise-/Lower-Wake-Heuristik, Tages-Schritte (`nbSteps`, 2 Tage). Keine Historie über Tage, kein Persistieren. | Eigener Recorder nötig. |
| HF-Pfad | `HeartRateTask` (Stack 500 Wörter) liest HRS3300 mit **10 Hz** (`Ppg::deltaTms = 100`), `Ppg` macht eine **64-Punkt-FFT** (6,4-s-Fenster, Auflösung 0,156 Hz ≈ **9,4 bpm/Bin**) mit Spektralmittelung und Peak-Suche; ALS-Kanal dient der Umgebungslicht-Erkennung. **Beschleunigungsdaten fließen nicht ein** (`Ppg.h/.cpp`, `HeartRateTask.cpp`). Das Ergebnis ist ein einzelnes `uint8_t bpm`; Qualitätsmaße (SNR, Peak-Breite) bleiben intern. | Bestätigt die Cadence-Locking-Ursache: reines Spektralpeak-Verfahren ohne Bewegungsreferenz. Phase A muss Qualität **von außen** ableiten (Bewegung, Trittfrequenz), ohne `Ppg.cpp` zu ändern. |
| HF im Hintergrund | Bei Display-aus entscheidet allein die **Nutzer-Einstellung** `HeartRateBackgroundMeasurementInterval` (persistiert, `Settings.h`), ob/wie oft gemessen wird; ein Hintergrund-Messversuch ist auf 30 s begrenzt (`backgroundMeasurementTimeLimit`). `HeartRateController::Enable()` wirkt nur bei Display-an. | Schlaf-HF hängt an dieser Einstellung (oder an einer kleinen Änderung in `HeartRateTask`, siehe §10 Option H). |
| Externer Flash | LittleFS v2.4.1, `block_size` 4096, `block_count` 844 (0x34C000 B), `cache_size` 16, `lookahead_size` 16, `block_cycles` 1000, Start 0xB4000 (`FS.h/.cpp`). Ressourcen (Fonts/Bilder) liegen im selben FS (~52 KB, 8 Dateien im Build). `FS::Init()` **formatiert bei Mount-Fehler neu**. Die `FS`-Klasse hat **kein `FileSync`** und **keine Mutex**. | Details und Konsequenzen in §1.6. LittleFS darf **nicht verkleinert** werden (Superblock-Mismatch → Neuformat → Ressourcen weg). |
| Flash-Schlaf | Bei Display-aus: `spiNorFlash.Sleep()` (Deep-Power-Down) und `spi.Sleep()` (SPIM deaktiviert, Pins auf Default) (`SystemTask.cpp`, `OnDisplayTaskSleeping`). | Hintergrund-Schreiben braucht eine **Wake-Klammer** (SPI an, Flash an, schreiben, Flash aus, SPI aus). |
| Settings | `/settings.dat`, Struct mit `version`; Version stimmt nicht → Defaults (`Settings.cpp`). | Eigene Daten **nicht** in `Settings` legen (Konflikt bei jedem Upstream-Bump); eigene Datei. |
| Alarm | `AlarmController`: **ein** Alarm, ein FreeRTOS-Timer, `ScheduleAlarm()`, `DisableAlarm()`, `SetOffAlarmNow()` (öffentlich), `StopAlerting()` (setzt bei Einmalalarm `isEnabled=false`, sonst `ScheduleAlarm()`), persistiert in `/alarm.dat`. Auf Upstream-`main` ist es seit `5f2d5668` ein **Multi-Alarm mit geänderter API** (`index`-Parameter). | Smart-Wake koppelt nur an 3 Methoden (§3) – das hält den Rebase auf Multi-Alarm klein. |
| App-Registrierung | User-Apps per `AppTraits<Apps::X>` + Eintrag in `Apps.h.in`-Enum + `ENABLE_USERAPPS`/`DEFAULT_USER_APP_TYPES` (`doc/code/Apps.md`, `src/displayapp/apps/`). `AppControllers` ist ein **positional aggregate-initialisiertes** Struct; späte Pointer (`musicService`, `navigationService`) werden über `DisplayApp::Register(...)` gesetzt. | Muster für „1 Zeile + 1 Setter" statt Konstruktor-Umbau. |
| BLE | NimBLE-Services in `NimbleController` (`motionService`, `heartRateService`, `fsService`, …). `FSService` (UUID `FEBB`, Adafruit-File-Transfer v4: READ/WRITE/DELETE/MKDIR/LISTDIR/MOVE) ist nur durch die Einstellung `DfuAndFsMode` (Disabled/Enabled/EnabledTillReboot) geschützt; die Characteristics haben **keine** Verschlüsselungs-Flags (`BLE_GATT_CHR_F_WRITE\|READ\|NOTIFY`). | Dauerhaftes Aktivieren von BLE-FS öffnet Lese-/Schreib-/Löschzugriff auf den Flash für jedes Gerät in Reichweite **[?] ob NimBLE-seitig Pairing erzwungen wird**. Sicherheitsabwägung in §7. |
| Motor | `MotorController`: GPIO an/aus, `RunForDuration(uint8_t ms)` (max 255 ms), Ring-Timer 1 s/50 ms. **Keine Amplitude.** | Atemführung nur über Pulsmuster (§6). |
| LVGL | Pool 14 KiB (`LV_MEM_SIZE`); `LV_USE_CHART/ARC/BAR/GAUGE/LINEMETER/ANIMATION` bereits aktiv, `lv_chart` wird schon in `Motion.cpp` benutzt. | Charts/Arcs ohne neue Widget-Kosten. |
| Tests | Upstream hat **keine** Unit-Test-Infrastruktur (`tests/` enthält nur Format-/Tidy-Skripte). | Eigene, framework-freie Host-Tests unter `tests/fork/`. |
| Firmware-Validierung | `FirmwareValidator::IsValidated()` existiert. | Fork-Code darf erst nach Validierung auf den Flash schreiben (§13). |

### Korrektur zweier Annahmen aus der Aufgabenstellung

* „Gadgetbridge liest Schritte nur solange das Display an ist" – **nicht belegt.** `SystemTask` aktualisiert `MotionController` im 100-ms-Takt auch bei Display-aus, und `MotionService::OnNewStepCountValue` notifiziert bei jeder Änderung (nur solange verbunden und abonniert). Was tatsächlich ausfällt: **HF bei Display-aus** (siehe oben) und **alles während die Verbindung getrennt ist** (Gadgetbridge kann nichts nachladen, §A3).
* „Keine HF" – **falsch für den Mirror-Stand:** Gadgetbridge abonniert die standardisierte Heart-Rate-Measurement-Characteristic und speichert Werte > 0 (§A3).

---

## A2. Vorarbeiten – ehrliche Bewertung

Alle Code-Befunde stammen aus `git fetch upstream pull/<n>/head` und wurden gelesen. **Warum nicht gemergt**: aus den Diskussionen nicht lesbar [?]; unten steht nur, was sich aus dem Code selbst ableiten lässt.

### PR #2174 „InfiniSleep" (cyberneel)

* **Stand:** 123 Commits (120 von cyberneel), letzter Commit Juli 2025, +1765/−19 Zeilen in 23 Dateien. Basis vom Mai 2025, seither nicht mehr mit `main` verheiratet.
* **Ansatz:** Eigene `InfiniSleepController` + 750-Zeilen-App `Sleep.cpp` + eigener **Parallel-Wecker** (eigener Timer, Snooze, Taster-Logik, „Gradual Wake" in 9 Stufen, Vibrationsstärke per Software), geänderter `MotorController`, Helligkeits-Handling.
* **Was er nicht ist:** Die Schlaf-*Erfassung* fehlt. `bodyTracking` und `smartAlarm` sind als Settings **deklariert und nirgends benutzt** (`git grep` findet nur die Deklaration); der Controller referenziert weder `Bma421` noch `MotionController`; die HF-Aufzeichnung (`UpdateBPM`, `WriteDataCSV`) ist **auskommentiert**. Gespeichert wird nur Start/Ende/Dauer. Zyklusberechnung (90 min × 5) ist reine Arithmetik.
* **Übernehmbar:** Ideen und Vibrationsrampen (nach Wertetabelle in `gradualWakeSteps`), UX-Ideen (mehrfaches Drücken zum Beenden). **Nicht übernehmbar:** der duplizierte Alarm (verletzt „bestehende Alarm-Infrastruktur wiederverwenden"), der geänderte `MotorController`, die 23 berührten Upstream-Dateien (inkl. `DisplayAppRecovery`, `sdk_config.h`, `FreeRTOSConfig.h`).
* **Vermutete Gründe (aus Code/Umfang, nicht aus der Diskussion):** Größe, Parallelbau zum Alarm, Eingriffe in Kern-Dateien, Widerspruch zur Projekt-Vision („nicht für medizinische oder andere Gesundheits-Tracking-Zwecke", `doc/InfiniTimeVision.md`), Rebase-Last.

### PR #2304 (sillydan1 / Asger Gitz-Johansen)

* **Stand:** 4 Commits, +817/−1 in 22 Dateien, `SleepTrackingController` (~300 Zeilen) + App. Letzter Commit Juli 2025; Branch wurde auf einen neueren `main` gelegt (Merge-Basis `71d1f5b4`).
* **Ansatz:** Wirklich Daten: alle 2 s ein Beschleunigungs-Sample, alle 2 min HF aus `heartRateController.HeartRate()`, alle 3 min eine **CSV-Zeile mit Klartext-Zeitstempel** (`logs/sleep/session-N.csv`, ~45 B/Zeile), `maxSavedSessions = 14`, 10er-Rotation; eigener Wecker-Timer, „Gentle Wakeup" mit steigender Vibrationsdauer.
* **Probleme, direkt im Code sichtbar:**
  1. Die Bewegungsmetrik summiert **vorzeichenbehaftete** Differenzen von `ABS(x)` – positive und negative Änderungen heben sich auf; als Aktivitätsmaß ungeeignet. Außerdem Einzel-Samples alle 2 s statt Integration → Bewegung zwischen den Samples unsichtbar.
  2. `motionSensor.Process()` wird aus dem **Timer-Task** aufgerufen, parallel zu `SystemTask::UpdateMotion` → zwei Tasks auf demselben TWI-Bus/Sensor-Objekt.
  3. `StopTracking()` **löscht die Session-Datei** (`ClearTrackingFile`) – die Daten sind weg, sobald man stoppt (außer vorher per BLE-FS geholt).
  4. `DismissWakeAlarm()` setzt `isAlerting=false` und prüft direkt danach `if (!isAlerting) return;` – der Motor wird dadurch **nie** gestoppt.
  5. HF wird nur *gelesen*; es wird weder sichergestellt, dass im Hintergrund überhaupt gemessen wird, noch eine Qualität gespeichert.
  6. Dateiappend im 3-min-Takt per Open/Append/Close (Wear-Wirkung siehe §1.6).
  7. Wieder Parallel-Wecker.
* **Übernehmbar:** die Idee, Hintergrund-HF über den vorhandenen Controller zu lesen; Datei-/UX-Skizze. **Nicht übernehmbar:** Metrik, Threading, Löschen beim Stoppen, Alarm.

### Gadgetbridge-Fork `Gadgetbridge-infinisleep-tracking` (Codeberg)

**Nicht lesbar [?][U]** (`codeberg.org` gesperrt). Aus einer Websuche (Sekundärquelle, nicht von mir im Repo geprüft): README sagt, Schlaf wird als *Light Sleep, nie Deep* gemeldet; HF und Schlafzeiten seien „real"; letzter Commit 2026‑07‑29 „PineTime: collect the activity log the watch records while away". Das spricht für eine funktionierende „Nachladen-nach-Abwesenheit"-Pipeline – **für welches Wire-Format und gegen welchen InfiniTime-Fork, ist unbekannt.** Konkrete Frage an dich/Zugriff: Format und GATT-/FS-Weg dieses Forks (§D1, F3).

### Upstream-Projekt „Health/Fitness data storage and expose to companion app"

**Board-Eintrag nicht lesbar [?]** (GitHub-Projekt-Board; API und HTML gesperrt). Ob er mit Issue **#749** (Inhalt in §U, nur aus deiner Wiedergabe) identisch ist, weiß ich nicht. Im Repo selbst gibt es keine Spuren (`git log --grep` / `doc/`). Was sich belegen lässt: die Vision verneint Gesundheits-Tracking; `AI_USAGE.md` (auf `main`) verbietet KI-generierte Commit-Texte, Doku und Autorenschaft ohne volles Verständnis → siehe §7 (c).

---

## A3. Gadgetbridge-Seite (Mirror-Stand 2024‑12‑22, `a0948ee`) [U – unverifiziert, veraltet]

> **UNVERIFIZIERT.** Dieser Abschnitt beschreibt einen auf Dezember 2024 eingefrorenen GitHub-Mirror, nicht den heutigen Stand. Das offizielle Wiki ist ebenfalls veraltet. **Keine Aussage hierunter darf eine Entscheidung tragen**, bevor der echte Codeberg-Stand gelesen wurde (§11 Schritt 0, nach Domain-Freigabe). Zu klären: Fetch-/Sync-Pfad, Heart-Rate- und Motion-Behandlung, Schlaf-Typen, Alarm-Slots, Umgang mit BLE-FS. Teilweise gestützt wird der Mirror-Befund durch die Maintainer-Aussage in #749 (Gadgetbridge-Seite für historische Daten nicht implementiert, kein Protokoll, Daten nur bei bestehender Verbindung) **[M]**; wie alt diese Aussage ist, weiß ich nicht.

Quelle: `devices/pinetime/*`, `service/devices/pinetime/PineTimeJFSupport.java` aus dem GitHub-Mirror. Der Mirror ist seit dem Umzug nach Codeberg eingefroren; ein Release `2026_11_00` existiert laut Websuche **[U]**.

| Punkt | Befund (Mirror, **[U]**) |
|---|---|
| Gelesene/abonnierte Services | Alert Notification, Current Time (schreiben), Device Information, Battery, Music, Weather, Simple Weather, Navigation, **Motion** (nur Step-Count-Notify; Raw-XYZ-Notify auskommentiert wegen Issue #2527), **Heart Rate** (Notify auf `0x2A37`). **Kein** `FEBB`-BLE-FS, **kein** DFU-FS-Client außer Firmware-Flash. |
| Schritte | Notification-Wert wird mit Tageswert verglichen; Differenz wird als `PineTimeActivitySample` mit **Empfangszeit des Handys** gespeichert, `rawKind = UNKNOWN`. Erste Synchronisation des Tages wird „in Quarantäne" gehalten. |
| HF | Werte > 0 werden mit Empfangszeit gespeichert, `rawKind = UNKNOWN`. |
| Nachladen | `supportsActivityDataFetching() = false`. Es gibt **keinen** Pfad, Daten abzuholen, die entstanden, während das Handy nicht verbunden war. |
| Schlaf/Workout | Kein Schlaf-Typ, keine Sessions, kein Konzept für HF-Qualität. |
| Alarme | `getAlarmSlotCount() = 0`. |

**Was in Gadgetbridge geändert werden müsste [U] (nur gültig, falls der Mirror-Stand noch zutrifft):** (1) Abholen eines Logs nach Reconnect (neuer Fetch-Pfad, `supportsActivityDataFetching=true`), (2) Parser für unser Format, (3) Persistenz mit **Gerätezeit** statt Handy-Empfangszeit, (4) Abbildung auf GB-ActivityKinds, **ohne** mehr zu behaupten als wir messen (§2.1), (5) ein Feld/Marker für HF-Qualität – das GB-Schema (`PineTimeActivitySample`) hat dafür nichts; Erweiterung per greenDAO-Migration oder eigene Tabelle. Aufwand und Wartungslast: §7.

---

## A4. Schrittzähler – Befund und Diagnoseplan (Priorität 1, §11 Schritt 1)

### Messdaten **[M]** (nicht wiederholt, als gegeben behandelt)

| Test | Soll | Gezählt | Abweichung |
|---|---|---|---|
| 50 echte Schritte | 50 | 62 | **+24 %** |
| 5 Tassen in die Spülmaschine räumen, stehend | 0 | 10 | ≈ 2 Zähler je Armbewegung |

Deutung (Hypothese **[A]**): Es wirkt, als gäbe es **keinen wirksamen Gang-Filter**, der eine Mindestfolge rhythmischer Schritte verlangt; einzelne Armbewegungen werden als Schritt-Paar gezählt. Das erklärt sowohl die Überzählung beim Gehen (Armschwung/Handgelenk-Zusatzpeaks) als auch den Fehlalarm im Stehen.

### Befund im Code **[V]** (`src/drivers/Bma421.cpp`, `src/drivers/Bma421_C/bma423.h/.c`)

* InfiniTime ruft aus dem BMA-Treiber nur `bma423_step_detector_enable(0)`, `bma423_feature_enable(BMA423_STEP_CNTR, 1)` und `bma423_reset_step_counter` auf. **`bma423_stepcounter_set_parameter()` wird nie aufgerufen, und `bma423_activity_output()` ebenso nicht.** Der Chip läuft mit **Werkseinstellungen** der Feature-Engine.
* Die Schnittstelle existiert und ist für BMA423- **und** BMA425-Chip-IDs implementiert:
  * `struct bma423_stepcounter_settings` mit **25 `uint16_t`-Parametern** (`param1 … param25`). Die Bedeutung der Felder ist im Header **nicht dokumentiert**; die API-Kommentare erwähnen nur die Parameter 1–7 **[V]**.
  * `bma423_stepcounter_set_parameter` / `bma423_stepcounter_get_parameter` (Offset `BMA423_STEP_CNTR_PARAM_OFFSET`).
  * `bma423_step_counter_set_watermark` (Interrupt-Schwelle; ungenutzt, da keine Interrupts).
  * `bma423_activity_output(uint8_t *)` liefert **0 = stationär, 1 = Gehen, 2 = Laufen, 3 = ungültig** (`BMA4_ACTIVITY_OUT_ADDR`); Feature-Maske `BMA423_STEP_ACT`.
* Der Chip kann es also **[M]**: Eine Studie auf der PineTime („Open source step counter algorithm for wearable devices", 10 Probanden, 8 Szenarien) nennt **94 % mittlere Genauigkeit** für den eingebauten BMA421-Zähler. Von dir genannt, von mir **nicht gelesen** – Details (Parametrierung? Handgelenk-Platzierung?) sind offen.

### Offene Fragen für Schritt 1

1. **Welche der 25 Parameter sind relevant?** Aus dem Header nicht ableitbar. Quellen zu prüfen: Bosch-Datenblatt/Application Note BMA423/BMA425 (`developer.arm.com` gehört nicht dazu – Domain für Bosch-Dokumente ggf. **neu zu nennen**), Bosch-Referenztreiber (`BMA423-Sensor-API`, Beispiele), und die genannte Studie. Ohne belastbare Quelle **rate ich keine Werte**.
2. **Woher kommen vernünftige Werte?** Vorgehen: zuerst die **Ist-Werte per `get_parameter` auslesen** (Debug-Anzeige, §11 Schritt 1) – das zeigt, ob Werkseinstellungen überhaupt vom Bosch-Beispiel abweichen und ob die Feature-Engine auf der Uhr (BMA421- vs. BMA425-Blob, F10) so antwortet, wie die Header-Doku sagt.
3. **Wie testen, reproduzierbar?** Protokoll (Entwurf, von dir abzunehmen):
   * Feste, vorab gemessene Strecken oder **Zählung mit Handzähler/Tally** (eine Person zählt, die Uhr zählt), jeweils **3 × 100 Schritte** je Bedingung: normales Tempo, langsam, schnell; Hand am Körper schwingend, Hand in Tasche/Handlauf, Hand tragend (Tasche).
   * **Negativkontrollen** je 2 min: Tassen-Test (5 Tassen), Tippen am PC, Zähneputzen, Autofahrt (Beifahrer), stehend telefonieren.
   * Je Lauf **Zähler vor/nach** ablesen (Debug-Anzeige), Fehler in % und absolut dokumentieren; vorher/nachher mit identischem Protokoll. Ziel: Fehler beim Gehen **≤ ±5 %** und **≈ 0** bei Negativkontrollen (Zielwerte sind Vorschlag, deine Entscheidung).
   * Dieselbe Strecke mehrfach, damit Streuung sichtbar wird; ein einzelner 50-Schritt-Test sagt wenig über die Streuung.
4. **Reicht Parametrierung?** Falls nicht (Armbewegungen bleiben zu empfindlich), Rückfall-Optionen **[A]**: (i) Zähler nur bei `activity_output ∈ {Gehen, Laufen}` übernehmen (Semantik und Zuverlässigkeit **[?]**, per Messung); (ii) **Schritte aus Kadenz × Gehdauer** statt Zählung, mit Kadenz per Frequenzanalyse des Rohsignals (§1.8). Das ist ohnehin Teil des Datenmodells; ob es auch den *angezeigten* Schrittzähler ersetzen soll, ist eine Folgeentscheidung nach Messung. Es wäre deutlich mehr Code und **nicht** upstream-klein.
5. **Rohdaten-Wirkung:** Ändert `set_parameter` die XYZ-Ausgabe? Messen: gleiche Bewegung vor/nach, Rohwerte vergleichen (S.4).

### Upstream-Bezug

Schritt 1 ist der **einzige Teil des Plans mit Upstream-Potenzial** (§U). Ich markiere, was davon upstream gedacht ist, und halte diesen Teil getrennt und klein.

---

## 1. Datenmodell & Storage

> **Entwurfsstand.** Das Format wird **erst nach Schritt 1** (Schrittzähler, A4) festgeschrieben und in Schritt 2 mit echten RAM-Zahlen finalisiert (S.4).

### 1.1 Anforderungen aus Phase A/B

* Jede HF-Probe trägt ein **Qualitätsmaß** und **Gründe** (Bit-Flags), damit UI und Export Unsicheres als unsicher zeigen.
* **Kadenz ist Datenmodell-Bestandteil** und wird **aus dem Rohsignal per Frequenzanalyse** gewonnen, **nicht** aus dem Schrittzähler abgeleitet (§1.8). Das Format muss entweder genug Rohsignal für eine nachträgliche Analyse oder eine pro Epoche auf der Uhr berechnete Kadenz mit Qualität enthalten – nachträglich ist die Information verloren.
* Der **Schätzer** ist im Datensatz benannt (Phase B = anderer Schätzer, gleiche Spalten).
* Das Format ist **selbst-skippend**: feste Record-Größe aus dem Header, unbekannte Typen werden übersprungen. Damit kann Phase B neue Record-Typen und zusätzliche Bits einführen, ohne ein altes Log oder alte Leser zu brechen.

### 1.2 Segment-Datei

Dateien `/h/<seq:8 hex>.7l`; Verzeichnis `/h` (eigenes Verzeichnis, nie Root, nie `/settings.dat`). Ein Segment ist ≤ 32 KiB (8 Blöcke).

```
Header, 32 B, little-endian
  0  u32  magic  "7LG1"
  4  u8   fmt_major (=1)   // inkompatibel → Leser lehnt ab
  5  u8   fmt_minor (=0)   // abwärtskompatible Ergänzungen
  6  u16  rec_size  (=16)  // Leser überspringt Unbekanntes mit dieser Größe
  8  u32  seq
 12  u32  base_utc          // 0 wenn Uhr nicht gestellt war
 16  u32  boot_counter
 20  u16  flags             // bit0 clock_valid
 22  u16  reserved
 24  u32  fw_id             // 32 Bit des Git-Hashes
 28  u16  reserved
 30  u16  crc16 (Header)
```

### 1.3 Record, immer 16 B

```
 0 u8  type
 1 u8  flags         // bit0 clock_invalid  bit1 charging  bit2 display_on_majority  bit3 gap_before
 2 u32 t             // Sekunden seit 1970 (Gerätezeit); bei clock_invalid: Sek. seit Boot
 6 ... 9 B payload (typabhängig)
15 u8  crc8          // über Bytes 0..14
```

**EPOCH (type 0x01)** – der Kern, Periode steht im SESSION_START (300 s Tageslog, 60 s Schlaf, 5 s Workout):

| Byte | Feld | Bedeutung |
|---|---|---|
| 6–7 | `act` u16 | Bewegungsaktivität: Σ über 10-Hz-Samples von (\|Δx\|+\|Δy\|+\|Δz\|), >>2, saturierend. Ganzzahlig, richtungsunabhängig, kein Gravitations-Offset. |
| 8 | `mmax` u8 | größtes 1-s-Fenster in der Epoche (log-skaliert) – Bursts |
| 9 | `steps` u8 | Schritte in der Epoche (saturierend) |
| 10 | `cad` u8 | Kadenz in Schritten/min, **aus Frequenzanalyse des Rohsignals** (§1.8), Median der gültigen Fenster der Epoche; 0 = nicht ermittelbar. Nicht aus dem Schrittzähler-Delta. Qualität und Details im Record `CADENCE` (0x03). |
| 11 | `hr` u8 | **zuletzt gültiger** HF-Schätzwert der Epoche in bpm, 0 = keiner. **Keine** Glättung durch uns; der Schätzer selbst mittelt intern (Ppg) → siehe `hrf.src` |
| 12 | `hrq` u8 | HF-Qualität 0–255; 0 = unbekannt; Bänder: 1–63 *unsicher*, 64–159 *mittel*, 160–255 *gut* |
| 13 | `hrf` u8 | Gründe/Herkunft: bit0 `MOTION_HIGH`, bit1 `CADENCE_NEAR`, bit2 `NO_TOUCH_OR_AMBIENT`, bit3 `STALE` (Wert älter als die Epoche), bit4 `BACKGROUND_MEASURE`, bit5–7 `src` (0 = Stock-`Ppg`-FFT, 1 = Phase-B-Fusion, 2–7 reserviert) |
| 14 | `bat` u8 | Akku in % (für den Akku-A/B-Test, §9) |

**Weitere Typen** (alle 16 B, alle sofort definiert, damit nichts nachgerüstet werden muss):

| Typ | Zweck |
|---|---|
| 0x10 SESSION_START | `kind` (0 Tag, 1 Schlaf, 2 Workout, 3 Atmung), `period_s`, `params` (Workout-Art, Fenster für Smart-Wake) |
| 0x11 SESSION_END | `reason` (Nutzer, Auto, Akku niedrig, Reboot-recovered, Speicher voll), Summenfelder |
| 0x20 TIMESYNC | alt/neu-Zeit, damit nach Akku-leer/Zeitstellen Epochen nachträglich korrekt eingeordnet werden können |
| 0x21 MARK | Nutzer-/Systemmarken (Wecker ausgelöst, „ich war wach"-Taste, Smart-Wake-Grund) |
| 0x22 DROP | Ring hat n Segmente gelöscht (Datenverlust sichtbar machen) |
| **0x03 CADENCE** | Kadenz-Zusammenfassung je Epoche (§1.8): `cad_med`, `cad_lo`, `cad_hi`, `cq`, `walk_s`, `nwin`, `flags`; nur wenn mindestens ein Fenster gültig war |
| **0x05 FITNESS** | **Schritt-/HF-Historie je Periode** (Schicht U, §1.9, #749-Ausrichtung): `steps` u16, `hr_min`, `hr_avg`, `hr_max`, `hr_n`, `hrq`, `hrf`, `hr_n_unsure` |
| 0x04 HOUR | Stundenaggregat (Schritte u16, Aktivität u16, HF-Min/Median/Max, Anteil „gute" HF-Werte) – für die Statistik (§5) |
| **0x02 HRDETAIL** (Phase B) | `hr_ppg`, `hr_fused`, `conf`, Peak-Frequenzen von PPG/Accel, Trittfrequenz-Distanz |
| **0x30 RAWBLOCK** (Phase B-Labor) | Roh-PPG/ALS/Accel für Offline-Auswertung (§1.7) |
| **`.7r`-Datei (Roh-Fenster)** | getrennte Dateien mit größerem `rec_size` (§1.8): 128-Sample-3-Achsen-Schnappschüsse als Validierungs-Absicherung |

**Warum so Phase B ohne Format-Bruch aufnimmt:** (1) `hrf.src` benennt den Schätzer – ein fusionierter Wert ist derselbe `hr`/`hrq`, nur mit anderer Herkunft; (2) neue Details/Roh-Daten sind **neue Typen** statt neuer Felder; (3) `rec_size` im Header erlaubt später größere Records, ohne dass alte Leser stolpern (sie überspringen per Größe); (4) `fmt_minor` für abwärtskompatible Erweiterungen, `fmt_major` nur bei echtem Bruch.

### 1.4 Ableitung des HF-Qualitätsmaßes (Phase A)

Rein aus Daten, die außerhalb von `Ppg.cpp` zugänglich sind (`MotionController`, Schrittzähler, `HeartRateController::State`):

1. Basisqualität 255.
2. **Bewegung:** `act`/`mmax` der Epoche gegen feste Schwellen: hoch → Deckel ≤ 63 und `MOTION_HIGH`; mittel → Deckel ≤ 159.
3. **Trittfrequenz-Nähe:** aus `cad` (Schritte/min). Prüfe harmonische Kandidaten `k ∈ {½, 1, 2}`: wenn `|hr − k·cad| ≤ max(6 bpm, 5 %)` → `CADENCE_NEAR`, Deckel ≤ 63. Das ist die direkte Erkennung des beobachteten Lockings. `cad` kommt aus der Frequenzanalyse (§1.8, mit Qualität `cq`); ist `cq` niedrig, ist `CADENCE_NEAR` nur ein Hinweis, kein Beweis. Das Hardware-Schrittzähler-Delta wird dafür **nicht** verwendet (Ganzzahl-Schritte, Totzeit, und genau dessen Fehler sind das Problem aus A4).
4. **Stuck-Detektor** (nur Auswertung, im Tool/auf der Uhr rückwirkend): HF bleibt ≥ 30 s innerhalb ±2 bpm, während sich `cad` ändert und `act` hoch ist → `CADENCE_NEAR` nachtragen.
5. `NoTouch`/`NotEnoughData`/Umgebungslicht-Reset aus `HeartRateController::State` → Qualität 0, `NO_TOUCH_OR_AMBIENT`.
6. `STALE`, wenn kein neuer Wert in der Epoche kam.

Die Schwellen sind **[A]** und werden mit Aufzeichnungen im Training/Alltag kalibriert; sie sind Konstanten in einem Header, nicht Format.

**UI/Export-Regeln:** HF mit `hrq < 64` wird *hohl/grau mit „?"* gezeichnet, nie in Mittelwerte einbezogen, nie in der Zusammenfassung als „Ø HF" – dort steht „Ø gültige HF (n % der Zeit)". Der Export (Tool, Gadgetbridge-Mapping) übernimmt `hrq` und `hrf` unverändert.

### 1.5 Rechnung: Bytes → Tage

**Frei für Logs:** 844 Blöcke × 4096 = 3 457 024 B FS gesamt − ≈ 20 Blöcke (Ressourcen, Settings, Alarm, Metadaten) − 60 Blöcke Reserve (LittleFS-GC/Settings) = ca. **3 129 000 B ≈ 2,98 MiB** [A, Ressourcen-Anteil aus dem Sim-Build gemessen: 8 Dateien, 51 861 B].

| Datenart | Rate | Bytes/Tag |
|---|---|---|
| Tageslog | 300 s × 16 B → 288 Rec | **4 608** |
| Schlafnacht (8 h) | 60 s × 16 B → 480 Rec | **7 680** |
| Workout, 1 h | 5 s × 16 B → 720 Rec | **11 520** je Stunde |
| Stunden-Aggregate | 24 × 16 B | 384 (für 2 Jahre Rotation: ≈ 140 KB/Jahr) |

| Szenario | Bytes/Tag | Dauer bis voll |
|---|---|---|
| Tageslog + Nacht | 12 288 | **≈ 255 Tage** |
| + 4 Workouts/Woche à 45 min | ≈ 17 200 | **≈ 180 Tage** |
| + täglich 1 h Workout | ≈ 23 800 | **≈ 131 Tage** |
| Nur Labor-Rohdaten (10 Hz × 10 B, §1.7) | 360 KB/h | **≈ 8,7 h insgesamt** |

LittleFS-Overhead: CTZ-Zeiger ≈ 4–8 B je 4-KiB-Block (≈ 0,2 %); Dateien belegen mindestens einen Block → 32-KiB-Segmente halten den Verschnitt klein (~3 % bei im Mittel ½ Block Restverlust je Segment). Die Stundenaggregate **überleben** das Ring-Löschen und decken so Wochen-/Monatsstatistik über Jahre ab.

### 1.6 Ringpuffer, Verschleiß, Voll, Reboot

**Warum Segmentdateien und kein Roh-Ringpuffer:** Man kann den FS-Bereich nicht verkleinern (§A1: Superblock → Neuformat → Ressourcen weg). LittleFS kann außerdem keine Dateien am Anfang kürzen. Segmentdateien lassen sich einzeln löschen = Ring auf Segment-Granularität.

**Schreibverhalten, aus `lfs.c` gelesen [V]:** Hängt man an eine Datei an, deren letzter Block nur teilweise gefüllt ist, kopiert `lfs_ctz_extend` den Teilblock **Byte für Byte in einen frisch gelöschten Block** („just copy out the last block if it is incomplete"). Jeder Open/Append/Close-Zyklus kostet also einen Block-Erase plus Kopie. Das ist unproblematisch, wenn man selten flusht, und schädlich, wenn man jede Minute eine Zeile anhängt.

Folgerungen:

* RAM-Puffer für 16 Records (256 B); **Flush alle 5 min im Schlaf/Tageslog, alle 30–60 s im Workout**, sonst beim Sessionende, bei Ladebeginn und bei Akku ≤ 5 %. Kein ständig offenes Dateihandle.
* **Verschleiß [A]:** bei 288 Flushes/Tag ≈ 288 Erase-Zyklen/Tag, verteilt über ~700 freie Blöcke (der LittleFS-Allocator wandert) → ≈ 0,4 Zyklen je Block und Tag. Gängige NOR-Zyklenzahlen (≥ 10⁴–10⁵, Datenblatt des verbauten Chips **[?]**) ergeben Jahrzehnte; selbst bei 10⁴ Zyklen > 60 Jahre. Auch 60-s-Flushes (1440/Tag) blieben rechnerisch > 10 Jahre – aber unnötig.
* **Voll:** wenn freie Blöcke < 60 (Reserve) → ältestes Segment löschen, DROP-Record schreiben. Das passiert automatisch nach ~130–255 Tagen. Ungesyncte Daten werden **nicht** geschützt (Einfachheit); die UI warnt ab ≥ 30 Tagen ohne Sync.
* **Reboot/Stromverlust mitten im Schreiben:** LittleFS ist power-loss-resistent (copy-on-write, Metadaten-Log): die Datei zeigt auf den letzten abgeschlossenen Stand. Verlust ≤ Flush-Intervall. Ein Record wird nie halb geschrieben, weil ein Flush ein einziger `FileWrite` aus ganzen Records ist; der Leser prüft CRC8 je Record und akzeptiert ein abgeschnittenes Ende.
* **Wiederherstellung beim Boot:** `/h/active.dat` (klein, atomar ersetzt) hält die laufende Session; nach Reboot wird sie mit `SESSION_END(reason=recovered)` geschlossen (Workouts nie automatisch fortsetzen; Schlaf nur, wenn Lücke < 10 min).
* **Zeitsprünge** (Akku leer → Uhr ohne Zeit): jeder Epochen-Tick vergleicht Wanduhr-Delta gegen Tick-Delta; Abweichung > 5 s → TIMESYNC-Record und `gap_before`/`clock_invalid`-Flags. Kein Hook auf `OnNewTime` nötig.
* **Wo geschrieben wird:** nur aus dem `SystemTask`-Kontext (einziger Schreiber), damit die fehlende FS-Mutex nicht zum Problem wird; Apps (DisplayApp-Task) lesen nur abgeschlossene Segmente in kleinen Stücken. **[?]** Ob Upstream heute schon gleichzeitig aus mehreren Tasks auf LittleFS zugreift (BLE-FS im NimBLE-Task vs. SystemTask), habe ich nicht abschließend geklärt – das Risiko existiert unabhängig von uns, wird aber durch zusätzliche Schreibvorgänge größer (§13, R6).
* **Wake-Klammer:** beim Schreiben bei Display-aus: `spi.Wakeup(); spiNorFlash.Wakeup(); … ; spiNorFlash.Sleep(); spi.Sleep();`. Dauer ≈ ein Sektor-Erase (typ. einige 10 ms [A]); `SystemTask` blockiert in dieser Zeit.

### 1.7 Roh-Aufzeichnung für Phase B (Labor-Modus)

`RAWBLOCK`: 10 Hz × (PPG u16 + ALS u16 + XYZ 3×i16 = 10 B) = 100 B/s = **360 KB/h**. Begrenzt auf **≤ 60 min je Aufnahme** (≈ 1,3 MiB bei zwei Stunden verteilt, nie mehr als 1/3 des Log-Platzes), manuell gestartet, nach Sync automatisch freigegeben. Ohne diese Daten ist Phase B nicht entwickelbar (§C).

### 1.8 Kadenz im Datenmodell – Entscheidung vor Schritt 2

**Anforderung (von dir):** Kadenz aus dem **Rohsignal per Frequenzanalyse**, nicht aus dem Schrittzähler. Gründe, wie du sie genannt hast: (i) der Fehler akkumuliert nicht – ein Zähler integriert jede Fehlzählung ins Tagestotal, die Kadenzschätzung ist je Fenster unabhängig; (ii) es braucht keine Ja/Nein-Entscheidung je Peak, nur die dominante Periodizität im Fenster – dort entstehen die gemessenen Fehler (A4); (iii) bekannter Wertebereich (grob 50–220 Schritte/min) erlaubt eine Plausibilitätsprüfung, die ein Tagestotal nicht hat; (iv) in der PineTime-Studie war Kadenz die Referenz: Gesamtdauer × zweifache Durchschnittskadenz ≈ 98 % Genauigkeit **[M]**, Schritte lassen sich also als Kadenz × Gehdauer rekonstruieren statt zählen; (v) Phase B braucht die Kadenzschätzung ein zweites Mal (§C).

**Meine Einschränkungen dazu (ehrlich, vor der Entscheidung):**

* (i) gilt für die **Frequenz**. Rekonstruierte Schritte = Σ Kadenz × Gehdauer; die Ja/Nein-Entscheidung wandert von „Peak" zu „dieses Fenster ist Gehen". Ein Fehler dort kostet bis zu ein Fenster (≈ 6–13 s ≈ 10–40 Schritte), nicht jede Armbewegung – aber er bleibt. Der Tassen-Test aus A4 entscheidet, ob die Periodizitätsschwelle das sauber trennt.
* **Aliasing:** Der BMA läuft mit 100 Hz ODR, wir lesen alle 100 ms. Das ist Dezimierung **ohne** Anti-Alias-Filter; Anteile von Schritt-Stößen oberhalb 5 Hz falten in das Band zurück **[A]**. Periodische Signale bleiben als Linienspektrum erhalten, Harmonische können aber an falschen Stellen erscheinen (z. B. 2. Harmonische von 3,3 Hz = 6,6 Hz → 3,4 Hz). Folge: Oberes Kadenz-Ende (> 180/min) unsicher; Flag `aliasing_suspected`. Gegenmittel: FIFO mit Software-Filter, siehe „FIFO-Variante“ unten.
* **Grund-/Schrittfrequenz-Mehrdeutigkeit:** Am Handgelenk dominiert oft die **Stride-Frequenz** (ein Armschwung je zwei Schritte). Die Schätzung liefert deshalb `f0` und prüft Energie bei `2·f0`; Einheit im Format immer **Schritte/min** (= 2 × Stride/min). Bleibt die Zuordnung offen → Flag `stride_ambiguous`.
* **Keine Armschwingung → keine Kadenz:** Hand an Wagen/Handlauf/Tasche. Dann liefert das Verfahren kein Signal (auch der Chip-Zähler leidet darunter). Kein Format-, sondern Verfahrensgrenze; `cq`=0, kein Rate-Raten.
* **Zeitgitter:** 10-Hz-Polling im SystemTask hat Jitter; spektrale Auflösung bei 128 Samples (12,8 s) ≈ 0,078 Hz ≈ 4,7 Stride/min ≈ 9,4 Schritte/min **vor** Interpolation. Ein Ziel von ±3–5 % ist erst per Messung (labeled walks) belegbar **[A]**.

**Verfahren (für beide Wege gleich):** Fenster 128 Samples × 3 Achsen (12,8 s), Schritt 64 (Überlappung 50 %, ein Ergebnis je 6,4 s). Je Achse Gleichanteil entfernen (Mittelwert des Fensters), dann **Autokorrelation je Achse, über die Achsen summiert** (kein Betragsbild: das \|a\| verdoppelt die Frequenz bei Querbewegungen); Lags 3–30 (Schritt-Periode 0,27–0,6 s … Stride 2,4 s). Spitzensuche, parabolische Interpolation, Plausibilität 50–220 Schritte/min, Güte `cq` aus Spitzenhöhe/R(0) und Stabilität über mehrere Fenster. Gehen gilt erst nach ≥ 3 konsistenten Fenstern in Folge (≈ 10–15 s). Ganzzahl-Arithmetik, kein Float, keine FFT-Tabelle. Gegenkandidat: 128-Punkt-FFT mit Interpolation; die Wahl trifft ein Offline-Vergleich auf echten Aufnahmen (siehe unten), nicht ich. Der Schätzer ist eine **reine Funktion über ein Fenster** (`Eingabe: Samples; Ausgabe: Frequenz, Güte`). **Phase-B-Richtung (präzisiert, Runde 3):** Die Trittfrequenz wird aus dem **Beschleunigungssignal** bestimmt; diese Frequenz samt Harmonischen **schließt Kandidaten im PPG-Spektrum aus** (Accel → PPG, nicht umgekehrt). Dass derselbe Code zur Spektrumsanalyse beider Signale taugt, ist ein Nebeneffekt, keine Anforderung. Meine frühere Lesart (Schätzer *auf* dem PPG-Fenster) war falsch und ist hiermit ersetzt.

**Neuer Record `CADENCE` (0x03, 9 B Payload):** `cad_med` u8 (Schritte/min), `cad_lo` u8, `cad_hi` u8 (Streuung der Fensterwerte), `cq` u8 (Güte, Bänder wie `hrq`), `walk_s` u16 (Sekunden in gültigen Fenstern), `nwin` u8 (bewertete Fenster), `flags` u8 (bit0 `stride_ambiguous`, bit1 `aliasing_suspected`, bit2 `walk_gate_open`, bit3 `fifo_input` (1 = Anti-Alias-Eingang aus FIFO, 0 = 10-Hz-Punktabtastung); bit4–7 Algorithmus-ID: 0 = Autokorrelation, 1 = FFT), 1 B reserviert. `EPOCH.cad` bleibt als Kurzfassung (Median). **Schrittschätzung offline/im UI:** `steps_est = Σ cad_med × walk_s / 60`; der Chip-Zähler `EPOCH.steps` bleibt **daneben** erhalten, die Differenz ist Diagnose und Qualitätsmaß. Beide Werte werden im UI als Schätzung gekennzeichnet.

**Zwei Wege im Vergleich (Zahlen **[A]**, gegen die RAM-Baseline aus Schritt 0 zu prüfen):**

| | **Weg A: Rohsignal ablegen, nachträglich analysieren** | **Weg B: Kadenz auf der Uhr je Epoche berechnen und speichern** |
|---|---|---|
| Daten | 3 Achsen × int16 × 10 Hz = 60 B/s = **216 KB/h**; Dauerlauf = **5,2 MB/Tag** → die 3 MiB sind nach ≈ **14,5 h** voll; selbst nur bei „aktiv" (≈ 2 h/Tag) ≈ 430 KB/Tag → ≈ 7 Tage = **der ganze Flash**, Tageslog und Schlaf verdrängt. Nur Betrag, int16: 72 KB/h (aber Betragsbild verfälscht Frequenzen, s. o.) | `CADENCE`-Record: 16 B je Epoche mit Gehen. 300-s-Epochen: ≤ 4,6 KB/Tag worst case, typisch < 1 KB. Workout (5 s): ≈ 3,2 B/s zusätzlich |
| RAM | Sendepuffer 10 s ≈ 600 B (häufige Flushes) bis 60 s ≈ **3,6 KB** (seltene Flushes, 5,6 % des RAM) | 3-Achs-Ring 768 B (**dasselbe Fenster, das Phase B ohnehin braucht**, §C) + Autokorrelationspuffer ≈ 130 B ≈ **0,9 KB** |
| Flash (Code) | ≈ 1 KB (nur Aufzeichnung) | ≈ 1,5–2,5 KB (Schätzer + Zustandsautomat) |
| Akku | Mehr Wach-Klammern: bei 10-s-Flush 8 640/Tag ≈ 0,6 mAh/Tag (≈ 0,3 % von 180 mAh) **[A]**, dazu Erase-Verschleiß ≈ 10 Zyklen/Block/Tag; mit 60-s-Flush entsprechend weniger | CPU: 128×30×3 ≈ 11 500 MAC je Fenster ≈ 0,4 ms; im Worst Case (Dauerbewegung, 13 500 Fenster/Tag) ≈ 5 s CPU/Tag ≈ 0,006 mAh; Flush nutzt die vorhandene 5-min-Wach-Klammer. **≈ 0** |
| Nachträgliche Neuanalyse | **ja, vollständig** | nur eingeschränkt: bei Schätzerfehler ist die Spektralinformation weg (Kadenz-Zeitreihe bleibt) |
| Sync-Volumen (BLE-FS, [A] ≈ 5–10 KB/s) | bis ≈ 430 KB/Tag → ~1 min/Tag, 3 MiB ≈ 5–10 min | < 5 KB/Tag, Sekunden |
| Kadenz **auf der Uhr** nötig (Workout-Anzeige, `hrq`/`CADENCE_NEAR`, Phase B live) | **nein** → muss trotzdem zusätzlich auf die Uhr, also **Weg B ist ohnehin Pflicht** | ja, Teil des Konzepts |

**Empfehlung: Weg B als Standard, plus ein begrenzter Roh-Schnappschuss-Ring als Absicherung, plus Kalibrierläufe für die Entwicklung.**

1. **Weg B (Pflicht):** Der Schätzer läuft auf der Uhr, weil Workout, `hrq` und Phase B ihn dort brauchen. Er schreibt `CADENCE`-Records mit Güte und Streuung. Es wird nur auf Fenster angewendet, deren Aktivität über der Ruheschwelle liegt (spart CPU).
2. **Schnappschuss-Ring (Absicherung gegen „Information verloren"):** getrennte Dateien `/h/<seq>.7r` mit `rec_size` = 784 B (16 B Kopf + 768 B = ein 128-Sample-3-Achsen-Fenster). Aufgenommen wird höchstens **ein Fenster alle 10 min** und höchstens **24 pro Tag**, bevorzugt bei niedriger Güte oder Abweichung zwischen `steps_est` und Chip-Zähler (dort steckt die Lernchance). Das sind ≈ 19 KB/Tag; Ring fest **≤ 256 KiB** (≈ 8 % des Flash, ≈ 13 Tage), eigener Ring neben dem Tageslog. RAM: Staging 768 B (alternativ 0 B, wenn das Fenster beim Flush direkt aus dem Ring geschrieben wird – dann nur das letzte Fenster, schlechtere Auswahl). Mit Schnappschüssen lässt sich der Schätzer später **gegen echte Daten neu bewerten und neu parametrieren**, ohne ein Rohdaten-Dauerprotokoll.
3. **Kalibrierläufe (Entwicklung, vor Schritt 2):** gekennzeichnete Läufe (Strecke, Tempo, Handhaltung, Negativkontrollen aus A4), mit denen Autokorrelation und FFT **offline verglichen** werden. Vorschlag: Rohdaten über den **vorhandenen** Motion-Service der **unveränderten** Firmware aufzeichnen (der notifiziert XYZ bei jeder Änderung im 100-ms-Takt, `MotionController.cpp`: `OnNewMotionValues`, sobald ein Client die Characteristic abonniert) mit einem Linux-BLE-Skript auf deinem Rechner. Grenzen **[A]**: Zeitstempel sind Empfangszeit am PC (Jitter), Paketverlust möglich, kein Gadgetbridge parallel (eine Verbindung); die Aufnahmen sind daher für Algorithmus-Vergleich gut, nicht für Zeitpräzision. Ich liefere das Skript; es braucht einen Rechner mit BLE bei dir (die Cloud-Session hat keinen). Alternativ später `RAWBLOCK`-Lab-Mode (§1.7) auf der Uhr.

**FIFO-Variante (Runde 3: gegen RAM, Akku und I2C-Last bewertet).**

*Befund im Code* **[V]**: `bma4_read_fifo_data`, `bma4_set_fifo_wm`, `bma4_get_accel_fifo_filter_data` (und `bma4_set_fifo_config`, `bma4_set_fifo_down_accel`) stehen in `src/drivers/Bma421_C/bma4.h`; im InfiniTime-Code gibt es **keinen Aufruf**. Accel-Frame im FIFO: **6 B** (`BMA4_FIFO_A_LENGTH`), headerlos möglich (`BMA4_FIFO_HEADER` abschaltbar). Register: `FIFO_LENGTH` 0x24/0x25, `FIFO_DATA` 0x26, `FIFO_DOWNS` 0x45 (2ⁿ-Downsampling, Bit 7 = gefilterte Daten), `FIFO_CONFIG_0/1` 0x48/0x49. `Bma421::Read/Write` sind **öffentlich** → FIFO lässt sich ohne Änderung an `Bma421.cpp` steuern (kein neuer Upstream-Berührungspunkt). I2C läuft mit ≈ 390 kHz (`main.cpp`, `MaxTwiFrequencyWithoutHardwareBug`) auf einem Bus, den Touch-Controller und HRS3300 mitbenutzen. Aktuell: `ODR 100 Hz`, `NORMAL_AVG4`, `CIC_AVG_MODE`; gelesen wird alle 100 ms **ein** Wert – also Punktabtastung ohne Anti-Alias-Filter.

*Idee:* Der Sensor puffert bei 100 Hz im FIFO; die Uhr leert den FIFO per Zeitgeber in Blöcken (kein INT-Pin nötig), dezimiert **in Software mit Anti-Alias-Filter** auf 10 Hz und füttert damit den Schätzer. Die vorhandene 10-Hz-Abfrage des `MotionController` bleibt **unverändert** (Wrist-Raise-Erkennung, Rebase-Ruhe); FIFO ist ein **zweiter, paralleler Leser**.

| Größe | Wert **[A]** (aus den Registerfakten oben abgeleitet) |
|---|---|
| Datenrate | 100 Hz × 6 B = **600 B/s** |
| FIFO-Tiefe | vermutlich **1 KiB** ≈ 170 Frames ≈ 1,7 s – **nicht verifiziert [?]**, wird per Messung bestimmt (warten, `FIFO_LENGTH` lesen) |
| Lesetakt | alle 200 ms (jeder 2. `SystemTask`-Takt) = 20 Frames = **120 B**; Reserve ≈ 8× gegen Stalls, z. B. Flash-Erase im selben Task (≈ 50–400 ms) |
| I2C-Last | 600 B/s × 9 Bit / 390 kHz ≈ **14 ms/s ≈ 1,4 %** Bus-Auslastung (+ ≈ 1,5 ms/s Overhead) gegenüber ≈ 0,3–0,5 ms/s heute; ein Transfer ≈ 2,8 ms – ein gleichzeitiger HRS3300-Zugriff wartet höchstens so lange (TwiMaster serialisiert) |
| RAM | Lesepuffer **120 B** + Dezimierer-Zustand (z. B. CIC 3. Ordnung: 216 B für 3 Achsen, ohne Multiplikationen; FIR bräuchte je Tap ≈ 6 B) ≈ **+0,3–1 KB**; der 3-Achs-Ring (768 B) bleibt der gleiche |
| Flash (Code) | ≈ +0,5–1 KB |
| Akku | Sensorstrom unverändert (läuft schon mit 100 Hz); Zusatz = I2C-Bus-Zeit ≈ **< 0,1 mAh/Tag** (≤ 0,06 %) **[A]**, CPU für Filter vernachlässigbar |
| Filtergüte (Beispiel CIC³, R = 10) | Amplitude bei 3,7 Hz ≈ −6 dB (Droop, für die Frequenzschätzung unschädlich), bei 6 Hz ≈ −18 dB (diese Anteile würden sonst auf 4 Hz falten) – **nur Rechenbeispiel**, die Filterwahl entscheidet ein Offline-Vergleich |

*Was FIFO löst und was nicht:*

* **Löst:** das **Aliasing**: Energie oberhalb 5 Hz wird vor der Dezimierung gedämpft statt hineingefaltet. Damit verschwinden die falschen Harmonischen im Band; das obere Kadenz-Ende (> 180/min) wird **nicht mehr durch Faltung**, sondern nur noch durch die Auflösung begrenzt.
* **Löst nicht:** Nyquist bei **10 Hz** Ausgabe bleibt 5 Hz; eine Schrittfrequenz von 3,7 Hz (220/min) liegt knapp darunter, ihre 2. Harmonische (7,3 Hz) wird **abgeschnitten**, nicht ausgewertet. Wer die Harmonischen zur Stride/Step-Zuordnung braucht, braucht **25 Hz** Ausgabe: Fensterring dann 320 Samples × 3 × 2 B ≈ **1,9 KB** statt 768 B (≈ +1,1 KB). Das ist eine Messfrage, keine Vorabentscheidung.
* **Nebenwirkungen/Risiken:** (i) FIFO-Konfiguration ist ein Eingriff in einen laufenden Sensor (Register 0x45/0x48/0x49) – erst nach Validate, abschaltbar, im Safe-Mode aus; (ii) die **Feature-Engine** (Schrittzähler) hängt am ODR: **den ODR nicht ändern** (bleibt 100 Hz), damit Schritt 1 nicht verfälscht wird; (iii) das **Hardware-Downsampling** (`FIFO_DOWNS`) dokumentiert der Header nicht ausreichend (ob mit Mittelung) → **nicht benutzen**, in Software dezimieren; (iv) FIFO-Überlauf bei langem Stall → Lücke im Fenster, wird erkannt (`FIFO_LENGTH` nahe voll / Overflow-Flag im Status) und als Lücke markiert, nicht interpoliert.

*Empfehlung:* **Ja, FIFO als Eingang des Kadenz-Schätzers**, paralleler Leser, 100 Hz → Software-Anti-Alias → 10 Hz (25 Hz nur, wenn die Messung es verlangt). **Aber nicht blind:** Dass es das Problem löst, ist eine Annahme, die mit den **BLE-Kalibrierläufen nicht prüfbar ist** (die liefern nur 10-Hz-Punktabtastung, `CALIBRATION.md`). Dafür braucht es **100-Hz-Aufnahmen** aus dem FIFO; aus einer 100-Hz-Aufnahme lassen sich 10-Hz-Punktabtastung, gefilterte 10 Hz und 25 Hz **am PC** nacheinander erzeugen und vergleichen. Vorschlag (neu, **zu deiner Abnahme**): in §11 Schritt 1 ein **Labor-Mitschnitt** (nur Debug-Build, nach Validate, ≤ 20 min ≈ 720 KB, Display an, Datei per BLE-FS/`littlefs-do` holen), danach Schritt 2 mit der gemessenen Entscheidung. Auswirkung auf das Format: **keine neue Struktur**, nur ein Flag in `CADENCE` (bit3 `fifo_input`) und in den Schnappschuss-Dateien, damit Daten verschiedener Eingangswege unterscheidbar bleiben.

**Abgelehnt:** Weg A als Dauer-Logging (Flash voll nach Stunden, ohnehin zusätzlich Weg B nötig). **Entscheidung bei dir vor Schritt 2** (§D2).


### 1.9 Zwei Schichten: Historie (U) und Fork (F)

Wegen §U wird das Datenmodell in zwei **getrennte Dateifamilien** geschnitten, damit die Historie ohne Schlaf-/Workout-/Kadenz-Code auskommt:

| | **Schicht U – Historie** (upstream-gedacht, §U) | **Schicht F – Fork** |
|---|---|---|
| Pfad / Dateien | `/f/<seq:8 hex>.7f`, Periodenwert `period_s` im Segmentkopf (Feld bei Offset 22, bisher reserviert; `fmt_minor` = 1) | `/h/<seq>.7l` (Epochen, Sessions, CADENCE, HOUR, TIMESYNC, MARK, DROP) und `/h/<seq>.7r` (Roh-Schnappschüsse) |
| Record | **`FITNESS` (0x05)**, immer 16 B | `EPOCH`, `CADENCE`, … |
| Inhalt | Schritte der Periode, HF min/avg/max über gültige Messungen, Zahl gültiger/verworfener Messungen, `hrq`, `hrf` | Aktivität, Kadenz, Sessions, Qualität im Detail |
| Periode | konfigurierbar, Standard 300 s (§7.0) | je Session (300/60/5 s) |
| Wer schreibt | kleiner **Akkumulator-Baustein** (RAM: Schritte, HF-Min/Max/Summe/Zähler), ein Flush je Periode | Recorder des Fork-Hubs |
| Abhängigkeit | nur `FS`, Zeit, Schrittzähler, `HeartRateController` | zusätzlich Kadenz-Schätzer, Sessions |

**`FITNESS`-Payload (9 B):** `steps` u16 (Schritte in der Periode, Chip-Zähler-Delta), `hr_min` u8, `hr_avg` u8, `hr_max` u8 (bpm, nur Messungen mit `hrq` ≥ 64; 0 = keine), `hr_n` u8 (Zahl gültiger Messungen), `hrq` u8 (beste Qualität der Periode), `hrf` u8 (Gründe wie §1.3, vereinigt über verworfene Messungen), `hr_n_unsure` u8. **Keine Glättung** durch uns; `hr_avg` ist der Mittelwert der **gültigen** Messungen, nicht eines geglätteten Signals. Unsichere Werte erscheinen in UI/Export als unsicher (§1.4).

**Kosten [A]:** 16 B × 288 Records/Tag = **4,6 KB/Tag** zusätzlich; Gesamtbedarf mit dem Fork-Tageslog (4,6 KB), Schlaf (≈ 7,7 KB/Nacht bei 60 s) und Sessions im Mittel **≈ 20 KB/Tag**, damit etwa **100–200 Tage** Ring in ≈ 2,7 MiB (Schnappschuss-Ring separat 256 KiB, §1.8). Der zweite Flush je Periode liegt in **derselben Wach-Klammer** (zwei Dateien nacheinander), kostet also nur einen weiteren Block-Rewrite (Verschleiß ≈ ×2 auf ≈ 0,8 Zyklen/Block/Tag [A], weit unter dem NOR-Limit). **Doppelte Schritt-/HF-Werte** in `EPOCH` (Tageslog) und `FITNESS` werden bewusst in Kauf genommen: Schicht U muss ohne Schicht F funktionieren.

**Rebase/Upstream:** Schicht U liegt in eigenem Verzeichnis (`src/components/fitness/**`); die Berührungspunkte in Upstream-Dateien bleiben die aus §10 (Hook im `SystemTask`), die Schicht-U-Anbindung braucht zusätzlich nur den Schrittzähler-/HF-Zugriff über vorhandene Controller.

---

## 2. Sleep-Tracking

### 2.1 Was ein Handgelenk-Beschleunigungssensor kann

Aktigraphie liefert **Bewegung**. Daraus lassen sich Schlaf-/Wach-Perioden mit nützlicher Genauigkeit schätzen (besonders Schlafdauer und Einschlaf-/Aufwachzeit), **nicht** Leicht/Tief/REM. HF kann zusätzlich Hinweise geben (Ruhe-HF fällt in der Nacht), aber ohne Herzschlag-Intervalle (10-Hz-PPG-FFT) **keine HRV**. Der Plan verspricht deshalb ausschließlich:

* **Wach / unruhig / ruhig** pro Minute, daraus Einschlaf-, Aufwachzeit, Gesamtschlafzeit, Anzahl und Länge von Wachphasen, ruhigste Zeit;
* kein „Tiefschlaf", kein „REM", kein Schlaf-Score. Die UI nennt die Kategorien „ruhig / unruhig / wach".

### 2.2 Algorithmus

Pro 10-Hz-Sample (aus `SystemTask::UpdateMotion`): `m = |x−x'| + |y−y'| + |z−z'|` (Ganzzahl, kein sqrt, kein Float). Pro Epoche (60 s): `act = Σm >> 2` (saturierend), `mmax` = größtes 1-s-Fenster.

Klassifikation (reine Funktion, host-testbar, kein FreeRTOS): **nutzer-adaptiv** statt fester Fremd-Koeffizienten, weil die publizierten Aktigraphie-Algorithmen (Cole-Kripke, Sadeh) auf ActiGraph-Counts kalibriert sind und unsere Einheit eine andere ist **[A]**:

1. Nachtbasislinie = robuster Perzentil-Wert der ruhigsten ~30 % der Epochen der laufenden/letzten Nacht (initial Konstante).
2. `act ≤ k1·Basis` → *ruhig*; `≤ k2·Basis` → *unruhig*; sonst *wach*.
3. Rescoring-Regeln (Mindestdauern): isolierte 1-min-„wach"-Epochen zwischen „ruhig" werden zu „unruhig"; Einschlafen = erste ≥ 10 ruhige/unruhige Minuten ohne „wach"; Aufwachen = letzte entsprechende Phase.
4. HF (falls verfügbar und `hrq ≥ 64`) nur als Zusatzfeld speichern und anzeigen, **nicht** zur Klassifikation nutzen (keine Kreislogik: Qualität unserer HF ist selbst unsicher).

Speicherbedarf des Klassifikators: Fenster von 11 Epochen × 2 B plus ~100 B Zustand.

### 2.3 Sampling gegen Akku

Die 10-Hz-Abfrage läuft **ohnehin** (§A1). Zusatzkosten der Aktivitätsakkumulation sind ganzzahlige Operationen im µs-Bereich je Aufruf. Teurer wären nur: Flash-Flushes (≤ 288/Tag), Hintergrund-HF (siehe §9) und – optional – Änderung des Polling. Zwei Stufen:

* **Stufe 1 (Plan):** vorhandenes 10-Hz-Polling nutzen, nichts ändern.
* **Stufe 2 (Hardware-Experiment, nicht im Plan zugesagt):** BMA-FIFO mit 25–50 Hz, `SystemTask`-Periode während Session 1 s. Spart Wakeups, bringt zeitgestempelte Daten für Phase B, ist aber nur auf echter Hardware validierbar und berührt `SystemTask` stärker (Upstream-Branch `power-optimization-increase-system-task-period` zeigt die Richtung).

### 2.4 Manuell oder automatisch?

**Empfehlung: manueller Start** (Sleep-App oder Quick-Shortcut), automatische Erkennung **nur nachträglich**:

* Auto-Start aus Handgelenkbewegung ist unzuverlässig (Lesen im Bett, Fernsehen) – fehlerhafte Starts kosten Akku (HF-Hintergrund) und füllen das Log.
* Das fünfminütige Tageslog (§1.5) läuft immer; „Ich habe vergessen zu starten" wird im Sync-Tool/der App **nachträglich** aus dem Tageslog als *grobe* Schätzung rekonstruiert (5-min-Auflösung, klar als „geschätzt" markiert).
* Auto-**Stop** ist sinnvoll: Session endet, wenn nach der Weckzeit-Obergrenze 20 min durchgehend „wach" erkannt werden oder nach 14 h.

---

## 3. Smart-Wake-Wecker

**Stand Runde 2:** Smart-Wake wird erst **nach** der Statistik-App und erst entschieden, wenn du echte eigene Schlafdaten gesehen hast (§11 Schritt 7). Überzeugt die Phasenerkennung nach **vier Wochen** nicht, wird er nicht gebaut. Unmittelbar vor Schritt 7 wird die **Basis neu geprüft** (Upstream-`main` hat Multi-Alarm mit `index`-API; der Wecker soll auf der Alarm-Infrastruktur aufbauen).

### 3.1 Bringt es etwas?

Ehrliche Antwort: **vermutlich wenig, und nicht messbar belegbar auf diesem Gerät.** Wecken „in der Leichtschlafphase" setzt eine Phasenerkennung voraus, die wir nicht haben (§2.1). Was wir haben, ist **Bewegung**: Eine erkannte unruhige Phase im Fenster ist ein plausibler, aber schwacher Proxy für leichten Schlaf/Aufwachnähe. Realistischer Nutzen: (a) der Wecker klingelt im Mittel etwas früher als die Obergrenze, gerade wenn man ohnehin unruhig war, (b) ein sanfter Vibrationsanstieg. Ob das subjektiv besser ist als ein fester Wecker, ist ohne Referenzgerät nur über eigenes Tagebuch zu prüfen (§12). Ich verspreche keine Verbesserung.

### 3.2 Reuse der Alarm-Infrastruktur

* Der **bestehende Alarm bleibt die Obergrenze.** Smart-Wake ist kein zweiter Timer, sondern eine Entscheidungsschleife *vor* der Obergrenze. Wird die Entscheidung nie getroffen (Logik hängt, Session beendet, Reboot), klingelt der unveränderte `AlarmController`-Timer pünktlich. Das ist der geforderte Zwangs-Fallback und kostet keine neue Zuverlässigkeitsfläche.
* Kopplung nur an drei Methoden: `DisableAlarm()` (stoppt den Timer), `SetOffAlarmNow()` (öffentlich, löst Alarmbildschirm aus), `IsAlerting()`/`StopAlerting()` (Wiederholung/Einmalalarm sind dort schon geregelt: bei `recurrence = None` wird deaktiviert, sonst automatisch neu geplant). Das Weck-UI ist das vorhandene Alarmfeld – kein Parallelbau.
* Konfiguration (Fenster in Minuten, Smart an/aus) liegt in der eigenen Datei `/h/swake.dat`, **nicht** in `/alarm.dat`.
* Auf Upstream-`main` hat `AlarmController` Multi-Alarm-API (`index`); der Adapter (≈ 20 Zeilen) bildet die drei Methoden darauf ab. Das ist der erste Rebase-Test.

### 3.3 Entscheidungslogik

Fenster `[T−W, T]` (z. B. W = 30 min). Pro Epoche (60 s) im Fenster: wecken, wenn die letzten 3 Epochen mindestens zwei „unruhig/wach" enthalten **und** davor mindestens 5 Epochen „ruhig" lagen (= Übergang statt Dauerunruhe) und frühestens `T−W`. Beim Auslösen: `MARK(reason)` ins Log, dann `DisableAlarm(); SetOffAlarmNow();`. Vibration: Pulsfolge mit wachsender Dauer (≤ 255 ms je Puls, Hardware-Grenze).

**Fallbacks:** Keine Auslösung → Alarmzeit `T` klingelt über den Original-Timer. Smart-Wake-Zustand ist nur RAM; nach Reboot im Fenster fällt alles auf den Original-Timer (der aus `/alarm.dat` neu geplant wird). Akkuwarnung < 15 %: Smart-Wake wird beim Start abgelehnt; Alarm läuft normal.

---

## 4. Workout-App

### 4.1 Zustandsautomat

```
Idle ──start──▶ Armed(3 s) ──▶ Running ◀──resume── Paused
                              │ ▲ pause │
                              ▼ │       ▼
                           (Autopause)  Stopping ──▶ Summary ──▶ Saved ──▶ Idle
Running/Paused ──Akku≤5 %/Reboot-Recovery──▶ Saved(reason)
```

`Running` startet eine Session (SESSION_START, Epoche 5 s), schreibt `steps`, `cad`, `act`, `hr/hrq/hrf`, `bat`. Distanz/Pace sind **Schrittschätzungen** (Schrittlänge aus Nutzereingabe/Größe, nur grobe Werte, im UI als „≈ (Schritte)" gekennzeichnet; keine GPS-Pace). Auto-Pause nur auf Bewegungsbasis.

### 4.2 LVGL-Screens (nur vorhandene Widgets)

1. Start (Art wählen: Laufen/Gehen/Anderes; Start-Button),
2. Live: Dauer, Schritte, HF **mit Qualitätsmarker**, ≈-Distanz,
3. Pause/Stop,
4. Zusammenfassung (Dauer, Schritte, ≈Distanz, Ø **gültige** HF + Anteil gültiger Zeit, Max erst nach Plausibilitätsfilter),
5. Verlauf (Liste der letzten Workouts aus den Aggregaten/SESSION-Records).

### 4.3 Display-aus, Reboot, leerer Akku

* **Display-aus:** Die Session läuft in `SystemTask`/Recorder weiter; Epochen entstehen weiter (10-Hz-Polling läuft). **HF bei Display-aus ist an die Nutzer-Einstellung gebunden** (§A1). Zwei Varianten: (a) Wake-Lock (`DisableSleeping`) mit niedriger Helligkeit während der Session – gute HF-Dichte, hoher Akkuverbrauch (LCD dominiert, [A]); (b) Display darf ausgehen, HF dünn (Hintergrundintervall). **Entschieden (S.3 #4):** (b) – das Display darf ausgehen, die HF ist dünn. Dichte HF kostet Akku für Daten, die wegen Cadence-Locking ohnehin unzuverlässig sind. Variante (a) wird **nicht** gebaut; **neu bewerten, sobald PPGv2 gelandet ist.**
* **Reboot:** `active.dat` → Session wird mit `recovered` geschlossen; **nie** automatisch fortgesetzt.
* **Akku leer:** bei ≤ 5 % Flush + SESSION_END(`battery`); danach nichts mehr. Beim Hard-Off geht höchstens das letzte Flush-Intervall verloren (Workout: ≤ 60 s, §1.6).

---

## 5. Statistik-App

**Entscheidung: Aggregation beim Schreiben** (Stunden-Records in `/h/sum-<jahr>.7l`) plus Rohdaten nur für Detailansichten.

Begründung: Eine Monatsansicht aus Roh-Epochen (30 Tage × ~17 KB ≈ 500 KB) wäre ein SPI-Dauerlesen im UI-Task – bei 16-B-Blöcken und LittleFS-Cache ist das nicht in einem LVGL-Tick machbar. Aus Stundenaggregaten: 30 × 24 × 16 B = **11,5 KB**, in 256-B-Stücken im Refresh-Callback gelesen, RAM < 1 KB (30 Tages-Bins à ≈ 16 B).

* Wochenansicht: 7 Balken (Schritte, aktive Zeit, Schlafzeit) per `lv_chart` (bereits aktiviert).
* Monatsansicht: 30 Balken; Wochenmittel in Textzeile.
* HF: Ruhe-HF-Trend = Median **gültiger** nächtlicher Werte; Darstellung unsicherer Werte wie §1.4 (hohl/grau mit „?", nie eingerechnet; Zeile „n % der Zeit valide").
* Schreiben der Stundenaggregate: bei Stundenwechsel aus RAM-Akkumulatoren; beim Boot rekonstruiert aus den letzten ≤ 12 Epochen des Tageslogs.
* UI blockiert nie: pro `Refresh()` höchstens ein 256-B-Chunk.

---

## 6. Atemübung

Klein halten: **eine App, zwei Programme, Vibration + kleine LVGL-Animation**, geschätzt ~3–4 KB Flash [A] (nur `lv_arc`/`lv_anim`, bereits vorhanden).

**Wie ein echter beruhigender Effekt wahrscheinlicher wird** (deine Rückfrage): Das Programm folgt dem, was belegt ist, nicht der HF-Kopplung:

* **Ausatmung länger als Einatmung** und langsamer Rhythmus. Programm 1: 4 s ein / 6 s aus (≈ 6 Atemzüge/min). Programm 2: **„Cyclic Sighing"** (zwei kurze Einatmungen, lange Ausatmung), 5 min/Tag. Die stärkste Evidenz, die ich dafür gefunden habe, ist **eine** randomisierte, remote durchgeführte Studie (n = 111, 5 min täglich über einen Monat, [Balban et al. 2023, Cell Rep Med](https://pmc.ncbi.nlm.nih.gov/articles/PMC9873947)): alle Gruppen verringerten Angst, Cyclic Sighing verbesserte die positive Stimmung am stärksten und senkte die Atemfrequenz stärker als Achtsamkeitsmeditation; Zusammenfassung: [Stanford Medicine](https://med.stanford.edu/news/insights/2023/02/cyclic-sighing-can-help-breathe-away-anxiety.html). Eine systematische Übersicht (Brain Sciences 2023) beschreibt gemischte Ergebnisse. **Das ist kein Beleg für eine Wirkung auf einem Handgelenk-Gerät.** Meine Suche fand keine Studie zu genau „6/min per Vibration"; die Behauptung „6 Atemzüge/min ist optimal" habe ich **nicht** belegt und stelle sie nicht als Fakt auf.
* **Haptik ohne Amplitude** (GPIO an/aus, Pulse ≤ 255 ms): Einatmung = leichte 30-ms-Ticks, 1/s, Ausatmung = ein einzelner langer Impuls (~200 ms) zu Beginn, dann Stille. Augen zu, Display aus, Nutzbar ohne Hinsehen. Die Muster sind eine Hypothese; Feintuning nur subjektiv per Gefühl (§12).
* Dauer fest 5 min, dann dreifacher Abschlussimpuls.

**HF-Kopplung, ehrlich:** Es gibt **keine** HRV-/RSA-Messung (10 Hz, FFT-Peak ohne Schlag-zu-Schlag-Intervalle). Die Kopplung ist darauf beschränkt: (1) Ruhe-HF als Zahl **vor** und **nach** der Übung mit Qualitäts-Marker, (2) kein Biofeedback-Regelkreis, keine „Stress"-/HRV-Aussage. Sinkt die HF, ist das ein Hinweis, kein Messwert für Beruhigung – mit Beschriftung „HF (Schätzung, Qualität: …)".

---

## 7. Sync-Architektur – Entscheidungsvorlage

> **Stand #749:** Das Issue liegt in `InfiniTimeOrg/InfiniTime` (GitHub). Ich kenne den Inhalt **nur aus deiner Wiedergabe [M]** (§U) und kann ihn nicht prüfen; Alter, letzte Kommentare und etwaige Einwände der Maintainer sind mir unbekannt. Der Abschnitt ist damit besser fundiert als zuvor (Entwurf liegt vor), aber der **Entwurf selbst ist nicht entschieden**. Die Ausrichtung in §7.0 ist eine Ausrichtung am *Entwurf*, nicht an einer Spezifikation.

> **Alle Gadgetbridge-Aussagen in diesem Abschnitt sind [U] unverifiziert** (Mirror-Stand Dezember 2024, siehe A3). Sie werden erst nach dem Lesen des Codeberg-Stands zu Entscheidungsgrundlagen.

### 7.0 Abgleich mit dem #749-Entwurf (Record-Aufbau und Protokoll)

Vorgabe: **am Entwurf ausrichten, nicht frei erfinden; Abweichungen begründen.** Zuerst die Zuordnung, dann die Abweichungen.

| Punkt im #749-Entwurf **[M]** | Übernommen als | Abweichung / Begründung |
|---|---|---|
| Konfigurierbarer Erfassungszeitraum | Periode, Standard **300 s**, wählbar 60–900 s; persistiert in `/f/period.dat`; im Segmentkopf als `period_s` (§1.9). | Fork-Sitzungen (Schlaf 60 s, Workout 5 s) haben **eigene** Perioden und gehören nicht in diesen Dienst. |
| Schritte + HF pro Periode akkumuliert | Record `FITNESS` (0x05): `steps` u16 + HF min/avg/max + Anzahl gültiger Messungen (§1.9). | – |
| Record mit Zeitstempel im Ringpuffer | Segment-Ring im externen Flash (Segmentdateien wie §1.2/§1.6); Zeitstempel **absolut u32** im Record-Kopf. | **Delta-kodierte Zeitstempel (im Entwurf diskutiert) nicht übernommen:** feste 16-B-Records mit CRC lassen sich nach Stromausfall/Teilschreibung selbst resynchronisieren und zufällig adressieren; Delta-Kodierung bräuchte Zustand/Anker. Ersparnis wäre bei 288 Records/Tag ohnehin klein (< 1 KB/Tag). Auf dem **Draht** darf ein Wire-Format später delta-kodieren, ohne das Speicherformat zu berühren. |
| Speicherort RAM / Flash / hybrid (offen) | **Hybrid:** RAM-Akkumulatoren, ein Flush je Periode (5 min) in den Flash-Ring. | Begründung aus §1.6: ≈ 288 Flushes/Tag ≈ 0,4 Erase-Zyklen/Block/Tag; reiner RAM-Puffer verliert Daten bei Reboot/Akku leer, reiner Flash-Betrieb je Probe wäre unnötiger Verschleiß. |
| HF als min/avg/max je Periode | **übernommen** (`hr_min`, `hr_avg`, `hr_max`) | **Erweiterung:** gebildet **nur aus Messungen mit Qualität ≥ „mittel“** (`hrq` ≥ 64, §1.4); `hr_n` = Zahl gültiger, `hr_n_unsure` = Zahl verworfener Messungen; `hrq` und `hrf` (Gründe) werden mitgeführt. Das ist eine Pflicht aus Phase A und kein Widerspruch zum Entwurf: Leser, die die Zusatzbytes nicht kennen, ignorieren sie. |
| Getrennte Strukturen für Schritte und HF | **nicht übernommen:** ein Record `FITNESS` | Die Absicht („Nur-Schritte-Nutzer sollen keine HF-Kosten tragen“) ist erfüllt, weil die Record-Größe fest 16 B beträgt: HF-Felder sind 0, ein Nur-Schritte-Nutzer zahlt **kein** Byte mehr. Getrennte Strukturen würden zwei Dateifamilien und zwei Flushes erzwingen. Auf dem Draht kann der Dienst beide Ströme getrennt ausliefern, falls die Maintainer das wollen. |
| FitnessDataService, vier Characteristics | **übernommen**, siehe unten | Konkrete Byte-Layouts sind im Entwurf **nicht** festgelegt (nach deiner Wiedergabe); alles unter „von mir festgelegt“ ist eigene Wahl und leicht änderbar. |
| Versionsfeld | Characteristic **Version** (u16: Protokoll-Version; u16: Record-Layout-Version) | – |
| Bluetooth-Physical-Activity-Monitor-Service-Spec (Verweis) | **noch nicht gelesen [?]** | Ob Record-Felder/UUIDs sich an die Spec anlehnen sollten (der Entwurf verweist darauf), prüfe ich, sobald die Spec lesbar ist (Domain wäre `www.bluetooth.com`, zu nennen, sobald ich sie brauche). Aus dem Gedächtnis weiß ich nur, dass diese Spec Schritt-, Herz-/Atem- und Schlaf-Aktivitätsdaten kennt – **nicht verifiziert**. |

**Service-Schnitt (nach #749, Details von mir festgelegt):**

| Characteristic | Zugriff | Inhalt |
|---|---|---|
| **Period** | read/write | u16 Sekunden. Schreiben ändert die Periode **ab der nächsten Periodengrenze** und startet ein neues Segment (alte Records behalten ihre Periode). |
| **Commands** | write | `0x01 GET_FROM(ts u32)` – Daten ab Zeitstempel bereitstellen; `0x02 DELETE_RANGE(ts_from u32, ts_to u32)` – Bereich löschen (nur abgeschlossene Segmente; der Löschbefehl ist die Quittung für erfolgreiche Übertragung); `0x03 ABORT`. |
| **Data** | read | Block aus `[block_seq u16][n u8][rsv u8]` + n × 16-B-Records, höchstens `MTU−4` Byte (bei MTU 23: **1 Record** je Lese-Vorgang, bei MTU 247: 14). Jeder Read liefert den nächsten Block; leerer Block (`n = 0`) = Ende. |
| **Data-available** | notify | `[ts_first u32][count u16]` – Daten zum Abholen bereit (nach `GET_FROM`) bzw. neue Periode abgeschlossen (nur wenn abonniert). |
| **Version** | read | s. o. |

**Sicherheitsabweichung [A]:** `Commands` (inkl. Löschen) und `Period` verlangen **verschlüsselte Verbindung** (`BLE_GATT_CHR_F_WRITE_ENC`), anders als `FSService`, das keine Flags dieser Art setzt (A1). Ob das mit Gadgetbridge-Pairing zusammenpasst, ist **[U]**.

**Speicher- vs. Draht-Format:** Das Speicherformat (§1.9) und das Wire-Format (die Blöcke oben) sind **entkoppelt**. Ändert sich der Entwurf, ändert sich nur die dünne Dienst-Schicht; gespeicherte Daten bleiben gültig. Das ist der Grund, den Dienst **nicht jetzt** zu bauen: Der Entwurf ist nicht entschieden, und ohne Gadgetbridge-Client (nach Maintainer-Aussage nicht vorhanden **[M]**) hat er nur das Linux-Tool als Gegenstelle.

Ausgangslage (A3, [U]): Gadgetbridge (Mirror) holt nichts nach, speichert Handy-Zeit, kennt keine Qualität/Schlaf/Sessions. **Wer ein Ziel „Sync zu Gadgetbridge" hat, pflegt am Ende ein zweites Repo (GB-Fork)** – bei Optionen (a) und (d) sicher, bei (b) nur ein kleines Linux-Tool, bei (c) idealerweise keins.

| | **(a) GATT-Service + GB-Fork** (jetzt als **#749-konformer FitnessDataService** zu lesen, §7.0; nur Schritt-/HF-Historie, nicht Schlaf/Workout) | **(b) Logs als Dateien über BLE-FS + eigenes Linux-Tool** | **(c) Upstream-Protokoll mitgestalten** | **(d) BLE-FS-Client in einem GB-Fork** (Variante von a/b) |
|---|---|---|---|---|
| Firmware-Aufwand | mittel: neuer Service in `NimbleController` (Service-Definition, Pacing, Fetch-Protokoll) – berührt 1 weiteren Upstream-File, ca. +3–4 KB Flash [A] | **keiner** – nutzt `FSService` v4 (LISTDIR/READ) | hoch + Diskussion, Zeithorizont Jahre | **keiner** |
| Gegenstelle | GB-Fork: Fetch-Pfad, Parser, DB-Migration, UI | Linux-Skript (BlueZ/`bleak`), Parser | GB + InfiniTime upstream | GB-Fork: FS-Client (Adafruit-Protokoll), Parser, DB, UI |
| Wartung über Zeit | **hoch**: zwei Repos; Gadgetbridge ändert sich schnell (Codeberg, GreenDAO-Schema, Geräte-Abstraktion) | **niedrig**: Tool entkoppelt; ändert sich nur, wenn *unser* Format sich ändert | niedrig für uns, wenn es klappt | hoch (wie a) minus Firmware-Seite |
| Rebase-Fähigkeit Firmware | schlechter (zusätzliche Datei im BLE-Pfad) | **am besten** (kein BLE-Code) | am besten, falls gemergt | am besten |
| Zwei Repos? | **ja** | nein (Tool kann im Fork liegen) | idealerweise nein | **ja** |
| Upstream-fähig | **Historie: Kandidat** (§U), Schlaf/Workout nein | nein | unwahrscheinlich | nein |
| Funktioniert mit „Gadgetbridge als Alltags-Companion" | ja (Zielbild: Daten in GB) | **nein**: BLE-FS und GB teilen sich die eine Verbindung; man trennt GB, holt per Linux, verbindet neu | ja, wenn akzeptiert | ja |
| Push/Live-Daten (HF live, Steuerung vom Handy) | ja (Notify, Control-Characteristic) | nein | je nach Protokoll | eingeschränkt |
| Sicherheit | eigene Characteristics können `*_ENC` verlangen (Pairing) | BLE-FS bleibt **dauerhaft aktiviert** nötig (`DfuAndFsMode=Enabled`); ohne Encrypt-Flags kann jeder in Reichweite lesen/schreiben/löschen **[? NimBLE-Pairing-Erzwingung ungeprüft]** | – | wie (b) |
| Durchsatz | Notify-Pacing, gut kontrollierbar | READ-Pacing des FS-Protokolls; 3 MiB Voll-Sync dauert ~Minuten **[A, nicht gemessen]**; inkrementell (19 KB/Tag) Sekunden | – | wie (b) |
| Entwicklungsrisiko | zwei Seiten gleichzeitig debuggen | geringstes: Format lässt sich in Sim + Linux-Tool + `littlefs-do` testen | Abhängigkeit von Fremdzeitplänen | GB-Seite aufwändig |

**Zu (c):** Die Vision sagt ausdrücklich „InfiniTime is not to be used for medical or other health tracking purposes", und `AI_USAGE.md` (Upstream-`main`) verbietet KI-erzeugte Commit-Texte, Doku, Code-Kommentare und Co-Author-Zeilen sowie autonomes Vibe-Coding (§U). (c) ist deshalb **kein Pfad** und wird nicht verfolgt.

**Entschieden (S.3 #2, korrigiert in Runde 3):** zweistufig; ein **zu #749 inkompatibler privater Dienst** entfällt. Ein #749-konformer Dienst bleibt Option (e).

1. **Jetzt (b):** Das Datenformat und die Speicherung lassen sich ohne jede GB-Arbeit und ohne Firmware-Protokoll ausliefern. Ein kleines Linux-Tool holt `/h/*.7l` per BLE-FS und lädt es in SQLite/CSV; im Simulator liefert `littlefs-do` dieselben Dateien. Das reicht, um Sleep/Workout/Phase B ernsthaft zu entwickeln und zu validieren.
2. **Später (d):** **FS-Client in einem GB-Fork** (liest dieselben Dateien): kein Firmware-Mehraufwand, keine zusätzlichen Upstream-Berührungspunkte. Nachteil: dauerhaftes BLE-FS-Enable (Sicherheitsfrage F5) und kein Live-Kanal. Ob (d) überhaupt gangbar ist, hängt vom echten Codeberg-Stand ab [U] (§11 Schritt 5 liefert nur (b); (d) wird erst danach entschieden).

**Was Schritt 5 daraus macht (Stand Runde 3):**

1. **Schritt 5 bleibt (b):** BLE-FS + Linux-Tool liest `/h/*` und `/f/*` – das einzige Mittel, **Schlaf, Workout, Kadenz-Records und Schnappschüsse** zu holen, die nie in einen Standard-/Upstream-Dienst gehören.
2. **Danach entscheiden** (nach Lesen des Codeberg-Stands, §11 Schritt 0, und nach Rückmeldung in #749): (e) **FitnessDataService** für die Historie (§7.0) *oder* (d) FS-Client im Gadgetbridge-Fork. (e) hat die Chance, auf beiden Seiten upstream zu landen; (d) ist ohne Firmware-Arbeit, aber nur im Fork lebensfähig.
3. **Kein privater Dienst**, der dem #749-Entwurf widerspricht.

Wichtig: Ich konnte den heutigen GB-Stand (Codeberg) und den Infinisleep-Fork nicht lesen; der Aufwand für (d) ist daher grob **[A][U]**.

---

## 8. Ressourcen-Budget

**Baseline Flash (offizielles 1.16.1-Binary, siehe `SETUP.md`):** Slot-Nutzbar 474 632 B, Image ≈ 386 176 B, **frei ≈ 88 456 B (≈ 86 KiB)**. **Baseline RAM: unbekannt** (kein eigener Build).

Schätzmethode: Thumb-2 bei `-Os` ≈ 8–12 B/Quellzeile Logik, LVGL-lastiger UI-Code ≈ 15–20 B/Zeile (viele `lv_*`-Aufrufe), keine `printf("%f")`/Float-Formatierung (zieht Newlib-Float-Code nach). **Alle Werte [A], werden nach dem ersten echten Build durch Messung ersetzt.**

| Baustein | Flash (KB) | RAM statisch (B) | Anmerkung |
|---|---|---|---|
| Core: Format, Recorder, Ring, Wake-Klammer | 4–6 | ≈ 500 (RAM-Ring 256, Akkus, Zustand) | reine Logik, hostgetestet |
| Historie (Schicht U, §1.9): Akkumulator + Flash-Ring | 2–3 | ≈ 150 | `FITNESS`-Record, Perioden-Flush |
| Kadenz-Schätzer (§1.8) | 1,5–2,5 | ≈ 900 (3-Achs-Ring 768 B, geteilt mit Phase B) + 770 Schnappschuss-Staging (optional) | Weg B, gegen Baseline aus Schritt 0 prüfen |
| Sleep (Klassifikator + App) | 6–8 | ≈ 150 | App-Objekt lebt nur beim Öffnen im LVGL-Pool |
| Workout (FSM + 5 Screens) | 6–9 | ≈ 150 | |
| Statistik (Charts, Chunk-Leser) | 5–7 | ≈ 100 | `lv_chart` schon vorhanden |
| Smart-Wake | 2–3 | ≈ 50 | |
| Atemübung | 3–4 | ≈ 30 | |
| Sync: (b)/(d) | 0 | 0 | kein Firmware-Code |
| Sync: (a) | 3–4 | ≈ 200 | entfällt (S.3 #2), nur der Vollständigkeit halber |
| **Phase A gesamt** | **≈ 30–43** | **≈ 2 050–3 350** (mit FIFO-Eingang ≈ +0,3–1 KB, §1.8) | inkl. Kadenz und Historie; ohne Schnappschuss-Staging ≈ 1 900–2 400 |
| Phase B (DSP, später) | 4–7 | **≈ 3 500** (siehe §C) | |
| **Phase A + B** | **≈ 32–47** | **≈ 5 000–5 800** | Kadenz-Ring wird in Phase B mitbenutzt (kein Doppelbedarf) |

Bewertung: gegen 86 KiB Headroom passt Phase A inkl. Phase B und sogar (a) **mit etwa 40–55 KiB Reserve** **[A]**. Bestehende Apps müssen **nicht** weichen, solange die Messung nach dem ersten Build nicht widerspricht. **Abbruchkriterium:** Sobald ein Schritt in §11 das Image um mehr als 15 KiB vergrößert oder das freie Flash < 25 KiB fällt, melde ich das mit Zahlen und schlage konkret Kandidaten vor (die großen Posten sind erfahrungsgemäß Watchfaces und Spiele – das prüfe ich dann mit `.map`-Zahlen, nicht vorab). RAM: Gate = minimal-freier Heap (SystemInfo/`xPortGetMinimumEverFreeHeapSize`) ≥ vorab gemessener Baseline − 6 KiB.

---

## 9. Akku-Auswirkung

Alle Zahlen **[A]**. Ich habe weder die HRS3300-Stromaufnahme im Messbetrieb noch die BMA-Ströme verifiziert; Datenblätter waren nicht erreichbar. Die Struktur ist daher eine **Formel mit benannten Unbekannten**:

* **Immer schon vorhanden:** 10-Hz-Polling des BMA (Wakeups, TWI-Transfers) und die 100-ms-Task-Schleife. Phase A fügt dort nur ganzzahlige Rechnung hinzu → ≈ 0.
* **Flash-Flushes:** ≤ 288/Tag × (SPI/Flash-Wake + Erase/Program, einige 10 ms mit mA-Strom) → im Bereich 10⁻² mAh/Tag, vernachlässigbar neben Display und HF.
* **Hintergrund-HF (dominanter Posten):** `ΔI_avg ≈ (t_mess / Intervall) × I_HRS`. Ein Messversuch braucht mindestens Aufwärmen plus 6,4 s Fensterfüllung, bis zum Limit 30 s. Beispiel (Annahmen!): 15 s je 5 min = 5 % Duty, `I_HRS` ≈ 1–2 mA (geschätzt) → ≈ 50–100 µA ≈ 1,2–2,4 mAh/Tag ≈ **0,7–1,3 % von 180 mAh/Tag**. Mit Intervall 10 min halbiert sich das.
* **Workout mit Display an:** LCD-Backlight dominiert; mehrere Prozent je Stunde möglich [A]; deshalb Wake-Lock nur optional (§4.3).

Stellschrauben: HF-Hintergrundintervall (5/10/15 min), Epochenlänge, Flush-Intervall, Workout-Display-Policy, Smart-Wake nur im Fenster. **Messung ohne SWD:** `bat` (% und, falls verfügbar, mV) steckt in jedem EPOCH-Record; A/B-Nächte mit/ohne HF und mit/ohne Session liefern die Wahrheit (§12).

---

## 10. Rebase-Strategie – Upstream-Dateien, die angefasst werden

Fork-Code lebt in neuen Verzeichnissen: `src/components/health/**` (Schicht F), `src/components/fitness/**` (Schicht U, §1.9, upstream-trennbar), `src/displayapp/screens/` (**flach**, weil InfiniSim nur diese Ebene per Glob baut), `tests/fork/`, `tools/fork/`, `doc/fork/`. Berührte Upstream-Dateien, jeweils minimal:

| Datei | Änderung | Warum es nicht ohne geht |
|---|---|---|
| `src/CMakeLists.txt` | 1 `include()`-Zeile (die Quellen liegen in einer fork-eigenen `.cmake`) | neue `.cpp` müssen ins Target |
| `src/displayapp/apps/Apps.h.in` | Enum-Einträge (Sleep, Workout, Stats, Breathe), per `#include` eines fork-eigenen Fragments ein Hunk | App-ID im Enum erzwingt `AppTraits<Apps::X>` |
| `src/displayapp/apps/CMakeLists.txt` | Einträge in `DEFAULT_USER_APP_TYPES` (alternativ nur Fork-Build-Skript mit `-DENABLE_USERAPPS`, dann 0 Zeilen) | Apps müssen in der Liste stehen |
| `src/displayapp/Controllers.h` | 1 Forward-Decl + 1 Pointer-Feld `health` (am Ende) | Apps brauchen Zugriff |
| `src/displayapp/DisplayApp.h/.cpp` | `nullptr` in der positionalen Init-Liste + `Register(Health*)` (Muster wie `Register(MusicService*)`) | späte Pointer-Registrierung |
| `src/main.cpp` | Hub-Objekt anlegen, `Register`, `Init` (≈ 5 Zeilen) | Lebenszeit/Verdrahtung |
| `src/systemtask/SystemTask.h/.cpp` | 1 Pointer-Mitglied + Setter; **1 Aufruf** `health->OnMotion(...)` in `UpdateMotion()`; Hub führt Flush (Wake-Klammer) im selben Thread aus | einziger 10-Hz-Takt, einziger sicherer Schreibkontext |

**Nicht** angefasst: `Settings.*`, `AlarmController.*`, `Ppg.*`, `HeartRateTask.*`, `FS.*`, `MotorController.*`, `NimbleController.*` (nur bei Sync-Option (a), entfällt), `Bma421.*`, Bootloader, `FirmwareValidator.*`, `sdk_config.h`, `FreeRTOSConfig.h`.

**Optionale spätere Eingriffe** (jeweils einzeln begründet): `HeartRateTask::HandleSensorData` (Phase-B-Hook, Compile-Schalter; größter Rebase-Hotspot), `HeartRateTask` Option H (Messanfrage für Sessions, damit die Nutzer-Einstellung nicht angefasst wird), `NimbleController` (nur bei Option (a)).

**Rebase-Praxis:** `rerere`, ein Skript `tools/fork/rebase-check.sh` (listet berührte Upstream-Dateien und prüft, dass nur die Liste oben abweicht – **ist die Liste länger als hier, bricht der Check ab**), und der Smart-Wake-Adapter als erster Test gegen Upstream-Multi-Alarm. **Zusatz für InfiniSim:** InfiniSim listet Komponenten explizit; ein Patch `tools/fork/infinisim-fork.patch` (separates Repo, ≈ 10 Zeilen) ergänzt die Fork-Quellen; er ist ebenfalls zu pflegen.

---

## 11. Implementierungs-Reihenfolge (verbindlich, nach jedem Punkt Stopp zur Abnahme)

Die Reihenfolge stammt von dir. Jeder Punkt endet mit einer Übergabe; ohne deine Abnahme beginne ich den nächsten nicht. Auf die Uhr kommt nur, was **nach** Schritt 0 gebaut wird.

| # | Punkt | Inhalt / Ergebnis | Abnahme |
|---|---|---|---|
| **0** | **Build-Kette, RAM-Baseline, unveränderter 1.16.1-Build** | Toolchain-Domains offen → Toolchain/SDK installieren (Setup-Zeilen in `SETUP.md`), Build reproduzieren (Flash-Größe ≈ offizielles Image), **RAM-Baseline messen** (`arm-none-eabi-size`; Heap per SystemInfo-App), **unveränderten 1.16.1** bauen und die DFU-Datei übergeben. Du flashst ihn zuerst und prüfst die ganze Kette (Build → DFU → OTA → Validate-Rollback) auf bekanntem, gutem Code. **Eigene Änderungen kommen erst danach auf die Uhr.** Auf einer sealed Uhr nicht verhandelbar. Dazu: echten **Codeberg-Stand zu Gadgetbridge lesen** (A3/§7 von [U] auf verifiziert/korrigiert umstellen). | DFU-Kette läuft; Zahlen im Plan (§8) |
| **1** | **Schrittzähler** (parallel dazu **jetzt**: BLE-Kalibrierläufe, `CALIBRATION.md`; **Vorschlag zu deiner Abnahme:** 100-Hz-FIFO-Labor-Mitschnitt, §1.8) | Diagnose aus den Messdaten (A4), Parametrierung des BMA-Schrittzählers (Quellen für die 25 Parameter klären), **reproduzierbarer Test** (Protokoll A4), verifizierbarer Fix. **Zusätzlich:** gekennzeichnete Rohdaten-Aufnahmen (Gehen/Laufen/Negativkontrollen, Protokoll A4) als Grundlage für den Kadenz-Schätzer (§1.8); Vorschlag: BLE-Notify des vorhandenen Motion-Service der unveränderten Firmware mit einem Linux-Skript auf deinem Rechner. Zugleich der Test der Arbeitskette an etwas Messbarem, eine Aussage, ob der Motion-Verarbeitung zu trauen ist, und – falls die BMA-Konfiguration die Ursache ist – Klarheit über die **Rohdaten für das Sleep-Tracking, bevor ein Datenformat feststeht**. **Einziger upstream-tauglicher Teil (§U):** wird getrennt und klein übergeben, mit `// COMMENT-NEEDED`-Markern statt fertiger Kommentare (§U); Kommentare und Commit-/PR-Text schreibst du. | Messprotokoll bestanden; Rohdaten-Befund |
| **2** | **Motion-Logging** | **Voraussetzung: Kadenz-Entscheidung aus §1.8 getroffen** (Weg B + Schnappschuss-Ring – von dir bestätigt; Algorithmus Autokorrelation vs. FFT und FIFO-Eingang per Offline-Vergleich auf den Kalibrier- und Labor-Aufnahmen). **Schicht U (§1.9, Record `FITNESS`) wird mit festgeschrieben.** Speicherformat festschreiben und implementieren (§1, nun mit echten RAM-Zahlen statt Schätzungen). Zuerst reine Logik und Host-Tests in der Cloud, dann Firmware: Recorder schreibt nur das 5-min-Tageslog, Debug-Seite zeigt Zähler/freie Blöcke; Safe-Mode-Schalter (R2). | Daten über Tage auf der Uhr; Wear-Wert plausibel |
| **3** | **Schlaferkennung auf den geloggten Daten** | Klassifikator (§2) zuerst offline auf deinen echten Logs, dann Sleep-Screens; Validierung nach §12.4 (Tagebuch, Marker-Taste, Negativkontrolle). | Erkennung gegen Tagebuch plausibel |
| **4** | **Statistik-App** | Stundenaggregate und Wochen-/Monatsansicht (§5). **Danach hast du eine brauchbare Uhr ohne jede Companion-Arbeit (Zwischenziel).** | Zwischenziel erreicht |
| **5** | **Sync: BLE-FS + Linux-Tool** | Option (b) (§7): Linux-Tool holt `/h/*.7l`, Parser, CSV/SQLite. Das Linux-Tool kann bereits für Schritt 2–4 als Lesehilfe entstehen. Vorher Sicherheitsfrage F5 klären. | Tool holt Daten verlässlich |
| **6** | **Workout-App** | FSM + Screens (§4); HF dünn, Display darf ausgehen (S.3 #4); Distanz/Pace als Schrittschätzung gekennzeichnet. | Workout über echte Läufe |
| **7** | **Smart-Wake-Wecker** | **Erst entscheiden, nachdem du echte eigene Schlafdaten gesehen hast.** Überzeugt die Phasenerkennung nach **vier Wochen** nicht, wird er **nicht** gebaut. Vorher **Basis neu prüfen** (Multi-Alarm auf `main`, Alarm-Infrastruktur wiederverwenden). | Entscheidung bei dir |
| **8** | **Atemübung** | Klein, jederzeit einschiebbar (§6). | – |
| **9** | **Phase B, HF-Fusion** | Zuletzt, und erst nach PPGv2 (§C). Brustgurt erst dann anschaffen. | – |

**Parallel, ohne Build:** Die BLE-Kalibrierläufe (`tools/fork/motion_capture.py`, `doc/fork/CALIBRATION.md`) laufen **schon jetzt** und sind vom Build-Blocker entkoppelt; sie liefern die Daten für den Offline-Vergleich der Schätzverfahren.

Nicht in dieser Liste, weil beendet bzw. entfallen: Fork-Stub (Registrierung wird in Schritt 2 mitgenommen), Gadgetbridge-Sync (d) (erst nach Lesen des Codeberg-Stands und Schritt 5; Option (a) entfällt).

---

## 12. Testplan

### 12.1 In der Cloud (selbst verifizierbar)

| Was | Wie | Stand |
|---|---|---|
| Firmware-Build (Flash/RAM-Zahlen, DFU) | `cmake --build … pinetime-mcuboot-app` | **blockiert** bis Freigabe der beiden Domains (siehe `SETUP.md`) |
| Reine Logik (Record-Format, CRC, Parser, Klassifikator, Qualitätsmaß, Ring-Entscheidungen, Aggregation) | Host-Unit-Tests unter `tests/fork/`, framework-frei, mit Host-`g++`; Eingabe = **synthetische und aufgezeichnete** Beschleunigungsfolgen | machbar |
| Kadenz-Schätzer, Gehen-Schwelle | Offline auf den BLE-Kalibrierläufen (`CALIBRATION.md`, 10-Hz-Punktabtastung) und später den 100-Hz-FIFO-Aufnahmen; Host-Tests mit denselben Dateien | **Läufe liegen noch nicht vor** (Skript fertig, an Hardware ungetestet) |
| LVGL-Screens, Zustandsautomat | InfiniSim headless + `tools/fork/sim-screenshot.sh` (in dieser Session **verifiziert**: Watchface, App-Launcher) | machbar |
| LittleFS-Verhalten (Segment-Rotation, volle Platte, Abbruch mitten im Schreiben) | `littlefs-do` + Host-Treiber mit simuliertem Stromausfall (Abbruch an beliebiger Erase/Prog-Operation) | machbar |
| Phase B Offline | öffentliche Datensätze (Domain-Freigabe nötig) | später |

### 12.2 Lokal im Simulator (du)

Interaktives Wischen, Gefühl der Screens, Texte/Layout, Menüwege. InfiniSim-Tasten: `s` (Schritte), `h` (HF), `m`/`M` (Motor 100/255 ms), `v`/`c` (Akku/Laden). **Grenze:** Sim nutzt eigene `HeartRateController`-/`HeartRateTask`-Stand-ins und hat keinen echten Sensor; Sleep-/Workout-Logik wird deshalb über Host-Tests geprüft, der Sim zeigt nur die UI.

### 12.3 Nur auf echter Hardware

BMA-/HRS3300-Verhalten, Akku, SPI-Flash im Dauerbetrieb, BLE/GB-Sync, Vibration, Boot-/Validate-Ablauf.

**Sicher mit nur OTA + Validate-Rollback:**

1. §11 Schritt 0 bringt zuerst den **unveränderten 1.16.1-Build** auf die Uhr; dort kann das Rollback **einmal gezielt** ausprobiert werden (Validate absichtlich nicht tippen).
2. Jedes OTA-Image bekommt **keine** neuen Boot-Pfade: Fork-Code initialisiert sich erst **nach** `FirmwareValidator::IsValidated()` und frühestens 60 s nach Boot (R1); bis zum Validate-Bildschirm läuft nur Upstream.
3. **Safe-Mode:** ein in `.noinit` gehaltener Reboot-Zähler (Fork-eigener Abschnitt, nicht der Upstream-`NoInit`-Block) deaktiviert alle Fork-Subsysteme nach ≥ 3 Resets in < 5 min – ein latenter Crash nach dem Validate rollt der Bootloader **nicht** zurück.
4. Nach Validate: erst ein bis zwei Tage Normalbetrieb **ohne** Sessions; Sessions erst danach.
5. **Immer** einen letzten bekannten guten DFU-Stand (offizielles 1.16.1) auf dem Handy behalten.

### 12.4 Schlaf-Tracking und Smart-Wake validieren – ohne Referenzgerät

* **Tagebuch:** Zubettgehzeit, geschätzte Einschlafzeit, Nacht-Aufwachen, Aufstehzeit, subjektive Erholung (1–5). Gegen Einschlaf-/Aufwachzeit und Anzahl Wachphasen aus dem Log prüfen. Erwartung: Dauer auf ±15–30 min, Wachphasen > 5 min meist erkannt, Kurzwachen nicht.
* **Marker-Taste:** beim nächtlichen Aufwachen kurz drücken → `MARK`-Record; liefert „Wach"-Wahrheit für die Wachphasen-Erkennung.
* **Tages-Negativkontrolle:** ruhiges Sitzen/Lesen/Fernsehen im Tageslog darf nicht als Schlaf erscheinen – misst die Falsch-Positiv-Rate (wichtigste Fehlerart bei Handgelenk-Aktigraphie).
* **Konsistenz:** Wiederholung derselben Nacht-Rahmenbedingungen, Streuung der Schlafzeit.
* **Smart-Wake A/B:** pro Nacht zufällig „fester Wecker" vs. „Smart-Wake", 3–4 Wochen, subjektive Wachheit (1–5) um den Weckzeitpunkt notieren, Auswertung als Rangtest. Erwartung: kleine/keine Wirkung – das Ergebnis darf „nichts" sein.
* Aufzeichnen der **Epochendaten** reicht, um Klassifikator-Schwellen später neu zu bewerten (alle Parameter sind Konstanten, kein Formatbezug).

---

## 13. Risiken (insb. Boot-Fail und Datenverlust auf einer sealed Uhr)

| # | Risiko | Wirkung | Gegenmaßnahme |
|---|---|---|---|
| R1 | Absturz/Hang in Fork-Init **vor** dem Validate-Bildschirm | Boot-Fail → MCUBoot rollt zurück (sicher, aber Frust) | Fork-Init nach Validierung + 60 s; im Zweifel Safe-Mode-Schalter |
| R2 | Latenter Crash-Loop **nach** Validate (z. B. um 3 Uhr bei Session) | **kein** Rollback, kein SWD → Uhr evtl. nur noch kurz per BLE erreichbar | Reboot-Zähler in `.noinit` → Safe-Mode (Fork aus); Watchdog bleibt (7 s); letzter guter DFU-Stand bereit; ggf. kurzes Zeitfenster nach Boot zum Flashen **[?] ob Gadgetbridge im Crash-Loop noch verbinden kann** |
| R3 | Heap-Erschöpfung (FreeRTOS-Heap = Rest-RAM, unbekannte Baseline) | `malloc`-Fehler, Reset | RAM-Gate (§8), statische Puffer, keine Allokation im Hot Path |
| R4 | Flash voll (Linker-ASSERT) | Build bricht ab (gut, kein Brick); Image-Slot wird nicht überschritten | Abbruchkriterium §8 |
| R5 | LittleFS-Mount-Fehler → `FS::Init()` **formatiert neu** | **alle** Daten **und Ressourcen** (Fonts/Bilder, UI zeigt Fehler) weg; Ressourcen per Gadgetbridge neu ladbar | Mehr Schreibzugriffe erhöhen die Exposition; bei Stromausfall ist LittleFS resistent; Sync-Disziplin; Hinweis-Doku zum Resource-Reload |
| R6 | Parallele FS-Zugriffe aus mehreren Tasks (keine Mutex) | Korruption | Fork schreibt nur aus `SystemTask`; Apps lesen nur abgeschlossene Segmente; Mutex für Fork-Code erwägbar **[?] Upstream-Gleichzeitigkeit ungeprüft** |
| R7 | SPI-/Flash-Schlaf nicht korrekt geklammert | FS-Operation auf schlafendem Flash (Müll/Hänger) | Wake-Klammer immer mit `spiNorFlash`-ID-Check (`Wakeup()` prüft ID), Fehlerpfad bricht ab statt zu schreiben |
| R8 | Zeit ungültig nach Akku leer | falsche Zeitstempel | `clock_invalid`-Flag + TIMESYNC (§1.3) |
| R9 | Akku-Überraschung (HF-Intervall, Display-Policy) | Laufzeit sinkt | A/B-Messung, Voreinstellungen konservativ |
| R10 | Ältestes-löschen ohne Sync | Datenverlust nach 130–255 Tagen | DROP-Record + Warnung > 30 Tage ohne Sync |
| R11 | BLE-FS dauerhaft aktiv (Option b/d) | Lese-/Lösch-Zugriff für Geräte in Reichweite **[? Encrypt-Pflicht ungeprüft]** | Nur bei Bedarf aktivieren (`EnabledTillReboot`), oder – falls Issue #749 sich löst – ein eigener Service mit verschlüsselten Characteristics |
| R12 | Upstream-Rebase bricht Berührungspunkte | Wartung | Liste in §10 + Check-Skript |
| R13 | Bootloader | – | nie berührt; kein Image enthält Bootloader-Bereiche (Tool prüft `APP_OFFSET`) |
| R15 | FIFO-Konfiguration am laufenden Sensor (§1.8) | Fehlkonfiguration/Überlauf stört Sensor- oder I2C-Betrieb (geteilter Bus mit Touch/HRS3300) | nur nach Validate + Verzögerung, Schalter im Safe-Mode aus, ODR bleibt 100 Hz, Überlauf wird als Lücke markiert, erst im Debug-Build messen |
| R14 | Falsche HF-/Schlaf-Aussage wird geglaubt | irreführende Gesundheitsinterpretation | Qualitätsflag erzwungen, Kategorien statt klinischer Begriffe, Hinweis in UI/Doku; Projekt-Vision: nicht medizinisch |

---

## C. Phase B – accel-fusionierte HF (Skizze, nicht implementiert)

**Ziel:** Cadence-Locking vermeiden. **Nur publizierte, akademische Verfahren**; mehrere kommerzielle Verfahren sind patentiert. **Entschieden (S.3 #5): keine Patentprüfung** – ich implementiere **nicht** nach Patentansprüchen, sondern nur nach den Veröffentlichungen. Ich bin nicht rechtsberatend. **Zeitpunkt:** zuletzt (§11 Schritt 9), erst nach PPGv2.

Kandidaten (aus Fachliteratur, nach Ressourcenklasse):

1. **Adaptive Rauschunterdrückung** (NLMS/RLS) mit Beschleunigung als Referenz auf das PPG-Signal, danach das bestehende Spektralpeak-Verfahren. Klassisches, textbuchartiges Signalverfahren; billig (≈ 32 Taps × 3 Achsen).
2. **Spektralmaskierung (Richtung festgelegt, Runde 3):** Die Trittfrequenz wird aus dem **Beschleunigungssignal** geschätzt (§1.8); diese Frequenz **samt Harmonischen und Subharmonischen** wird aus den HF-Kandidaten des **PPG-Spektrums ausgeschlossen** – nicht umgekehrt. Ältere Formulierung weiter unten: Peaks im PPG-Spektrum, die mit Peaks im Beschleunigungsspektrum (und Harmonischen/Subharmonischen) zusammenfallen, abwerten; **Kontinuitäts-Tracking** der HF (Begrenzung der Änderungsrate, Kalman-ähnlich).
3. **TROIKA/JOSS-Familie** (Zhang et al. 2015, IEEE-TBME; offener IEEE-Signal-Processing-Cup-Datensatz): aufwändiger (Spektral-Subtraktion mit Sparse-Recovery); in dieser Ressourcenklasse nur in stark vereinfachter Form, daher **zuerst 1+2**.

**Ressourcen, ehrlich gegen die 64 KiB:**

| Puffer | Größe |
|---|---|
| PPG-Fenster 128 Samples × 4 B (Float) | 512 B |
| Accel 3 × 128 × int16 (Ring) – **derselbe Ring wie der Kadenz-Schätzer (§1.8)** | 768 B |
| FFT-Arbeitspuffer (Re+Im, 128 Punkte) | 1 024 B |
| Spektren 2 × 64 Bin × 4 B | 512 B |
| NLMS-Gewichte 3 × 32 × 4 B | 384 B |
| Tracker-Zustand/Kandidatenliste | ~300 B |
| **Summe** | **≈ 3,5 KB** |

Zum Vergleich: der bestehende `Ppg`-Block (64-Punkt) belegt ≈ 0,85 KB; Phase B ist ≈ +2,7 KB netto bei Ersatz, ≈ +3,5 KB bei Parallelbetrieb = **≈ 5,5 % von 64 KiB**, **statisch und einmalig angelegt, kein `malloc` im Hot Path**. CPU: eine 128-Punkt-Float-FFT auf dem Cortex-M4F ist im niedrigen Millisekundenbereich [A] und läuft höchstens alle 0,5 s – vergleichbar der heutigen 64-Punkt-FFT.

**Harte Grenzen, die kein DSP-Trick löst:**

* 10-Hz-Abtastung: Nyquist 5 Hz. HF bis 230 bpm = 3,8 Hz; zweite Harmonische von Schritt-Frequenzen (z. B. 3 Hz × 2 = 6 Hz) **faltet zurück** in das HF-Band. Die Hardware-Filterung des HRS3300 (Integrationsfilter) ist hier unbekannt **[?]**. Das spricht dafür, Phase B auch mit **höherer PPG-Rate** (HRS3300 kann höher als 10 Hz abgefragt werden – Hardware-Test) zu denken.
* Zeitversatz: PPG liest `HeartRateTask`, Accel liest `SystemTask` – beide nominal 100 ms, aber ohne gemeinsamen Zeitstempel. Genügt bei 10 Hz grob; für Phase B besser FIFO-Zeitstempel (§2.3 Stufe 2).
* HRS3300 ist ein einfacher Sensor; auch perfekte Fusion macht Laufen bei hoher Armbewegung nicht verlässlich. Deshalb bleibt `hrq` im Format **dauerhaft** Pflicht, auch wenn Phase B läuft.

**Entwicklungsweg:** Erst Roh-Labor-Aufnahme (§1.7: ≈ 8,7 h Gesamtplatz) auf der echten Uhr (Gehen, Laufen, Ruhe) → Offline-Auswertung am PC. Cloud-seitig geht das ohne Uhr gegen öffentliche Datensätze (z. B. IEEE-SPC-2015, **Domain-Freigabe nötig**); Achtung: Datensätze haben ≥ 125 Hz und müssen auf 10 Hz heruntergerechnet werden. Referenz-Pulsmessung (Brustgurt): **keiner vorhanden**; Anschaffung erst, wenn Phase B konkret wird (S.3 #5).

---

## D1. Offene Fragen (nicht verifiziert, bestimmen den Plan teilweise)

* **F1** RAM-Baseline (`.data`/`.bss`/freier Heap) – erst nach eigenem Build (§11 Schritt 0).
* **F2** Eigene DFU-Datei – wartet auf die Freigabe von `developer.arm.com`, `nsscprodmedia.blob.core.windows.net` (von dir zugesagt, noch nicht wirksam). Offen bleibt, ob die Bosch-Dokumentation für A4 eine weitere Domain braucht (wird dann benannt).
* **F3** Format und GATT-/FS-Weg des Gadgetbridge-`infinisleep`-Forks und der aktuelle Codeberg-Stand **[U]** – Freigabe von `codeberg.org` zugesagt; **gelesen wird vor jeder weiteren Gadgetbridge-Aussage** (§11 Schritt 0).
* **F4** Gründe für Nicht-Merge der PRs #2174/#2304 und Inhalt des Upstream-Projekts „Health/Fitness data storage…" – durch die Vision-Lage (§U) für die Planung **erledigt/nachrangig**; GitHub-HTML/API bleibt gesperrt.
* **F5** Ob NimBLE bei BLE-FS Pairing/Verschlüsselung erzwingt (Sicherheitsrelevanz für Option b/d) – vor §11 Schritt 5 zu klären.
* **F6** Typischer HRS3300-Stromverbrauch, BMA421/425-Ströme, NOR-Zyklenzahl – Datenblätter nicht lesbar.
* **F7** FIFO auf deinem Sensor: nutzbar (API vorhanden **[V]**, ungenutzt), **Tiefe unbekannt [?]**; `INT1` (Pin 8) wird für das Zeitgeber-Lesen nicht gebraucht. Eintrag zur Messung in §1.8.
* **F8** Verhält sich die HRS3300-Eingangsfilterung bei 10-Hz-Abfrage? Aliasing oberhalb 5 Hz unklar.
* **F9** Minimal sinnvolles Hintergrund-HF-Intervall und Sinn des 30-s-Limits bei kürzeren Intervallen.
* **F10** Welcher Chip auf deiner Uhr (ST7789 vs. P3, Flash-Hersteller, BMA421 vs. BMA425) – per SystemInfo-App.
* **F11** (neu) Bedeutung und sinnvolle Werte der 25 `bma423_stepcounter_settings`-Parameter; Wirkung auf die XYZ-Rohdaten (A4).
* **F12** (geklärt, Runde 3) Issue #749 liegt in `InfiniTimeOrg/InfiniTime`; Inhalt aus deiner Wiedergabe **[M]** in §U/§7.0. **Offen:** Alter und letzter Stand, spätere Kommentare, Identität mit dem Projekt-Board-Eintrag, Maintainer-Haltung zu Historie mit Qualitätsangabe.
* **F13** (neu) Ob die Maintainer eine Schrittzähler-Korrektur als Upstream-Patch annehmen würden **[?]**.
* **F14** (neu) Studie „Open source step counter algorithm for wearable devices" (94 %): Parametrierung und Aufbau **[M]**, nicht gelesen.
* **F15** (neu) Kadenz-Schätzer: Genauigkeit bei 10 Hz ohne Anti-Alias-Filter, Autokorrelation vs. FFT, Verhalten ohne Armschwung – nur per gekennzeichneten Aufnahmen entscheidbar (§1.8).
* **F16** (neu) Bluetooth-Physical-Activity-Monitor-Service-Spec – nicht gelesen; ob Record-Felder/UUIDs sich anlehnen sollten.
* **F17** (neu) Tiefe des BMA-FIFO und Verhalten bei Überlauf; Filterwahl (CIC/FIR) und Ausgaberate 10 vs. 25 Hz (§1.8).

---

## D2. Entscheidungen

**Erledigt (Runde 2, Details in S.3):**

1. Domains: `developer.arm.com`, `nsscprodmedia.blob.core.windows.net`, `codeberg.org` – von dir freigegeben (noch nicht wirksam).
2. Sync: (b) BLE-FS + Linux-Tool zuerst, später (d); kein eigener GATT-Service, solange Issue #749 offen ist.
3. Basis: bei **1.16.1** bleiben; vor dem Smart-Wake-Alarm (§11 Schritt 7) neu prüfen.
4. Workout-HF: Display darf ausgehen, HF dünn; nach PPGv2 neu bewerten.
5. Phase B: keine Patentprüfung; nur publizierte akademische Verfahren; kein Brustgurt vor Bedarf.
6. Copyright-Name: Handle `7Severian` bleibt.
7. Upstream-Absicht (korrigiert in Runde 3): Upstream-Fähigkeit wird nur für den **Schrittzähler** und die **Schritt-/HF-Historie** (Schicht U, §1.9) mitgeplant; Schlaf und Workout sind Fork-intern; dafür gilt §U (Offenlegung, kleiner lesbarer Patch, Commit-/PR-Text von dir). **Keine Attribution-Zeilen** in Commits/PRs dieses Forks (S.2).
8. Lizenz/Header: neue Quelldateien `SPDX-License-Identifier: GPL-3.0-or-later`, Doku CC-BY-SA-4.0, Copyright `7Severian`.

**Noch offen (zu treffen, wenn der Punkt dran ist):**

* **Zwei-Schichten-Ablage (§1.9):** Schicht U (`/f`, `FITNESS`) getrennt von Schicht F (`/h`), mit der Kostenfolge ≈ +4,6 KB/Tag und doppeltem Block-Rewrite je Flush. Empfehlung: ja.
* **#749-Rückmeldung:** Du schreibst (nicht ich) einen Kommentar in #749, bevor Upstream-Scheiben entstehen? Ich liefere Fakten und Zahlen (§U).
* **FIFO-Labor-Mitschnitt in Schritt 1** (≤ 20 min, 100 Hz): ja/nein (§1.8).
* **Sync nach Schritt 5:** (e) #749-konformer Dienst oder (d) FS-Client im GB-Fork – nach Codeberg-Lektüre und #749-Rückmeldung.

* **Kadenz im Datenmodell (§1.8):** Weg B + Schnappschuss-Ring **bestätigt**. Noch zu bestätigen: Schnappschuss-Rate (≤ 1 / 10 min, ≤ 24/Tag) und Ringgröße (256 KiB). Kalibrierläufe: bestätigt, Skript und Laufliste liegen vor.
* **Schrittzähler-Zielwerte** (A4: ≤ ±5 % Gehen, ≈ 0 bei Negativkontrollen) und das Testprotokoll – Abnahme in Schritt 1.
* **Behandlung von Rückfall-Optionen** (A4 Punkt 4), falls Parametrierung nicht reicht.
* **Smart-Wake: Bau oder nicht** nach vier Wochen eigener Schlafdaten (Schritt 7).
* **Sicherheitsabwägung BLE-FS dauerhaft aktiv** (F5, R11) vor Schritt 5.
