# Chihiros Tageslicht

[English](README.en.md) · [Beta testen](docs/BETA_TESTING.md) · [Fehler melden](https://github.com/vento909works/chihiros-tageslicht/issues/new/choose)

**Inoffizielle Tageslichtsteuerung für Chihiros-Lampen.** Dieses unabhängige
Community-Projekt ist weder ein Produkt von Chihiros noch von Home Assistant
oder der Open Home Foundation und wird von diesen nicht herausgegeben oder
als offiziell unterstützt dargestellt. Produktnamen dienen der Beschreibung
der Kompatibilität; die jeweiligen Kennzeichenrechte bleiben unberührt.

Eigenständige Home-Assistant-Integration mit Bluetooth-Treiber und kompakter
Bedienkarte für Chihiros-RGB-Aquarienlampen. Eine Installation, keine zusätzliche
Chihiros-Integration, keine zusätzlichen Custom Cards.

[![In Home Assistant öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=vento909works&repository=chihiros-tageslicht&category=integration)

![Aquarium-Lichtsteuerung in Home Assistant](docs/images/home-assistant-steuerung.png)

*Die bisherige, im Alltag verwendete Home-Assistant-Ansicht als Ausgangspunkt
dieses Projekts. Die neue eigenständige Beta-Karte enthält dieselben grundlegenden
Bedienfunktionen, hat aber eine eigene Darstellung. Das Bild belegt keinen
Hardwaretest der neuen Integration.*

**Version 0.1.0-beta.3 — Vorabversion.** Die neue Profilverwaltung wurde mit automatisierten Tests geprüft; ein Hardwaretest dieser Version steht noch aus. Erste Praxistests der vorherigen Version der Integration
mit einer Universal RGB Nano 30 unter Home Assistant OS 2026.11.3 sind bestanden:
Einrichtung, echte Bluetooth-Befehle, Manuell, Aus, Automatik mit Dimmphasen und
Wiederaufnahme nach HA-Neustart sowie automatischer Lichtbeginn nach einer
zehnsekündigen Stromunterbrechung der Lampe. Reichweitenverlust, längere
Stromtrennung und Langzeitbetrieb sind noch offen. Einzelheiten und Grenzen im
[Testbericht](docs/TESTING.md). Automatisierte Tests allein ersetzen keine
Hardware-Abnahme.

## Funktionen

- Direkte Bluetooth-Kommunikation über den eingebauten, offen lizenzierten Treiber.
- Lampenauswahl über Home Assistants Bluetooth-Erkennung.
- Auswahl: **Aus**, **Mein Tagesplan**, **Vollgas** und eigene Profile.
- Bis zu 20 unabhängige Profile; Änderungen werden automatisch im ausgewählten Profil gespeichert.
- Profile direkt im Betriebsart-Menü anlegen, umbenennen und löschen.
- Neue Profile als **Tagesplan** (zeitgesteuert) oder **Dauerlicht** anlegen.
- „Aus“ schaltet ab, ohne die gespeicherten Profile zu verändern.
- Lichtbeginn als Uhrzeit, Gesamtdauer in **30-Minuten-Schritten**.
- Getrennte Dauer für Sonnenaufgang und Sonnenuntergang.
- Rot, Grün, Blau und Gesamthelligkeit, jeweils 0–100 %.
- Tagesverlauf als Diagramm; breite Ansicht nebeneinander, schmale Ansicht gestapelt.
- Anzeige des letzten erfolgreich gesendeten RGB-Befehls und seines Zeitpunkts.
- Gespeicherte Einstellungen, Wiederaufnahme nach Home-Assistant-Neustart und
  automatische Wiederholungen nach Bluetooth-Fehlern.
- Mehrere Lampen mit getrennten Einstellungen.

## Voraussetzungen und Modelle

- Home Assistant ab **2025.12.1**, einschließlich funktionierender integrierter
  Bluetooth-Unterstützung; lokal oder über einen verbindungsfähigen HA-Bluetooth-Proxy.
- Lampe in Bluetooth-Reichweite. Die Hersteller-App während der Steuerung schließen.
- Primäres Zielmodell: **Chihiros Universal RGB Nano 30**, BLE-Namen `DYUR…`.
- Erkannte andere reine RGB-Profile des enthaltenen Treibers sind technisch
  auswählbar, gelten hier aber als **nicht hardwaregeprüft**.
- Geräte mit separatem Weißkanal, reine Weißlampen und andere Chihiros-Geräte
  werden in dieser Version nicht angeboten.

Home Assistant berechnet den Verlauf. Es muss eingeschaltet bleiben. Diese
Version schreibt **keinen autonomen Tagesplan in den Lampenspeicher**. Bei einem
HA-Ausfall kann die Lampe den letzten Helligkeitswert behalten. Ein Wiedereinschalten
nach Stromausfall wird beim nächsten erfolgreichen Kontakt korrigiert; während
unveränderter Phasen erfolgt spätestens alle fünf Minuten ein erneuter Befehl.
Die Uhrzeit wird vom Treiber bei jeder neuen Bluetooth-Verbindung synchronisiert.

## Installation aus dem Downloadpaket

1. ZIP entpacken und den gesamten Ordner `custom_components/chihiros_daylight`
   nach `/config/custom_components/chihiros_daylight` kopieren. Der enthaltene
   Ordner `vendor` und das Unterverzeichnis `frontend` gehören dazu.
2. Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach
   **Chihiros Tageslicht** suchen. Lampe auswählen und bestätigen.
4. Die Integration beginnt mit **deaktivierter Tagessteuerung**. Zuerst die
   gewünschte Uhrzeit, Farben und Dauer einstellen, dann aktivieren.

Es ist keine zusätzliche Chihiros-Installation nötig. Standard-Python-Abhängigkeiten
installiert Home Assistant automatisch; dafür wird bei der Ersteinrichtung
Internetzugang benötigt. Der laufende Betrieb nutzt keine Cloud.

## Installation direkt aus GitHub über den Marketplace

Der blaue Knopf oben öffnet dieses Projekt im Marketplace deiner eigenen
Home-Assistant-Instanz (ab Home Assistant 2026.11). Beim ersten Aufruf gegebenenfalls
die Adresse deiner Instanz auswählen. Ist das Projekt dort noch unbekannt,
das Hinzufügen als benutzerdefiniertes Repository bestätigen und anschließend
**Installieren** wählen. Falls nötig die Vorabversion in der Versionsauswahl
einblenden. Danach **Chihiros Tageslicht** einrichten und die Lampe auswählen.

Für ältere Installationen mit HACS gibt es den
[kompatiblen HACS-Link](https://my.home-assistant.io/redirect/hacs_repository/?owner=vento909works&repository=chihiros-tageslicht&category=integration).

Ein Klick bringt dich zur Installation; Bestätigungen und Lampenauswahl bleiben
in Home Assistant. Die zusätzliche manuelle Dateikopie entfällt. Die Bedienkarte
ist enthalten und wird anschließend wie unten beschrieben einmalig als Ressource
und Dashboardkarte hinzugefügt.

Quelle für diesen Installationsweg: [Home Assistant – My-Link für eigene Repositories](https://contributors.home-assistant.io/marketplace/guides/catalog/#the-link-to-your-repository).

## Bedienkarte hinzufügen

Die Karte wird mit der Integration geliefert. Einmalig als Dashboard-Ressource
eintragen, wenn sie nicht bereits eingetragen ist:

1. Im Profil den **erweiterten Modus** einschalten, falls die Ressourcenverwaltung
   sonst nicht sichtbar ist.
2. Unter **Einstellungen → Dashboards → Ressourcen** eine JavaScript-Modul-Ressource
   hinzufügen:

   ```text
   /chihiros_daylight/chihiros-daylight-card.js?v=0.1.0-beta.3
   ```

3. Dashboard neu laden, bearbeiten und **Chihiros Tageslicht** als Karte auswählen.
   Den von der Integration erzeugten Statussensor auswählen. Alternativ eine
   manuelle Karte hinzufügen:

   ```yaml
   type: custom:chihiros-daylight-card
   entity: sensor.DEIN_TAGESLICHT_STATUS
   title: Chihiros · RGB Nano 30
   ```

Die tatsächliche Sensor-ID steht auf der Geräteseite. Sie wird nicht aus einem
Lampennamen erraten. Die Karte findet alle weiteren zugehörigen Entitäten selbst.
Es sind weder button-card noch andere zusätzliche Karten erforderlich.

## Bedienung

- **Tagessteuerung aktiv** übergibt die Lampe an diese Integration. Deaktivieren
  beendet die Steuerung und gibt die Verbindung frei; es schaltet die Lampe nicht
  aus. Zum Ausschalten bei aktiver Steuerung die Betriebsart **Aus** wählen.
- **Mein Tagesplan** verwendet den gespeicherten Tagesverlauf.
- **Vollgas** ist ein separates Dauerlicht-Profil. Beide Profile können unabhängig geändert werden.
- **+ Neues Profil** legt ein Profil aus den aktuellen Werten an. Stift und Löschsymbol stehen neben jedem Profil im Menü. Löschen des aktiven Profils schaltet aus.
- **Lichtdauer gesamt** umfasst Sonnenaufgang und Sonnenuntergang. Beispiel:
  Beginn 15:00, Dauer 7 h, je 30 min Dimmen: Tageslicht von 15:30 bis 21:30,
  anschließend Sonnenuntergang bis 22:00.
- Jede Dimmphase wird auf maximal die halbe Gesamtdauer begrenzt. Der Tagesverlauf
  kann über Mitternacht gehen. Maßgeblich ist die lokale Home-Assistant-Zeitzone.
- **Aktuell an die Lampe gesendet** ist der letzte ohne Treiberfehler übertragene
  Befehl, keine Messung der tatsächlichen Lichtabgabe. Nach Neustart bleibt diese
  Anzeige leer, bis ein neuer Befehl erfolgreich gesendet wurde.

## Umstieg von der bisherigen YAML-Lösung

Siehe [Migration](docs/MIGRATION.md). Die neue Integration verändert weder eine
bestehende Dashboardansicht noch vorhandene Helfer automatisch. Ein paralleler
Betrieb zweier Steuerungen derselben Lampe ist zu vermeiden. Die Einrichtung
prüft eine noch aktive ältere `chihiros`-Integration und fordert deren Deaktivierung.

## Verteilung und Updates

Die [Aufnahme in den HACS-/Marketplace-Katalog ist beantragt](https://github.com/hacs/default/pull/16509).
Bis zur Freigabe lässt sich das Projekt über den Installationsknopf oben als
benutzerdefiniertes Repository hinzufügen. Freiwillige Tester können Ergebnisse
anhand der [Testanleitung](docs/BETA_TESTING.md) melden.

Dieses Repository ist für die Verteilung als ZIP und als benutzerdefiniertes
Integrations-Repository vorbereitet. Das ist **keine Zusage einer Aufnahme in den
offiziellen Marketplace-Katalog**. Für eine öffentliche Katalogaufnahme gelten
die jeweiligen Prüf- und Veröffentlichungsanforderungen.

Beim manuellen Update den Integrationsordner durch die neue Version ersetzen,
Home Assistant neu starten und die Versionsnummer in der Karten-Ressourcen-URL
ändern. Einstellungen liegen getrennt im Home-Assistant-Speicher und bleiben
beim bloßen Austausch der Dateien erhalten. Entfernen der Integration löscht
ihre gespeicherten Einstellungen.

## Entwicklung und Prüfung

```bash
python -m pip install -r requirements-test.txt
python scripts/build_metadata.py
python -m unittest discover -s tests -v
node --check custom_components/chihiros_daylight/frontend/chihiros-daylight-card.js
python scripts/build_release.py
```

Tests prüfen Kurven, Halbstundenschritte, Wiederherstellung, Fehlerbehandlung,
Befehlsbündelung sowie den echten mitgelieferten BLE-Encoder mit simuliertem
Transport. Details und verbleibende Abnahme: [Testbericht](docs/TESTING.md).

## Lizenz und Herkunft

MIT. Der Bluetooth-Treiber von **TheMicDiet/chihiros-led-control** ist mit seiner
MIT-Lizenz enthalten. Siehe [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
Inoffizielles Community-Projekt, kein Produkt des Herstellers Chihiros.
