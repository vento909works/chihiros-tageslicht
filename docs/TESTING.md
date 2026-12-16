# Testbericht 0.1.0-beta.1

Stand: 16. Dezember 2026.

## Lokal ausgeführte Prüfungen

- Python-Module einschließlich des mitgelieferten Treibers erfolgreich kompiliert.
- JavaScript-Syntaxprüfung mit Node.js erfolgreich.
- 28 automatisierte Tests erfolgreich: Tagesgrenzen, Mitternacht, Dimmphasen ohne
  Dauer und überlange Dimmphasen, Farb-/Helligkeitsberechnung, Eingabeprüfung,
  Halbstundenschritte, Wiederherstellung gespeicherter Werte, Befehlsbündelung,
  Deaktivierung und Bluetooth-Fehlerbehandlung.
- Der echte mitgelieferte Treiber wurde mit einem aufzeichnenden Transport
  ausgeführt: Uhrzeitpaket bei Wiederverbindung, manuelle RGB-Befehle für alle
  Kanäle, Nullwerte beim Ausschalten und gültige Prüfsummen.
- Die Karte wurde in einer lokalen Browser-Testseite mit simulierten
  Home-Assistant-Zuständen geprüft. 7 h → 7 h 30 min → 7 h funktionierte.
  Mobile Ansicht 390 × 844 ohne horizontales Überlaufen. Desktopansicht
  1280 × 900 mit zweispaltiger Anordnung. Unbeteiligte Zustandsänderungen
  behalten die Bedienoberfläche bei.

Die Python-Tests liefen unter Python 3.12.16; die deklarierte HA-Zielversion
verwendet ihre eigene Python-Laufzeit. Home-Assistant-Speicher, Timer und
Konfigurationseinträge wurden in den Komponententests simuliert. Es wurde
**kein vollständiger Home-Assistant-Start dieser neuen Integration** behauptet.

## Vor stabiler Veröffentlichung noch erforderlich

- Installation des fertigen ZIP in einer Home-Assistant-Testinstanz.
- Konfigurationsdialog und Erzeugung sämtlicher Entitäten prüfen.
- Echte Nano 30 verbinden: niedrige RGB-Werte, Manuell, Automatik und Aus testen.
- Stromunterbrechung der Lampe und anschließende Wiederaufnahme prüfen.
- Neustart von HA: aktivierte Steuerung und Einstellungen wiederherstellen.
- Bluetooth außerhalb der Reichweite: keine falsche Erfolgsmeldung, später Wiederholung.
- Tagesplan mit Beginn vor Mitternacht und Ende am Folgetag testen.
- Einstellungen am echten Android-/iOS-Gerät bedienen.

Andere RGB-Lampen und Bluetooth-Proxys benötigen eigene Hardwaretests. Ein
vorhandenes Profil im eingebauten Treiber bedeutet keine Hardwarefreigabe durch
dieses neue Projekt.

## Reproduzieren

```bash
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
python -m compileall -q custom_components
node --check custom_components/chihiros_daylight/frontend/chihiros-daylight-card.js
```

Die GitHub-Workflowdatei führt diese Tests unter Linux aus und erstellt beide
ZIP-Pakete als Workflow-Artefakt. Eine grüne lokale Prüfung ersetzt keinen
erfolgreichen GitHub-Lauf. Vor dem ersten Push ist dort noch kein Lauf vorhanden.

## Ergänzung 0.1.0-beta.2

Die 28 automatisierten Tests bestehen weiterhin mit bleak 3.1.0 und
bleak-retry-connector 4.7.1. HACS und hassfest sind als getrennte Jobs im Workflow
`Marketplace validation` eingerichtet. Die Ergebnisse sind in GitHub Actions
öffentlich einsehbar. Der oben beschriebene offene HA-/Hardware-Teststand gilt
weiterhin; die laufende YAML-Steuerung des Besitzers wurde nicht ersetzt.
