# Testbericht 0.1.0-beta.2

Stand: 16. Dezember 2026.

## Praxistest mit Home Assistant und Universal RGB Nano 30

Umgebung: Raspberry Pi mit Home Assistant OS, Home Assistant Core 2026.11.3,
lokales Bluetooth, Chihiros Tageslicht 0.1.0-beta.2 aus dem eigenen
Marketplace-Repository-Link. Vorher wurde ein vollständiges Backup erstellt.
Die bestehende YAML-Tagesautomation und der alte Chihiros-Eintrag wurden nur
für den Test deaktiviert, nicht gelöscht.

Beobachtet und bestanden:

- Installation über den Marketplace-Link und Einrichtung der erkannten Lampe.
- Schutz vor paralleler Steuerung: Einrichtung lehnt einen aktiven alten
  Chihiros-Eintrag für dieselbe Lampe mit einer verständlichen Meldung ab.
- Alle 11 Entitäten angelegt; neue Tagessteuerung startet deaktiviert,
  `sent_rgb` und `last_sent` zunächst leer.
- Manuell mit R/G/B jeweils 5 %: `planned_rgb` und `sent_rgb` jeweils
  `[13,13,13]`, erfolgreicher Zeitstempel und kein Treiberfehler.
- Aus: erfolgreicher Nullbefehl `[0,0,0]`.
- Automatik tagsüber: erfolgreiche Übertragung mit den eingestellten Farben.
- Sonnenaufgang: Faktor 20 %, geplanter und gesendeter Wert `[3,3,3]`.
- Sonnenuntergang: Faktor 13,3 %, geplant `[2,2,2]`, zurückgemeldeter
  quantisierter Treiberwert `[3,3,3]`. Der Treiber bildet die RGB-Werte auf
  die diskreten Kanalstufen des Lampenmodells ab.
- Steuerung deaktiviert: Verbindung freigegeben, Einstellungen bleiben erhalten.
- Echter HA-Neustart bei aktiver manueller Steuerung: Aktivierung, Betriebsart,
  Startzeit, Dauer, Dimmphasen und RGB wiederhergestellt; danach erneut
  erfolgreicher Bluetooth-Befehl `[13,13,13]` ohne Treiberfehler.
- Enthaltenes JavaScript-Modul als HA-Ressource geladen; neue Karte in einer
  ungespeicherten Dashboard-Vorschau mit den echten Entitäten bedient.
- Über die Karte: 7 h → 7 h 30 min → 7 h, Rot erhöhen/verringern,
  Sonnenaufgang 30 → 15 → 30 min, Startzeit und Betriebsart ändern.
- Responsive Browserprüfung bei 390 × 844: Kartenbreite und Scrollbreite
  jeweils 348 Pixel; Plus-/Minus-Tasten 44 × 44 Pixel. Kein horizontales
  Überlaufen innerhalb der Karte. Dies war kein Test auf einem physischen Handy.

Endzustand: Die Kartenvorschau wurde verworfen, das bisherige Dashboard blieb
unverändert. Neue Tagessteuerung ausgeschaltet und neuer Integrationseintrag
deaktiviert. Alter Treiber 0.19.3 und alte Tagesautomation wieder aktiviert.
Die alte Verbindung wurde mit einem niedrigen Lichtbefehl geprüft; danach die
ursprüngliche Automatik wieder angewendet. Alte Werte bestätigt: 15:00 Uhr,
7 Stunden, 30/30 Minuten, RGB 50/45/40, Gesamt 100 %. Kein Backup-Restore nötig.

Diese Prüfung bestätigt erfolgreiche Treiberübertragungen an die reale Lampe.
Sie umfasst keine photometrische Messung und keine unabhängige Bestätigung der
tatsächlich abgestrahlten Farben oder Helligkeit. Ein `sent_rgb`-Wert ist kein
Sensorwert der Lichtabgabe. Es wird keine vollständige Hardwarefreigabe behauptet.

## Automatisierte Prüfungen

- 28 Tests: Tagesgrenzen, Mitternacht, kurze und überlange Dimmphasen,
  RGB-/Helligkeitsberechnung, Eingabeprüfung, Halbstundenschritte, Speicherung,
  Befehlsbündelung, Deaktivierung und Bluetooth-Fehlerbehandlung.
- Echter mitgelieferter Encoder mit aufzeichnendem Transport: Uhrzeitpaket bei
  Wiederverbindung, RGB-Befehle, Ausschalten und gültige Prüfsummen.
- Python-Kompilierung und JavaScript-Syntaxprüfung.
- HACS und hassfest ohne ignorierte Prüfungen erfolgreich auf GitHub.
- Lokale Komponentenprüfungen mit Python 3.12.16; diese simulieren HA-Speicher,
  Timer und Konfigurationseinträge. Ergänzender echter HA-Test siehe oben.
- Tests mit bleak 3.1.0 und bleak-retry-connector 4.7.1 bestanden. Home Assistant
  verwaltet seine Bluetooth-Abhängigkeiten selbst; die Mindestanforderung ist
  bleak-retry-connector >=4.6.1.

## Noch offen

- Wiederholung der Stromtests über längere Trennzeiten und verschiedene Tagesphasen.
- Bluetooth außerhalb der Reichweite: echte Unterbrechung, Fehleranzeige und
  anschließende Wiederverbindung. Bislang nur automatisiert simuliert.
- Vollständiger Tageszyklus, Langzeitbetrieb und realer Verlauf über Mitternacht.
- Bedienung auf einem physischen Android-/iOS-Gerät.
- Andere RGB-Lampen und Bluetooth-Proxys benötigen eigene Hardwaretests.
- Installation durch einen weiteren Nutzer auf einem anderen System.

## Ergänzung: physische Stromunterbrechung bestanden

Am 16. Dezember wurde die Lampe durch den Nutzer jeweils etwa zehn Sekunden
vom Strom getrennt und wieder angeschlossen:

- Manuell, RGB jeweils 5 %: Nutzer bestätigt erneutes Leuchten mit der
  eingestellten niedrigen Helligkeit. Erneute erfolgreiche Bluetooth-Übertragung
  ohne Treiberfehler; anschließender Wechsel auf Automatik ebenfalls steuerbar.
- Automatik: vor der Unterbrechung Lichtbeginn 14:08 Uhr, Aufgang eine Minute,
  RGB jeweils 5 % eingestellt. Die Lampe sollte zunächst aus bleiben.
  Ohne manuellen Einschaltbefehl nach dem Wiedereinstecken wechselte die
  Integration über Sonnenaufgang auf Tag und sendete um 14:09:56 Uhr erfolgreich
  `[13,13,13]`, ohne Treiberfehler. Nutzer bestätigt anschließend sichtbares Licht.

Die Minutentaktung der Steuerung verschiebt den Übergang innerhalb ihres
Abfrageintervalls; der Zielwert wurde nach dem rechnerischen Ende um 14:09
gesendet. Die Tests bestätigen Wiederaufnahme in diesem Aufbau. Ob der
Lampenspeicher nach zehn Sekunden tatsächlich seine Uhrzeit verloren hatte,
wurde nicht separat ausgelesen. Längere Stromtrennung und weitere Tagesphasen
sind deshalb nicht als geprüft anzusehen. Nach beiden Tests wurde die bisherige
Steuerung mit den ursprünglichen Einstellungen wiederhergestellt.

## Reproduzieren

```bash
python -m pip install -r requirements-test.txt
python scripts/build_metadata.py
python -m unittest discover -s tests -v
python -m compileall -q custom_components
node --check custom_components/chihiros_daylight/frontend/chihiros-daylight-card.js
```

Für Praxistests siehe [BETA_TESTING.md](BETA_TESTING.md).
GitHub Actions führen die automatisierten Prüfungen unter Linux aus und
bauen die Downloadpakete. Ergebnisse sind im Actions-Bereich des Repositorys
öffentlich einsehbar.
