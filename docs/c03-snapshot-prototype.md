# Lokaler Snapshot-Prototyp für OrcaSlicer 2.5.5

Der Prototyp zu [Issue #3](https://github.com/speedy764/3DPPM-OrcaConnector/issues/3) zeigt eine lokale Momentaufnahme im Tab **3DPPM Snapshot**. Er benötigt weder das 3DPPM-Backend noch zusätzliche Python-Pakete.

## Installation

1. OrcaSlicer über `orca-slicer.exe --datadir "C:\Pfad\zum\Testprofil"` mit einem separaten Datenverzeichnis starten. Bei Bedarf dort einen Testdrucker und ein Filament einrichten.
2. [3dppm_snapshot.py](../plugin/3dppm_snapshot.py) in den Ordner `orca_plugins/3dppm_snapshot/` unterhalb dieses Datenverzeichnisses kopieren. Der Ordner enthält nur diese Python-Einstiegsdatei.
3. OrcaSlicer neu starten und im Menü **Plugins** den lokalen Eintrag **3DPPM Snapshot** aktivieren. Wenn der Tab bei schmalem Fenster fehlt, das Fenster maximieren.
4. Den Tab öffnen. Die erste Momentaufnahme wird beim Öffnen abgerufen. **Snapshot lesen** ruft die aktuellen Werte erneut ab.

## Manuelles Testprotokoll

Windows x64, OrcaSlicer 2.5.5, eingebettetes CPython 3.12.13. Ausgeführt mit isoliertem Profil und synthetischem Projekt.

| Test | Beobachtung |
| --- | --- |
| Lokales Laden und Nachrichtenaustausch | Im Log steht `[plugin_loader::load] SUCCESS plugin=3dppm_snapshot`. Der Tab zeigte beim ersten Öffnen und bei manueller Aktualisierung „Snapshot empfangen.“ |
| Ungespeichertes Prozesspreset | Schichthöhe von 0,20 auf 0,24 mm geändert, ohne das Preset zu speichern. Der Snapshot zeigte `process.dirty: true`, `edited.layer_height: "0.24"` und `selected.layer_height: "0.2"`. |
| Mehrere Filamentplätze | Einen zweiten Platz hinzugefügt. Beide Plätze mit demselben Generic-PLA-Silk-Preset erschienen getrennt als Slot 1 und 2 mit Typ, Düsentemperatur und Flussverhältnis. |
| Objekt-Override | Für einen Testwürfel Stützen aktiviert. Die Aktualisierung zeigte `objects[0].overrides.enable_support: "1"`. Die Volumen-Konfiguration des Würfels war leer. |
| Platten-Override | Die Druckreihenfolge der Platte auf „Nach Objekt“ geändert. Der Snapshot zeigte weiterhin den aktiven Plattenindex und meldete `plateOverrides.available: false`. Die geprüften Bindungen bieten dafür keinen direkten Konfigurationszugriff. |
| Entladen und Neuladen im laufenden Prozess | Bestanden. Bei der manuellen Sichtprüfung verschwand der Tab beim Deaktivieren. Nach dem Aktivieren erschien er genau einmal, und **Snapshot lesen** lieferte wieder eine Antwort. Das OrcaSlicer-Log bestätigt zwei Entlade- und Ladezyklen im selben Prozess. Pro Neuladen wurde genau eine Capability-Instanz erstellt. |

## Abdeckung und Threadregeln

- Der Snapshot hält ausgewählte Schlüssel für Prozess und Filament fest. Er übernimmt die serialisierten Werte von OrcaSlicer als Strings. Ein nicht verfügbarer Wert wird als JSON-`null` ausgegeben.
- Die Filamentliste liest die zugewiesenen Presets der Slots. Das ist keine Garantie für ungespeicherte Filamentänderungen oder die Auflösung von Mischfilamenten. `bundleConfig` zeigt ausgewählte Werte aus dem Preset-Bundle. Objekt- und Volumeneinstellungen werden getrennt ausgegeben und sind kein fertig aufgelöster Parametersatz für den Slicing-Lauf.
- `on_message` verarbeitet UI-Nachrichten synchron im Seiten-Callback. Das Plugin liest Host-Objekte nur innerhalb dieses Aufrufs und gibt JSON-Daten zurück. Es speichert keine Host-Referenzen und startet keine Threads. OrcaSlicer stellt die Antwort mit `CallAfter` in die GUI-Warteschlange und prüft beim Zustellen die Lebensdauer der Seite.
- Die Registerkarte registriert pro Seiteninstanz einen Listener. Beim Entladen gehören Fenster und Nachrichtenkanal dem Host. Der Prototyp registriert keine globalen Callbacks.

[Pages-API](https://github.com/OrcaSlicer/OrcaSlicer/wiki/pages) · [Preset-Bindungen v2.5.5](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginHostPresets.cpp) · [Model-Bindungen v2.5.5](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginHostModel.cpp) · [Pages-Lebenszyklus v2.5.5](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginPages.cpp)
