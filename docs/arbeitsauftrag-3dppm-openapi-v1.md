# Arbeitsauftrag: Bestehende Services prüfen und lesenden OpenAPI-v1-Vertrag erstellen

Prüfe die bestehenden 3DPPM-Services und erstelle eine OpenAPI-Spezifikation für einen minimalen, ausschließlich lesenden API-v1-Vertrag. Erster Client wird der separat entwickelte **3DPPM Orca Connector**.

Ziel ist ein überprüfbarer Schnittstellenvertrag als Grundlage für die spätere FastAPI-Implementierung und die parallele Connector-Entwicklung.

**Die API ist eine gemeinsame Produktschnittstelle von 3DPPM.** Sie muss sowohl den Orca Connector als auch die Entwicklung der Server-Variante und einer späteren Weboberfläche unterstützen. Der Connector ist der erste Client; der lesende API-v1-Vertrag ist der erste Ausbauschritt dieser gemeinsamen Schnittstelle.

Der Auftrag umfasst die Bestandsprüfung und Vertragserstellung (B01/B02 im Connector-Implementierungsplan). Die Implementierung des lesenden Dienstes (B03) und der Ausbau des eigenständigen Serverbetriebs (B04) folgen separat. Die Server-Variante stellt die gemeinsame API bereit; Connector und Weboberfläche nutzen sie als Clients.

## Übergreifendes Architekturziel

- FastAPI bildet die HTTP- und Validierungsschicht über wiederverwendbaren Anwendungsservices. Geschäftsregeln bleiben unabhängig von FastAPI, Connector und Weboberfläche.
- API-Datenmodelle bilden fachliche 3DPPM-Begriffe ab. Orca-spezifische Parameter und Herkunftsangaben werden bei Bedarf ausdrücklich gekennzeichnet; sie bestimmen nicht die allgemeine API-Struktur.
- Die portable Desktop-Anwendung bleibt ohne laufenden HTTP-Dienst nutzbar. Vorhandene Anwendungsservices sollen zugleich für Desktop und Server wiederverwendbar sein.
- Lokaler optionaler API-Betrieb und eigenständiger Serverbetrieb sollen dieselben Router, Verträge und Anwendungsservices verwenden. Unterschiede in Start, Konfiguration und Infrastruktur werden getrennt behandelt.
- Die Vorgabe „optional und standardmäßig deaktiviert“ betrifft den lokalen Desktop-API-Dienst. Ein eigenständig gestarteter Server stellt die API als regulären Dienst bereit.
- Konfiguration, Authentifizierung, Autorisierung, Service-Lebenszyklus und Datenzugriff erhalten klare Erweiterungspunkte für den Serverbetrieb. Keine festen Benutzer-, Dateipfad- oder globalen Desktop-Zustände in den API-Vertrag übernehmen.
- Anforderungen an parallele Zugriffe, Transaktionen und Hintergrundaufgaben untersuchen und dokumentieren. Eine Mehrbenutzerfähigkeit wird erst zugesagt, wenn Datenmodell, Berechtigungen und Services sie nachweislich unterstützen.
- Spätere schreibende Funktionen und weitere Clients sollen additiv ergänzt werden können. Im aktuellen Auftrag werden dafür Architekturentscheidungen dokumentiert; zusätzliche Endpunkte oder Serverfunktionen werden noch nicht implementiert.

## 1. Repository und vorhandene Funktionen prüfen

Lies zuerst die geltenden Entwicklungs- und Architekturregeln. Untersuche anschließend:

- Vorhandene FastAPI-Anwendung, HTTP-Schnittstellen und OpenAPI-Dokumente.
- Services für Profile, Versuche, Parameter, Bewertungen und Best Attempt.
- Vorhandene Datenmodelle, IDs, Serialisierung und Validierung.
- Authentifizierung, Konfiguration und Tests.
- Lebenszyklus und Datenzugriff der portablen Desktop-Anwendung.
- Bereits geplante oder vorhandene Server- und Webarchitektur sowie Abhängigkeiten von GUI, globalem Zustand und lokalen Benutzerpfaden.

Dokumentiere die wiederverwendbaren Einstiegspunkte mit **Dateipfad und Symbolname**. Benenne fehlende Funktionen und mögliche Hindernisse.

Es gilt **Reuse before new**: Keine parallele Geschäftslogik und kein neuer direkter Datenbankzugriff, wenn geeignete Services vorhanden sind.

## 2. Minimalen lesenden API-Vertrag definieren

Prüfe folgende Routenvorschläge gegen die vorhandene Architektur:

| Methode und Route | Zweck |
|---|---|
| `GET /api/v1/health` | Erreichbarkeit und unterstützte API-Version |
| `GET /api/v1/profiles` | Profile paginiert auflisten |
| `GET /api/v1/profiles/{profile_id}/attempts` | Versuche eines Profils einschließlich Best-Attempt-Kennzeichnung |
| `GET /api/v1/attempts/{attempt_id}/parameters` | Parameter eines Versuchs mit Typ, Einheit und Herkunft |

Übernimm vorhandene kompatible Routen und Konventionen. Begründe Abweichungen von diesen Vorschlägen.

Definiere verbindlich:

- Stabile IDs und deren Datentypen.
- Clients behandeln IDs als opake Kennungen und leiten daraus keine fachliche Bedeutung ab.
- Minimale Antwortfelder, Pflichtfelder und optionale Felder.
- Unterschied zwischen fehlenden Werten, `null` und leeren Listen.
- Pagination und deterministische Sortierung.
- Authentifizierung und erforderliche Leseberechtigungen.
- Einheitliches Fehlerformat und relevante HTTP-Statuscodes.
- API-Versionierung und Verhalten bei inkompatiblen Versionen.
- Verhalten bei unbekannten Profilen, unbekannten Versuchen und fehlendem Best Attempt.
- Clientunabhängige fachliche Benennung und Erweiterungsregeln für spätere Server- und Webfunktionen.

Die Best-Attempt-Kennzeichnung muss aus der bestehenden 3DPPM-Geschäftslogik stammen. Der Connector darf sie nicht selbst berechnen müssen.

## 3. Parameterdarstellung fachlich klären

Untersuche, wie 3DPPM Parameter tatsächlich speichert. Definiere darauf aufbauend ein Schema, das mindestens Folgendes ausdrücken kann:

- Parameterschlüssel und Wert.
- Datentyp und gegebenenfalls Einheit.
- Geltungsbereich, beispielsweise Prozess, Drucker oder Filament.
- Herkunft und gegebenenfalls Zuordnung zu einem Filament oder Werkzeug.
- Fehlende beziehungsweise nicht erfasste Parameter.

Unterscheide gespeicherte Presetwerte von vollständig aufgelösten effektiven Druckparametern. Versprich keine Auflösung von Vererbung oder Overrides, die die vorhandenen Services nicht leisten.

## 4. OpenAPI-Spezifikation und Beispieldaten erstellen

Erstelle eine maschinenlesbare OpenAPI-Spezifikation im vorhandenen Dokumentationsverzeichnis. Falls keine Konvention existiert, verwende:

- `docs/api/openapi-v1.yaml`
- `docs/api/service-inventory.md`
- `docs/api/api-v1-decisions.md`
- `docs/api/examples/`

Nutze eine OpenAPI-Version, die zur vorhandenen Toolchain passt.

Die maßgebliche Spezifikation wird in diesem 3DPPM-Repository gepflegt. Halte einen eindeutig referenzierbaren Vertragsstand fest, den das Connector-Repository für Entwicklung und Kompatibilitätsprüfungen verwenden kann. Keine unabhängig gepflegte zweite Spezifikation im Connector-Repository einführen.

Die Spezifikation muss enthalten:

- Eindeutige `operationId` je Operation.
- Wiederverwendbare Daten- und Fehlerschemas.
- Requestparameter, Antworten und Sicherheitsdefinitionen.
- Synthetische oder anonymisierte Beispieldaten.

Beispiele sollen mindestens abdecken:

- Leere Profilliste.
- Profil mit mehreren Versuchen.
- Profil mit und ohne Best Attempt.
- Parameter unterschiedlicher Datentypen und mehrere Filamentzuordnungen.
- Nicht gefundenes Objekt und fehlende Zugriffsberechtigung.

Nicht geklärte fachliche Fragen dürfen nicht stillschweigend als Tatsachen festgeschrieben werden. Dokumentiere Annahmen und offene Entscheidungen ausdrücklich.

Dokumentiere in `api-v1-decisions.md` außerdem das Zielbild für lokalen API-Betrieb und eigenständigen Serverbetrieb: gemeinsame Komponenten, erforderliche Entkopplungen vom Desktop, Konfigurations- und Berechtigungsgrenzen sowie bekannte Einschränkungen bei parallelen Zugriffen. Trenne notwendige Grundlagen des lesenden Vertrags von späteren Server-Ausbaustufen.

## 5. Spezifikation validieren

Verwende möglichst vorhandene Prüfwerkzeuge und ergänze nur notwendige Validierung.

Prüfe:

- Gültigkeit der OpenAPI-Spezifikation.
- Auflösbarkeit sämtlicher Schema-Referenzen.
- Übereinstimmung der Beispiele mit den Schemas.
- Konsistenz zwischen dokumentierten Services und vorgeschlagenem Vertrag.

Dokumentiere die ausgeführten Prüfungen und Ergebnisse.

## Rahmenbedingungen

- Noch keinen produktiven FastAPI-Dienst implementieren.
- Keine Schreibendpunkte, Uploads oder Datenbankmigrationen.
- Bestehendes Desktop-Verhalten unverändert lassen.
- Keinen Serverzwang einführen.
- Keine Zugangsdaten oder echten Nutzerdaten in Beispielen verwenden.
- Keine bestehenden Schnittstellen entfernen oder inkompatibel ändern.
- Keine Veröffentlichung und kein Deployment durchführen.

## Abnahmekriterien

Der Auftrag ist abgeschlossen, wenn:

1. Die wiederverwendbaren Services mit konkreten Codeverweisen dokumentiert sind.
2. Ein validierter OpenAPI-Vertrag für die vier lesenden Funktionen vorliegt.
3. Beispieldaten die Connector-Entwicklung gegen simulierte Antworten ermöglichen.
4. Authentifizierung, Pagination, Fehler und Parametersemantik festgelegt sind. Verbleibende vertragsrelevante Blockaden sind ausdrücklich zu dokumentieren; solange sie offen sind, gilt der Vertrag noch nicht als für C04/B03 abgenommen.
5. Die nächsten Implementierungsschritte für den optionalen FastAPI-Dienst mit Abhängigkeiten beschrieben sind.
6. Der Vertrag ohne Orca-spezifischen Clientzustand nutzbar ist und die gemeinsame Nutzung durch Connector, Server-Variante und spätere Weboberfläche berücksichtigt.
7. Ein dokumentiertes Server-Zielbild die wiederverwendbaren Komponenten, Desktop-Abhängigkeiten und erforderlichen Folgeschritte für eigenständigen Betrieb und gegebenenfalls Mehrbenutzerbetrieb benennt.

Berichte abschließend knapp über **erstellte Dateien, wesentliche Entscheidungen, Validierungsergebnisse und offene Blockaden**.
