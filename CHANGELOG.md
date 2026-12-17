# Änderungen

## 0.1.0-beta.3 — 2026-12-17

- Betriebsart-Menü auf Aus und unabhängige Profile vereinfacht; keine doppelten Automatik-/Manuell-Einträge.
- Mein Tagesplan und Vollgas als Ausgangsprofile; bis zu 20 eigene Profile.
- Anlegen, Umbenennen und Löschen direkt im Menü; Tagesplan oder Dauerlicht beim Anlegen.
- Regleränderungen werden atomar im aktiven Profil gespeichert. Aus überschreibt kein Profil.
- Persistente Profile und aktive Auswahl, Migration bestehender Einstellungen und weitere Komponententests.
- 31 automatisierte Tests bestanden; Hardwaretest der neuen eigenständigen Version noch offen.

## 0.1.0-beta.2 — 2026-12-16

- HACS- und hassfest-Prüfungen als GitHub Actions ergänzt.
- Eigenes Projekticon ohne Herstellerlogos.
- UI-Konfigurationsschema ausdrücklich deklariert.
- Bluetooth-Abhängigkeit folgt den Home-Assistant-Aktualisierungen.
- Lizenzhinweise auch direkt im installierten Integrationsordner.
- 28 Tests mit bleak 3.1.0 und bleak-retry-connector 4.7.1 bestanden.

Erste Praxistests unter HA OS 2026.11.3 mit der Nano 30 am 16. Dezember 2026
bestanden; Stromausfall-, Reichweiten- und Langzeittests bleiben offen.
Siehe `docs/TESTING.md`.

## 0.1.0-beta.1 — 2026-12-16

- Eigenständige Bluetooth-Integration mit eingebautem MIT-Treiber.
- UI-Einrichtung, persistente Einstellungen und getrennte Steuerung pro Lampe.
- RGB-Tagesverlauf mit Lichtbeginn, halbstündiger Gesamtdauer und Dimmphasen.
- Automatik, Manuell, Aus und ausdrückliche Aktivierung der Tagessteuerung.
- Eigenständige responsive Karte ohne weitere Karten-Erweiterungen.
- Letzte erfolgreiche Übertragung mit Zeitstempel und Fehleranzeige.
- Installations-/Quellpaket, Lizenzhinweise, Migration und automatisierte Tests.

Vorabversion: vollständige HA-/Hardware-Abnahme steht aus. Die ursprünglich
genutzte YAML-Lösung und die neue Integration sind unterschiedliche Implementierungen.
