# C02 – Lizenzprüfung für den OrcaSlicer-Connector

Lizenzentscheidung für [Issue #2](https://github.com/speedy764/3DPPM-OrcaConnector/issues/2).

## Freigabe und Geltungsbereich

Der Auftraggeber hat AGPL-3.0-or-later ausdrücklich für das Connector-Repository und das OrcaSlicer-Plugin freigegeben. Der Lizenztext steht in [LICENSE](../LICENSE). Die [README](../README.md#lizenz) nennt ausdrücklich Version 3 oder eine spätere Version. Vor der Umstellung enthielt das Repository eine Apache-2.0-Lizenz. Die Freigabe betrifft das Connector-Projekt. Das separate 3DPPM-Repository hat seine eigene Lizenzierung.

## Geprüfte Fakten

- Der geprüfte OrcaSlicer-Zielstand 2.5.5 verwendet die GNU AGPL Version 3.
- Die OrcaSlicer-Plugin-Bridge registriert Capabilities im Host. Die Pages-Capability kommuniziert über Host-Bindings wie `on_message` und `post_message`. Die Preset-Funktionen werden ebenfalls über `orca`-Bindings bereitgestellt.
- Die Testinstallation nutzt eingebettetes CPython 3.12.13 x64. Der vorgesehene Connector läuft als Plugin innerhalb dieses Hosts und verwendet dessen API.
- Für den aktuellen Prototypstand sind keine kopierten OrcaSlicer-Quelltexte, übernommenen Plugin-Beispiele oder Python-Laufzeitpakete als Projektabhängigkeiten festgestellt. Die Host-API wird aufgerufen, ihr Quellcode wird nicht übernommen.
- Im geprüften Quellcode und in den herangezogenen Plugin-Unterlagen wurde keine allgemeine Drittanbieter-Plugin-Ausnahme dokumentiert. Das ist eine begrenzte Bestandsaufnahme und keine Aussage über etwaige individuelle Vereinbarungen.

## Kompatibilitätsbewertung

Die Apache Software Foundation beschreibt die Kompatibilität in einer Richtung. Apache-2.0-Code kann in ein GPLv3-Werk aufgenommen werden, während GPLv3-Code nicht in ein Apache-2.0-Werk aufgenommen werden kann. OrcaSlicer verwendet AGPL-3.0, deren Verteilungsanforderungen auf GPLv3 aufbauen und zusätzliche Regeln für Netzwerkinteraktion enthalten.

Ob ein bestimmtes Plugin rechtlich ein abgeleitetes oder kombiniertes Werk des Hosts ist, hängt von den konkreten technischen und rechtlichen Umständen ab. Hier sind die In-Process-Ausführung, die Host-registrierten Python-Bindings und die direkte Einbindung in OrcaSlicers Plugin-Lebenszyklus relevante Faktoren. Die getrennte HTTP-Kommunikation des Connectors mit der 3DPPM-API beantwortet diese Host-Frage nicht.

Die Projektentscheidung für AGPL-3.0-or-later berücksichtigt diese enge Einbindung und orientiert sich an der Lizenz des Hosts.

## Lizenz- und Abhängigkeitsinventar

| Bestandteil | Stand | Lizenz-/Herkunftsbehandlung |
| --- | --- | --- |
| Projektdateien | README und Planungsdokumente, noch kein ausführbarer Connector-Code | AGPL-3.0-or-later gemäß Freigabe. |
| OrcaSlicer-Host | OrcaSlicer 2.5.5, AGPL-3.0 | Laufzeit und API-Nutzung. Keine Host-Quelldateien in das Projekt kopiert. |
| Plugin-Beispiele | Keine übernommenen Beispiele festgestellt | Bei späterer Übernahme Herkunft, konkrete Datei und Lizenz in diesem Inventar ergänzen und vor Verwendung prüfen. |
| Python-Abhängigkeiten | Noch keine deklariert | Prototyp soll zunächst nur Standardbibliothek und bereitgestellte Host-Bindings verwenden. Spätere Pakete benötigen Lizenzinventar und Notice-Prüfung. |
| 3DPPM-API | Separater HTTP-Vertrag und Backend | Die API-Integration begründet für sich keine Übernahme von Backend-Code in das Plugin. Host-/Plugin-Kompatibilität bleibt separat zu bewerten. |

## Hinweise für spätere Plugin-Pakete

- Plugin-Quellcode mit dem SPDX-Kennzeichen `AGPL-3.0-or-later` versehen und den vollständigen Lizenztext mitliefern.
- Lizenz- und Urheberrechtshinweise für übernommene Bestandteile beibehalten und das Inventar ergänzen.
- Bei Verteilung in Nicht-Quellform den zum Paket gehörenden vollständigen Quellcode gemäß Abschnitt 6 der AGPL bereitstellen.

## Quellen

- [OrcaSlicer-Projekt und Lizenzangabe](https://github.com/OrcaSlicer/OrcaSlicer)
- [OrcaSlicer v2.5.5 Lizenzdatei](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/LICENSE.txt)
- [OrcaSlicer v2.5.5 Plugin-Bridge](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/PythonPluginBridge.cpp)
- [OrcaSlicer v2.5.5 Pages-Bindings](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/pluginTypes/pages/PagesPluginCapability.cpp)
- [OrcaSlicer v2.5.5 Preset-Bindings](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginHostPresets.cpp)
- [OrcaSlicer Plugin-System-Dokumentation](https://github.com/OrcaSlicer/OrcaSlicer/wiki/plugin_system)
- [Apache Software Foundation zur GPL-Kompatibilität](https://www.apache.org/licenses/GPL-compatibility.html)
- [GNU GPL FAQ zu Plugins](https://www.gnu.org/licenses/gpl-faq.html#GPLPlugins) als allgemeine, nicht fallspezifische Hintergrundinformation
- [GNU AGPLv3 Lizenztext](https://www.gnu.org/licenses/agpl-3.0.html)
- [Orca Cloud Plugin-Hub-Bedingungen](https://cloud.orcaslicer.com/plugin-hub-user-terms)

## Abnahmestatus

- Technische Bestandsaufnahme und Inventar dokumentiert.
- Freigabe für AGPL-3.0-or-later dokumentiert und im Repository umgesetzt.
- Hinweise für spätere Plugin-Pakete festgehalten.
