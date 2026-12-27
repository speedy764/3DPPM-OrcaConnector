# C01 – Repository und OrcaSlicer-Zielplattform

Bestandsaufnahme für [Issue #1](https://github.com/speedy764/3DPPM-OrcaConnector/issues/1).

## Repository

- Öffentliches GitHub-Repository `speedy764/3DPPM-OrcaConnector`, Standardbranch `main`. Der geprüfte lokale Checkout und `origin/main` standen auf [`c8b35cf`](https://github.com/speedy764/3DPPM-OrcaConnector/commit/c8b35cff17fb993f7041bddfb0fc253024b4256a). Der Checkout war sauber und die vier Planungsdokumente stimmten mit den Kopien im Workspace überein. Die Bestandsaufnahme wurde anschließend lokal ergänzt und wartet auf Aufnahme in einen Connector-Commit.
- Der geprüfte Stand enthält README, drei Planungsdokumente, Python-`.gitignore` und Apache-2.0-Lizenz. Plugin-Code, Paketkonfiguration, Tests, Workflows und zusätzliche versionierte Entwicklungsregeln sind noch nicht vorhanden.
- Der [Implementierungsplan](implementation-plan.md) und die [technischen Grundlagen](technical-foundation.md) beschreiben die Projektregeln. Der Connector verwendet die gemeinsame 3DPPM-API. Geschäftslogik und Datenzugriff bleiben in 3DPPM. Die Lizenzprüfung für die Plugin-Verteilung ist dokumentiert in [Issue #2](https://github.com/speedy764/3DPPM-OrcaConnector/issues/2).

## Erste lokale Testkonfiguration

| Merkmal | Befund | Nachweis |
| --- | --- | --- |
| Betriebssystem | Windows 11 x64, Build 26300.10253 | Windows-Versionsabfrage und Build-/Architekturwerte |
| OrcaSlicer | 2.5.5 x64, Build `3c88cf76` | Installationsregistrierung und vorhandenes Startprotokoll |
| Upstream | Tag `v2.5.5`, Commit `3c88cf761ea11187b6b7fb48b2e0dd85ddf8a49a` | [Release](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.5.5) und [Git-Referenz](https://api.github.com/repos/OrcaSlicer/OrcaSlicer/git/ref/tags/v2.5.5) |
| Eingebettetes Python | CPython 3.12.13, AMD64, 64 Bit | Startprotokoll meldet erfolgreiche Initialisierung. Mitgeliefertes `python.exe` bestätigt Version und Architektur. |
| Plugin-Pfad | `%APPDATA%/OrcaSlicer/orca_plugins/` ist vorhanden | Lokale Verzeichnisprüfung und [Plugin-System](https://github.com/OrcaSlicer/OrcaSlicer/wiki/plugin_system) |

Damit steht Windows x64 mit OrcaSlicer 2.5.5 und Python 3.12.13 als erste Testkonfiguration fest. Die Kompatibilität des Connectors auf dieser Konfiguration wird in C03 geprüft. Windows ARM64, Linux, macOS und weitere OrcaSlicer-Versionen sind ungeprüft.

## Plugin-Schnittstellen im getesteten Zielstand

| Bereich | Befund im Quellcode von v2.5.5 | Nachweis in C03 |
| --- | --- | --- |
| Registrierung | Der eingebettete Bridge-Code registriert Plugin-Capabilities und verarbeitet Berechtigungsdeklarationen. [Bridge](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/PythonPluginBridge.cpp) | Eigenständige lokale Python-Datei laden und Capability sichtbar machen. |
| Registerkarte | Die Pages-Capability stellt HTML und den Nachrichtenweg über `on_message` und `post_message` bereit. [Pages-Bindung](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/pluginTypes/pages/PagesPluginCapability.cpp) | Registerkarte öffnen, Nachrichten in beide Richtungen prüfen und Plugin neu laden. |
| Preset-Snapshot | Die Bindungen bieten ausgewählte und bearbeitete Presets, `config_value` und `full_config_value`. [Preset-Bindungen](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginHostPresets.cpp#L819) | Ungespeicherte Prozessänderungen, mehrere Filamente und Grenzen bei Platten-/Objekt-Overrides prüfen. |
| Preset-Änderungen | Der Zielstand bindet zusätzlich `orca.host.preset` mit Editoren für Prozess, Drucker und Filament. Die dokumentierte Aufrufumgebung für `begin_update` ist der Hintergrundworker eines Script-Plugins. [Editor-Bindungen](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginHostPresets.cpp#L724) | Der Prototyp liest ausschließlich. Änderungen aktiver Presets bleiben ein eigener Folgeversuch. |

Das Startprotokoll belegt die Initialisierung des eingebetteten Interpreters. Das Laden des Connector-Plugins, der Zugriff auf Live-Presets und die Thread- und Lebenszyklusregeln der Registerkarte werden in [Issue #3](https://github.com/speedy764/3DPPM-OrcaConnector/issues/3) praktisch geprüft. Dafür genügt zunächst ein lokales Plugin ohne externe Python-Abhängigkeiten, Backend oder Orca-Cloud-Konto und ein separates Testprojekt mit synthetischen Daten.
