# Implementierungsplan und Issue-Entwürfe

Diese Einträge sind lokal vorbereitete Arbeitspakete. Es wurden keine GitHub-Issues angelegt und keine Repositories veröffentlicht. Abhängigkeiten bezeichnen die untenstehenden lokalen Kennungen.

Die API wird als gemeinsame Produktschnittstelle für Connector, Server-Variante und spätere Weboberfläche entwickelt. Der lesende Connector-PoC ist der erste Meilenstein. Lokaler API-Betrieb und eigenständiger Serverbetrieb sollen denselben Vertrag und dieselben Anwendungsservices nutzen; die portable Desktop-Anwendung bleibt ohne HTTP-Dienst nutzbar.

Der konkrete Auftrag zur Bestandsprüfung und Vertragserstellung steht im [Arbeitsauftrag für das 3DPPM-Repository](arbeitsauftrag-3dppm-openapi-v1.md).

Dieser Arbeitsauftrag umfasst B01/B02. B03/B04 sind nachfolgende Implementierungsaufträge. Die gemeinsame OpenAPI-Spezifikation wird im 3DPPM-Repository gepflegt; der Connector referenziert einen festgelegten Vertragsstand. Die Server-Variante stellt diese API bereit, Connector und Weboberfläche sind deren Clients.

## Reihenfolge

1. C01 und B01 liefern belastbare Grundlagen.
2. C02 und B02 klären Lizenz und gemeinsamen API-Vertrag einschließlich Server-Zielbild.
3. C03 validiert den Host unabhängig vom Backend.
4. C04 und B03 implementieren den lesenden PoC.
5. C05 weist das Zusammenspiel nach.
6. C06 bereitet die Distribution vor; Schreibfunktionen folgen separat.
7. B04 baut nach B03 den eigenständigen Serverbetrieb auf derselben API-Grundlage aus und kann unabhängig von C06 erfolgen; Webfunktionen folgen auf Basis dieses Vertrags.

## Connector-Repository: speedy764/3DPPM-OrcaConnector

### C01 – Repository und Zielplattform inventarisieren

Ziel: Vorhandenen Remote-Inhalt, Lizenz, Branch und Entwicklungsregeln feststellen; installierten Orca-Build, Betriebssystem und eingebettete Python-Version erfassen. Lokale Dateien vor einem späteren Zusammenführen mit dem Remote abgleichen.

Abnahme: Inventar mit Versions-/Commitangaben und Quellen liegt vor; unterstützte Testkonfiguration ist explizit dokumentiert.

### C02 – Lizenz für Plugin-Verteilung klären

Abhängigkeit: C01. Prüfen, ob der relevante Host-Stand eine Plugin-Ausnahme enthält; übernommene Quellen und geplante Dependencies inventarisieren. Apache-2.0-Wunsch gegenüber Host-Lizenz bewerten, Entscheidung durch Rechteinhaber festhalten.

Abnahme: Begründete Lizenzentscheidung und notwendige Hinweise liegen vor. Bestehende Lizenz wird nur mit entsprechender Autorisierung geändert. Öffentliche Distribution bleibt bis zur Klärung ausstehend.

### C03 – Minimalen Pages- und Snapshot-Spike erstellen

Abhängigkeit: C01. Eigenes Tab mit statischem Inhalt lokal installieren, Nachrichtenweg testen und ein bearbeitetes Prozesspreset plus Filamentwerte lesen. Noch keine Backend-Abhängigkeit.

Abnahme: Tab öffnet sich; Snapshot berücksichtigt ungespeicherte Änderungen oder weist deren Fehlen aus. Mehrere Filamente und Objekt-/Platten-Overrides werden geprüft. Snapshot-Abdeckung, fehlende APIs und Threadregeln sind dokumentiert. Entladen und erneutes Laden erzeugen keine verwaisten Fenster oder Callbacks. Ergebnis enthält Installationsanleitung und manuelles Testprotokoll.

### C04 – API-Client und lesende Oberfläche implementieren

Abhängigkeiten: C03, B02. Konfigurierbare Serveradresse, Verbindungstest, Profil-/Versuchsauswahl, Best-Attempt-Anzeige und Parameteransicht. Snapshot ausschließlich lokal vergleichen. UI-Zustände: lädt, leer, verbunden, offline, verweigerte Berechtigung und inkompatible API.

Abnahme: Clienttests ohne Orca decken gültige Antworten, Pagination, Timeout, 401/403, 404, 5xx und fehlerhafte Daten ab. Secrets erscheinen nicht in Logs. Wechsel der Auswahl verwirft veraltete Antworten. UI bleibt bei langsamem Server bedienbar.

### C05 – Ende-zu-Ende-PoC nachweisen

Abhängigkeiten: C04, B03. Echte Profile und Versuche über die API anzeigen und Slicer-Snapshot lesen. Bestehende portable Desktop-Nutzung parallel prüfen.

Abnahme: Reproduzierbares Testprotokoll mit Versionen, leerer Datenbasis, mehreren Versuchen, Offlinebetrieb, verweigerter Netzwerkfreigabe und Plugin-Neuladen. Keine unbeabsichtigten Änderungen an Presets oder 3DPPM-Daten. Mocktests allein erfüllen dieses Issue nicht.

### C06 – Build, CI und nichtöffentliche Distribution vorbereiten

Abhängigkeiten: C02, C05. Paketformat nach Spike festlegen, Versionierung und Kompatibilitätsmatrix ergänzen, Tests und Paketprüfung in CI ausführen. Cloud-Eintrag mit diesem Repository verbinden und dokumentierten OIDC-Ablauf übernehmen. Upload-Dateien explizit auswählen.

Abnahme: Paket lässt sich aus sauberem Checkout bauen und lokal installieren. Freigegebenes Release verwendet denselben geprüften Stand. Nichtöffentliche Cloud-Installation und Update sind protokolliert. Nur tatsächlich getestete Plattformen werden beworben; öffentliche Veröffentlichung ist eine eigene Freigabe.

## Backend-Repository: speedy764/3DPPM

### B01 – Bestehende Services und API inventarisieren

Vorhandene Profil-, Versuchs-, Parameter- und Bewertungsservices sowie FastAPI-Stand und OpenAPI prüfen. Vorhandene Server-/Webplanung, GUI-Abhängigkeiten, globale Zustände, Benutzerpfade und Grenzen bei parallelen Zugriffen erfassen. Keine direkte Anbindung des Connectors an interne Dateien oder Tabellen planen.

Abnahme: Wiederverwendbare Einstiegspunkte mit Dateipfad und Symbolname, Datenbegriffe, bestehende Routen und Lücken sind dokumentiert; keine parallele Geschäftslogik wird eingeführt. Erforderliche Entkopplungen für eigenständigen Serverbetrieb sind benannt.

### B02 – Gemeinsamen lesenden API-v1-Vertrag vereinbaren

Abhängigkeit: B01. Routenvorschläge aus den technischen Grundlagen mit vorhandenen Schnittstellen abgleichen. Authentifizierung, Leseberechtigungen, IDs, Version, Pagination, Fehler, Parametertypen und Best-Attempt-Semantik festlegen. Synthetische oder anonymisierte Beispieldaten bereitstellen. Clientunabhängige Ressourcen und additive Erweiterungsregeln für Server- und Webfunktionen definieren. Gemeinsames Zielbild für lokalen API- und eigenständigen Serverbetrieb einschließlich Konfiguration, Service-Lebenszyklus und Datenzugriff dokumentieren.

Abnahme: Validierter OpenAPI-Vertrag plus schemakonforme Beispiele liegen im 3DPPM-Repository vor und sind über einen festgelegten Stand im Connector-Repository referenzierbar. Der Vertrag benötigt keinen Orca-spezifischen Clientzustand. Gemeinsame Komponenten, Berechtigungsgrenzen, Desktop-Entkopplungen und offene Fragen zu parallelen Zugriffen sind dokumentiert. Der Connector benötigt keinen Zugriff auf proprietären Core-Quellcode. In diesem Arbeitspaket werden noch keine produktiven Endpunkte implementiert. Offene vertragsrelevante Entscheidungen werden als Blockaden ausgewiesen; B02 ist erst nach deren Klärung als Grundlage für C04/B03 abgenommen.

### B03 – Minimalen optionalen API-Dienst bereitstellen

Abhängigkeit: B02. Lesende Routen als Adapter vorhandener Services umsetzen. FastAPI übernimmt HTTP und Validierung; Geschäftsregeln bleiben in gemeinsamen Anwendungsservices. Router und Services müssen für lokalen und späteren eigenständigen Serverbetrieb wiederverwendbar sein. Lokaler Dienst optional und standardmäßig deaktiviert, standardmäßig an Loopback gebunden und mit definierter Zugriffskontrolle. Start und Stop dürfen die Desktop-Datenhaltung nicht beschädigen.

Abnahme: API-Vertragstests mit realistischen Testdaten, korrekter Best-Attempt-Zuordnung und Zugriffskontrolle bestehen. Portable Desktop-Anwendung startet auch ohne API-Konfiguration und ohne API-Dienst. Lesende Endpunkte benötigen keine laufende GUI; deren Services und Konfiguration sind für eigenständigen Betrieb verwendbar. C05 kann gegen eine dokumentierte lokale Instanz laufen.

### B04 – Eigenständigen Serverbetrieb auf gemeinsamer API-Grundlage ausbauen

Abhängigkeit: B03. Separaten Start und Stop, Serverkonfiguration, Authentifizierung und Autorisierung sowie Datenzugriff auf Grundlage des B02-Zielbilds umsetzen. Dieselben Router und Anwendungsservices verwenden. Anforderungen an parallele Zugriffe und gegebenenfalls Mehrbenutzerbetrieb konkretisieren; erforderliche Transaktions- und Berechtigungsregeln vor Freigabe umsetzen. Anforderungen der Weboberfläche an Browser-Anmeldung, Herkunftsfreigaben und Deployment anhand des gewählten Betriebsmodells festlegen.

Abnahme: Der Server startet ohne Desktop-Oberfläche und erfüllt denselben lesenden OpenAPI-Vertrag. Integrationstests weisen Zugriffskontrolle und den ausdrücklich freigegebenen Parallelitätsumfang nach. Betriebsanleitung und unterstützte Konfigurationen liegen vor. Mehrbenutzerbetrieb bleibt ausstehend, solange dessen Daten- und Berechtigungsmodell nicht nachgewiesen ist. C05 erfordert B04 noch nicht; vor einer Freigabe des Connectors für eigenständige Serverinstanzen ist der Ende-zu-Ende-Test um diesen Betriebsmodus zu ergänzen.

## Spätere Ausbaustufen

- Weboberfläche als weiterer Client der gemeinsamen API entwickeln; fehlende fachliche Funktionen im gemeinsamen Vertrag ergänzen und vorhandene Anwendungsservices wiederverwenden.
- Neuen Versuch nach ausdrücklicher Nutzeraktion speichern, einschließlich Herkunft, Wiederholschutz und Validierungsfehlern.
- Gespeicherte 3MF verknüpfen bzw. importieren, mit Dateigrenzen und sicherer Archivverarbeitung auf dem Server.
- Parameterübernahme über einen separat nachgewiesenen Import-/Presetweg; Sicherung und Wiederherstellung vor Änderungen.
- Druckereignisse zur Zuordnung nutzen; Qualitätsbewertungen weiter explizit erfassen.

Der erste Meilenstein ist erreicht, wenn C05 bestanden ist. Ein lokaler PoC ist keine Freigabe für produktive Nutzung oder öffentliche Distribution.
