# 3DPPM Orca Connector

Planung einer eigenständigen OrcaSlicer-Erweiterung für die versionierte 3DPPM REST-API.

Der Connector soll Profile, Versuche und Bewertungen im Slicer zugänglich machen. Geschäftslogik und Datenhaltung bleiben in 3DPPM; die portable Desktop-Anwendung bleibt eigenständig nutzbar.

Die versionierte REST-API ist als gemeinsame Produktschnittstelle für den Orca Connector, die Server-Variante und eine spätere Weboberfläche vorgesehen. Der Connector ist der erste Client; ein lesender API-v1-Vertrag bildet den ersten Ausbauschritt.

FastAPI soll HTTP und Validierung übernehmen und vorhandene Anwendungsservices wiederverwenden. Geschäftsregeln bleiben unabhängig von FastAPI und den Clients. Lokaler optionaler API-Betrieb und eigenständiger Serverbetrieb sollen dieselben Router, Verträge und Services nutzen. Die Desktop-Anwendung bleibt ohne laufenden HTTP-Dienst nutzbar.

Die Planung berücksichtigt Konfiguration, Authentifizierung, Berechtigungen und parallele Zugriffe. Eigenständiger Serverbetrieb und Mehrbenutzerfähigkeit müssen vor einer entsprechenden Freigabe gesondert nachgewiesen werden.

**Status:** Der Connector-Prototyp liest Einstellungen in OrcaSlicer 2.5.5 und zeigt Profile, Versuche und gespeicherte Parameter über die lesende 3DPPM API v1 an. [API-Verbindung und Tests](docs/c04-read-api.md) · [Lokaler Snapshot](docs/c03-snapshot-prototype.md)

Die gemeinsame OpenAPI-Spezifikation wird im 3DPPM-Repository gepflegt. Dieses Repository enthält die Connector-Planung und referenziert später einen festgelegten Vertragsstand. Der aktuelle Arbeitsauftrag umfasst die Bestandsprüfung und Vertragserstellung (B01/B02); Implementierung und Serverausbau folgen in B03/B04.

- [Technische Grundlagen und Architektur](docs/technical-foundation.md)
- [Implementierungsplan und Issue-Entwürfe](docs/implementation-plan.md)
- [Arbeitsauftrag für das 3DPPM-Repository: Serviceprüfung und OpenAPI-v1-Vertrag](docs/arbeitsauftrag-3dppm-openapi-v1.md)


## Lizenz

Das Connector-Repository und das daraus entwickelte OrcaSlicer-Plugin stehen unter der GNU Affero General Public License, Version 3 oder einer späteren Version (AGPL-3.0-or-later). Der vollständige Lizenztext und die Entscheidung zur Plugin-Verteilung sind hier dokumentiert. [Lizenztext](LICENSE) · [Lizenzprüfung](docs/license-review.md)
