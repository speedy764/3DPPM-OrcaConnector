# Lesende 3DPPM-API im OrcaSlicer-Connector

Der Tab **3DPPM Snapshot** zeigt Profile, Versuche, die explizite Best-Markierung und gespeicherte Parameter. Die Ansicht lädt weitere Ergebnisse über den vom Server gelieferten Offset. Neben einem gespeicherten Prozesswert kann sie den lokalen OrcaSlicer-Wert mit demselben technischen Schlüssel anzeigen. Die Gegenüberstellung zeigt Originaltexte. Sie leitet daraus keine effektive Druckkonfiguration oder Werkzeugzuordnung ab.

## Verbindung einrichten

1. Das [Plugin lokal installieren](c03-snapshot-prototype.md#installation) und den lesenden Dienst in 3DPPM starten. Standardadresse ist `http://127.0.0.1:8765/api/v1`. Für Server außerhalb numerischer Loopback-Adressen ist HTTPS erforderlich.
2. In OrcaSlicer unter **Plugins → 3DPPM Snapshot → Berechtigungen** dem Plugin Zugriff auf den konfigurierten API-Host geben. Für die Standardeinstellung unter **HTTP-Netzwerk** `http://127.0.0.1` eintragen. OrcaSlicer 2.5.5 behandelt diesen Eintrag als Host-Freigabe. Beim ersten Verbindungsversuch kann OrcaSlicer das Starten eines Hintergrundthreads abfragen.
3. Im Tab **3DPPM Snapshot** die API-Adresse und den Lesetoken aus den 3DPPM-Einstellungen eingeben und **Verbindung testen** wählen. Health ist öffentlich. Profile, Versuche und Parameter benötigen die entsprechenden Leserechte. Der Connector leert das Eingabefeld nach dem Absenden und hält den Token im Speicher, bis die Verbindung ersetzt, die Seite neu aufgebaut oder das Plugin entladen wird.
4. Ein Profil und einen Versuch auswählen. Bei einer größeren Ergebnisliste auf **Weitere Profile**, **Weitere Versuche** oder **Weitere Parameter** klicken. Nach einem vorübergehenden Fehler kann dieselbe Listen- oder Parameterabfrage wiederholt werden. **Snapshot lesen** aktualisiert die Werte aus OrcaSlicer lokal.

Der Client führt ausschließlich GET-Aufrufe aus. Er sendet den Token nur für geschützte Aufrufe an die eingestellte Adresse und folgt keinen Weiterleitungen. Die Serveradresse und der Token sind Sitzungseinstellungen. Der lokale Snapshot wird nicht an den Dienst übertragen. Abfragen laufen in Hintergrundthreads. Die Oberfläche ordnet Antworten der aktuellen Anfrage zu und verwirft ältere Antworten bei Auswahlwechsel.

## Vertrag und reproduzierbare Tests

Maßgeblich ist `3dppm-read-api-v1-1.0.0` aus dem festen 3DPPM-Commit [c1ba52c](https://github.com/speedy764/3DPPM/tree/c1ba52c1a3c45f475dd774cebdbb7408a33c6165/docs/api). Der Connector führt keine Kopie der OpenAPI-Spezifikation. Die Tests lesen Spezifikation, Manifest und Beispielantworten direkt aus dem Git-Objekt und prüfen deren SHA-256-Summen. Falls der 3DPPM-Checkout nicht in `.review-3dppm` eine Ebene über dem Connector liegt, `THREEDPPM_CONTRACT_REPO` auf dessen Pfad setzen.

```text
python -m unittest discover -s tests -v
node tests/pages.test.js
```

Die HTTP-Tests verwenden einen temporären Loopback-Server ohne OrcaSlicer. Sie prüfen gültige Vertragsantworten, Pagination, URL-Kodierung, Timeout, 401/403/404/5xx, fehlerhafte Daten und die Ablehnung von Weiterleitungen. Der JavaScript-Test prüft, dass der Snapshot bei ausstehender API-Antwort bedienbar bleibt und Antworten einer früheren Auswahl ignoriert werden.

## Live-Test mit OrcaSlicer 2.5.5

- Isoliertes Windows-Testprofil mit Connector 0.2.0 und lokalem Dienst auf Port 8765. Der öffentliche Health-Endpunkt meldete HTTP 200, API-Major 1 und Vertrag 1.0.0. Der Dienst wies eine Profilabfrage ohne Token mit HTTP 401 ab.
- Mit dem im Slicer eingegebenen Lesetoken wurden die geschützte Profilliste und die Versuchsliste eines Profils im Tab geladen. Für den gewählten Versuch meldete die Parameteransicht „2 von 2 gespeicherten Parametern.“
- OrcaSlicer verlangte zuerst die Freigabe für Hintergrundthreads und Netzwerkzugriff. Die Parameterabfrage wurde nach der einmaligen URL-Freigabe durch erneute Auswahl des Versuchs erfolgreich wiederholt. Für wechselnde IDs und Seiten lässt sich der API-Host in den Plugin-Berechtigungen freigeben.
- Die neuen Wiederholen-Schaltflächen und die präzisere Fehlermeldung bei verweigerter Netzwerkfreigabe wurden anschließend in den automatisierten Tests geprüft.

[OrcaSlicer Plugin-Berechtigungen](https://github.com/OrcaSlicer/OrcaSlicer/wiki/plugin_audit_hook)
