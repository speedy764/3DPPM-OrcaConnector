# C02 – Lizenzprüfung für den OrcaSlicer-Connector

Bestandsaufnahme für [Issue #2](https://github.com/speedy764/3DPPM-OrcaConnector/issues/2). Diese technische Prüfung ist keine Rechtsberatung und ersetzt keine Freigabe durch die Rechteinhaber.

## Ergebnis in Kürze

Der Connector-Checkout enthält derzeit eine Apache-2.0-Lizenz. OrcaSlicer 2.5.5 ist unter GNU AGPL-3.0 lizenziert. Im geprüften Plugin-System und den verlinkten Entwicklungsunterlagen wurde keine allgemeine Ausnahme gefunden, die Drittanbieter-Plugins ausdrücklich von den Bedingungen der Host-Lizenz freistellt. Das Plugin wird im Prozess des Hosts in eingebettetem Python geladen und nutzt dessen registrierte `orca`-Bindings. Dadurch besteht ein relevanter Lizenz-Kompatibilitäts- und Verteilungsprüfbedarf.

Für die Plugin-Verteilung ist Apache-2.0 derzeit nicht als freigegebene Entscheidung bestätigt. Die risikoärmere Projektoption wäre, den eigenständigen Plugin-Code unter AGPL-3.0-or-later anzubieten, vorbehaltlich der Prüfung durch die Rechteinhaber und einer vollständigen Lizenzprüfung aller Beiträge und Abhängigkeiten. Die bestehende Apache-2.0-Datei wird durch diese Empfehlung nicht geändert. Eine Änderung oder zusätzliche Lizenzfreigabe erfordert eine ausdrückliche Rechteinhaberentscheidung.

Bis diese Entscheidung vorliegt, bleiben öffentliche Plugin-Pakete und Veröffentlichungen ausgesetzt. Interne Entwicklung und lokale Tests können fortgesetzt werden.

## Geprüfte Fakten

- Das Repository führt derzeit eine Apache-2.0-Lizenzdatei im Projektstamm.
- OrcaSlicer weist sein Projekt als AGPL-3.0-lizenziert aus. Für den geprüften Zielstand ist die Lizenzdatei des Releases 2.5.5 maßgeblich zu prüfen.
- Die OrcaSlicer-Plugin-Bridge registriert Capabilities im Host. Die Pages-Capability kommuniziert über Host-Bindings wie `on_message` und `post_message`. Die Preset-Funktionen werden ebenfalls über `orca`-Bindings bereitgestellt.
- Die Testinstallation nutzt eingebettetes CPython 3.12.13 x64. Der vorgesehene Connector läuft als Plugin innerhalb dieses Hosts und verwendet dessen API.
- Für den aktuellen Prototypstand sind keine kopierten OrcaSlicer-Quelltexte, übernommenen Plugin-Beispiele oder Python-Laufzeitpakete als Projektabhängigkeiten festgestellt. Die Host-API wird aufgerufen, ihr Quellcode wird nicht übernommen.
- Im geprüften Quellcode und in den herangezogenen Plugin-Unterlagen wurde keine allgemeine Drittanbieter-Plugin-Ausnahme dokumentiert. Das ist eine begrenzte Bestandsaufnahme und keine Aussage über etwaige individuelle Vereinbarungen.

## Kompatibilitätsbewertung

Die Apache Software Foundation beschreibt die Kompatibilität in einer Richtung. Apache-2.0-Code kann in ein GPLv3-Werk aufgenommen werden, während GPLv3-Code nicht in ein Apache-2.0-Werk aufgenommen werden kann. OrcaSlicer verwendet AGPL-3.0, deren Verteilungsanforderungen auf GPLv3 aufbauen und zusätzliche Regeln für Netzwerkinteraktion enthalten.

Ob ein bestimmtes Plugin rechtlich ein abgeleitetes oder kombiniertes Werk des Hosts ist, hängt von den konkreten technischen und rechtlichen Umständen ab. Hier sind die In-Process-Ausführung, die Host-registrierten Python-Bindings und die direkte Einbindung in OrcaSlicers Plugin-Lebenszyklus relevante Faktoren. Die getrennte HTTP-Kommunikation des Connectors mit der 3DPPM-API beantwortet diese Host-Frage nicht.

Damit ist der aktuelle Apache-2.0-Status für eine öffentliche Verteilung des integrierten Plugins ungeklärt. Eine Lizenzkompatibilität darf nicht allein aus der Plugin-Bezeichnung oder aus der separaten Backend-API abgeleitet werden.

## Lizenz- und Abhängigkeitsinventar

| Bestandteil | Stand | Lizenz-/Herkunftsbehandlung |
| --- | --- | --- |
| Projektdateien | README und Planungsdokumente, noch kein ausführbarer Connector-Code | Root-Lizenzdatei Apache-2.0. Rechteinhaberentscheidung für eine etwaige Neulizenzierung ausstehend. |
| OrcaSlicer-Host | OrcaSlicer 2.5.5, AGPL-3.0 | Laufzeit und API-Nutzung. Keine Host-Quelldateien in das Projekt kopiert. |
| Plugin-Beispiele | Keine übernommenen Beispiele festgestellt | Bei späterer Übernahme Herkunft, konkrete Datei und Lizenz in diesem Inventar ergänzen und vor Verwendung prüfen. |
| Python-Abhängigkeiten | Noch keine deklariert | Prototyp soll zunächst nur Standardbibliothek und bereitgestellte Host-Bindings verwenden. Spätere Pakete benötigen Lizenzinventar und Notice-Prüfung. |
| 3DPPM-API | Separater HTTP-Vertrag und Backend | Die API-Integration begründet für sich keine Übernahme von Backend-Code in das Plugin. Host-/Plugin-Kompatibilität bleibt separat zu bewerten. |

## Erforderliche Rechteinhaberentscheidung

Vor einer öffentlichen Plugin-Veröffentlichung muss der zuständige Rechteinhaber schriftlich festlegen, ob

1. das Connector-Repository und Plugin unter AGPL-3.0-or-later neu lizenziert werden dürfen,
2. eine ausdrückliche Lizenz-/Plugin-Ausnahme von den relevanten OrcaSlicer-Rechteinhabern für Apache-2.0-Verteilung vorliegt, oder
3. vor einer Entscheidung eine spezialisierte Rechtsprüfung beauftragt wird.

Die Rechteinhaber müssen dabei auch bestätigen, dass alle bisherigen Beiträge unter die ausgewählte Lizenz gestellt werden dürfen. Eine bloße Änderung der LICENSE-Datei ersetzt diese Bestätigung nicht. Bis dahin bleibt die Apache-2.0-Datei unverändert und die öffentliche Verteilung blockiert.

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

- Technische Bestandsaufnahme und vorläufige Risikobewertung dokumentiert.
- Inventar für aktuell vorhandene Quellen und Abhängigkeiten dokumentiert.
- Root-Lizenz unverändert.
- Rechteinhaberentscheidung und endgültige Lizenzfreigabe offen.
- Öffentliche Verteilung bleibt bis zur Klärung ausgesetzt.
