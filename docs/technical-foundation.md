# Technische Grundlagen

Recherche: 25.12.2026. Dokumentationsprüfung, kein Laufzeittest. Wiki-Seiten können dem Stand einer installierten Version voraus sein.

## Befund

OrcaSlicer dokumentiert eingebettete Python-Plugins als einzelne `.py`-Dateien oder Wheels. Registrierung erfolgt über `@orca.plugin`, `orca.base` und Capability-Klassen. Für den Prototyp ist keine C++-Änderung vorgesehen. Dokumentationsbeispiele sind ausdrücklich keine verifizierten ausgelieferten Beispielplugins. [Plugin Development](https://github.com/OrcaSlicer/OrcaSlicer/wiki/plugin_development)

Die lokal installierte und protokollierte Zielversion ist OrcaSlicer 2.5.5, Build `3c88cf76`, mit eingebettetem CPython 3.12.13 x64. Der Quellstand entspricht Upstream-Tag `v2.5.5`. Der Build ist in C01 inventarisiert. Das Plugin-Laden und der Live-Preset-Zugriff werden in C03 praktisch geprüft. [C01-Zielplattform](c01-target-platform.md) · [Upstream-Release 2.5.5](https://github.com/OrcaSlicer/OrcaSlicer/releases/tag/v2.5.5)

| Funktion | Bewertung | Konsequenz |
| --- | --- | --- |
| Eigene Registerkarte | Dokumentiert | Pages-Capability im Spike prüfen |
| Profile und Versuche aus 3DPPM | Architektonisch möglich | API-Vertrag und Backend fehlen als Nachweis |
| Aktuelle Presets lesen | Dokumentiert | Snapshot statt langlebiger Host-Referenzen |
| Effektive Druckparameter vollständig erfassen | Offen | Objekt-/Platten-Overrides und mehrere Filamente prüfen |
| Aktives Preset direkt ändern | Preset-Editoren im Quellstand v2.5.5 vorhanden | Separater Folgeversuch nach dem lesenden PoC |
| Gespeicherte 3MF übertragen | Geplante Folgestufe | Dateiauswahl, Berechtigung und Serverimport nötig |
| Druckergebnis automatisch bewerten | Offen | Ereignis allein liefert kein Qualitätsurteil |

`orca.pages.PagesPluginCapabilityBase` bietet `get_name()`, `get_ui()`, `on_message(data)` und `post_message(data)`. Die Registerkarte enthält HTML; Nachrichten verbinden Oberfläche und Python-Adapter. [Pages API](https://github.com/OrcaSlicer/OrcaSlicer/wiki/pages)

`orca.host.preset_bundle()` liefert eine lesende Sicht auf geladene und bearbeitete Presets. Der Quellstand v2.5.5 bindet zusätzlich Preset-Editoren unter `orca.host.preset`. Deren Einsatz und Threadvorgaben sind gesondert zu prüfen. Für den lesenden Snapshot müssen Prozess, Drucker und alle verwendeten Filamente sowie Overrides unterschieden werden. Die Oberfläche weist aus, welche Ebenen der Snapshot erfasst. [Preset-Bindungen v2.5.5](https://github.com/OrcaSlicer/OrcaSlicer/blob/v2.5.5/src/slic3r/plugin/host/PluginHostPresets.cpp) · [C01-Zielplattform](c01-target-platform.md)

Netzwerk-, Datei- und Threadzugriffe können eine Benutzerfreigabe auslösen. Der Audit-Hook ist keine vollständige Sandbox. Freigabeverweigerung gehört zum normalen Fehlerpfad. [Plugin Audit Hook](https://github.com/OrcaSlicer/OrcaSlicer/wiki/plugin_audit_hook)

## Gemeinsame API-Architektur und erster PoC

Die versionierte 3DPPM-API ist die gemeinsame Grundlage für den Orca Connector, die Server-Variante und eine spätere Weboberfläche. Der Connector ist der erste Client; der lesende PoC liefert den ersten Teil des gemeinsamen Vertrags. Fachliche Ressourcen und Datenmodelle orientieren sich an 3DPPM. Orca-spezifische Herkunftsangaben werden ausdrücklich gekennzeichnet.

```mermaid
flowchart LR
  UI[Orca Registerkarte] --> Adapter[Orca Adapter]
  Adapter --> Client[3DPPM API Client]
  Client --> API[3DPPM REST API v1]
  Web[Weboberfläche] --> API
  Other[Weitere API Clients] --> API
  API --> Services[Gemeinsame Anwendungsservices]
  Desktop[Portable Desktop Anwendung] --> Services
  Services --> Core[Vorhandene Geschäftslogik und Datenzugriff]
  Adapter --> Snapshot[Lesender Parameter Snapshot]
```

FastAPI übernimmt HTTP, Validierung und die Anbindung an Anwendungsservices. Geschäftsregeln bleiben unabhängig von FastAPI und den Clients. Die Desktop-Anwendung bleibt ohne HTTP-Dienst nutzbar und verwendet geeignete gemeinsame Services direkt.

Lokaler optionaler API-Betrieb und eigenständiger Serverbetrieb sollen dieselben Router, Verträge und Anwendungsservices verwenden. Start, Konfiguration und Infrastruktur werden getrennt angebunden. Für den Server sind Abhängigkeiten von GUI, globalem Desktop-Zustand und lokalen Benutzerpfaden zu erfassen und erforderliche Entkopplungen zu planen.

Die Server-Variante stellt die API bereit; Connector und Weboberfläche nutzen sie als Clients. Im Diagramm steht der API-Knoten für die gemeinsame HTTP-Schicht in beiden Betriebsarten. Der lokale API-Dienst ist optional und standardmäßig deaktiviert. Ein eigenständig gestarteter Server stellt die API als regulären Dienst bereit; die Deaktivierungsvorgabe betrifft den lokalen Desktop-Betrieb.

Authentifizierung, Autorisierung, Service-Lebenszyklus und Datenzugriff benötigen definierte Erweiterungspunkte. Parallele Zugriffe, Transaktionsgrenzen und Hintergrundaufgaben sind vor entsprechenden Serverfunktionen zu prüfen. Mehrbenutzerfähigkeit wird erst zugesagt, wenn Datenmodell, Berechtigungen und Services sie nachweislich unterstützen. Diese Architekturziele sind noch keine implementierten Serverfunktionen.

Vorgesehene Paketstruktur: `src/three_dppm_orca_connector/` mit `plugin.py`, `orca_adapter.py`, `api_client.py`, `models.py` und `ui/`. Dazu `tests/`, `docs/` und später ein Build über `pyproject.toml`. Dies ist ein Strukturvorschlag, noch kein angelegtes Python-Paket.

Der API-Client bleibt ohne `orca`-Import testbar. Der Adapter kapselt die Host-API. Keine direkte Datenbankverbindung und keine Nachbildung der Profil-, Bewertungs- oder Best-Attempt-Logik. Netzwerkzugriffe laufen außerhalb zeitkritischer UI-Callbacks; Host-Daten werden im zulässigen Host-Kontext kopiert. Der unterstützte Rückweg zur Oberfläche ist im Spike zu validieren. Beim Entladen dürfen verspätete Antworten keine geschlossene Seite aktualisieren.

Verbindungen erhalten Zeitlimits, begrenzte Antwortgrößen und verständliche Fehler für Offlinebetrieb, Authentifizierung und inkompatible Antworten. Lokales HTTP nur für Loopback; entfernte Instanzen über HTTPS. Zugangsdaten gehören weder in HTML noch in Protokolle oder das Repository. Ablage und Authentifizierung werden mit dem Backend festgelegt. Keine automatische Übertragung von Projekten oder Parametern.

## Vorgeschlagener API-Vertrag

Alle folgenden Routen sind Entwürfe für den ersten lesenden Teil der gemeinsamen API. Vor Implementierung vorhandene 3DPPM-Dienste und OpenAPI prüfen und wiederverwenden. Der Vertrag muss ohne Orca-spezifischen Clientzustand nutzbar sein. Erweiterungsregeln sollen spätere schreibende Funktionen und zusätzliche Server- und Webfunktionen ermöglichen.

Die maßgebliche OpenAPI-Spezifikation wird im 3DPPM-Repository gepflegt. Der Connector referenziert einen festgelegten Vertragsstand; es wird keine unabhängig gepflegte zweite Spezifikation eingeführt. B01/B02 liefern Bestandsprüfung und Vertrag, B03 implementiert den lesenden Dienst und B04 baut den eigenständigen Serverbetrieb aus.

| Route | Zweck im PoC |
| --- | --- |
| `GET /api/v1/health` | Erreichbarkeit und unterstützte API-Version |
| `GET /api/v1/profiles` | Paginierte Profilliste |
| `GET /api/v1/profiles/{profile_id}/attempts` | Versuche mit serverseitig bestimmtem Best Attempt |
| `GET /api/v1/attempts/{attempt_id}/parameters` | Typisierte Parameter und Herkunft |

Vorab festzulegen: stabile IDs mit dokumentiertem Datentyp, die Clients als opake Kennungen behandeln, Pagination, deterministische Sortierung, Fehlerformat, Authentifizierung und Leseberechtigungen, fehlende Werte, Einheiten, Zuordnungen für mehrere Filamente und Versionsaushandlung. Die konkrete Parameterstruktur richtet sich nach dem vorhandenen Datenmodell. Parameter benötigen mindestens Schlüssel, Wert, Typ, Einheit soweit relevant sowie Geltungsbereich und Quelle. Presetwerte dürfen nicht als vollständige effektive Slice-Konfiguration ausgegeben werden.

Schreibende Versuchs- und 3MF-Endpunkte folgen später. Dafür zusätzlich Wiederholschutz, Dateigrenzen, Validierung und Konfliktverhalten vereinbaren. Ein Snapshot ist zunächst nur ein lokaler Vergleichsgegenstand.

## Lizenzprüfung

OrcaSlicer enthält die AGPL-3.0-Lizenz. Für die Verteilung eines im Host geladenen Connectors muss die konkrete Einbindung bewertet werden. Eine HTTP-Grenze zum 3DPPM-Server beantwortet nicht automatisch die Lizenzfrage zwischen Plugin und Slicer. [OrcaSlicer LICENSE.txt](https://github.com/OrcaSlicer/OrcaSlicer/blob/main/LICENSE.txt)

Apache 2.0 ist laut Apache Software Foundation in Richtung GPLv3 kompatibel; daraus folgt keine pauschale Erlaubnis, ein abgeleitetes Gesamtwerk ausschließlich unter Apache zu vertreiben. Die Quelle behandelt GPLv3-Kompatibilität und ersetzt keine konkrete AGPL-Plugin-Prüfung. [Apache-Kompatibilität](https://www.apache.org/licenses/GPL-compatibility.html)

Empfehlung: Vorhandene Repository-Lizenz zuerst feststellen; keine automatische Umlizenzierung. Für Host-Adapter, übernommene Beispiele und Abhängigkeiten Herkunft und Lizenz dokumentieren; etwaige Plugin-Ausnahme gezielt suchen. AGPL-3.0 ist eine zu prüfende Alternative für den Connector. Die proprietäre Lizenz des separaten Backends wird dadurch nicht automatisch geändert. Eine abschließende rechtliche Freigabe liegt nicht vor.

## Veröffentlichung

Orca Cloud dokumentiert manuelle Uploads von `.py`/`.whl` sowie GitHub-Publishing. Dafür wird der Plugin-Eintrag mit `owner/repository` verbunden. Die dokumentierte Action nutzt OIDC mit Audience `orcacloud`, `id-token: write`, `contents: read` und einer pluginspezifischen Veröffentlichungs-URL. Auch private Repositories werden unterstützt. Sichtbare Plugin-Dateien und Release Notes richten sich nach der Cloud-Sichtbarkeit. [Orca Cloud – Publish from GitHub](https://cloud.orcaslicer.com/wiki/#publish-from-github)

Geplant: Build und Tests im Connector-Repository, zuerst lokaler Installationstest, dann nichtöffentlicher Cloud-Test. Veröffentlichung erst nach Lizenz- und Kompatibilitätsprüfung. Releaseversion, Paketmetadaten und Tag müssen übereinstimmen; `v0.1.0` ist für dieses eigenständige Repository ein geeigneter Vorschlag. Die konkrete Cloud-URL wird aus dem Konto übernommen. Noch keinen produktiven Workflow mit Platzhaltern aktivieren.

## Noch fehlende Nachweise

- Lizenzrechtliche Prüfung der Plugin-Verteilung; das GitHub-Repository enthält bereits Apache 2.0, die unverändert bleibt.
- Vorhandene API und wiederverwendbare Services im privaten 3DPPM-Repository.
- Gemeinsames Zielbild für lokalen API- und eigenständigen Serverbetrieb, einschließlich Desktop-Entkopplung, Berechtigungen und Grenzen bei parallelen Zugriffen.
- Erfolgreicher Plugin-Ladevorgang, Parameterzugriff und UI-Lebenszyklus im festgehaltenen Orca-Build.
- Plattformtests: zuerst Windows, danach Linux und macOS vor entsprechender Freigabe.
- Ende-zu-Ende-Test mit echtem Backend sowie nichtöffentliche Cloud-Installation und Aktualisierung.
