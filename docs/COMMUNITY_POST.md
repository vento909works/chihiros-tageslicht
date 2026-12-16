# Vorlage: Projektvorstellung und Testersuche

Noch nicht in externen Communities veröffentlicht. Beim Einstellen die Regeln
und den passenden Projektbereich der jeweiligen Community beachten.

## Deutsch

**Titel:** Chihiros-RGB-Lampen mit Home Assistant steuern – Tester gesucht

Ich entwickle Chihiros Tageslicht, eine kostenlose und quelloffene Integration
für RGB-Aquarienlampen. Sie bündelt Bluetooth-Treiber und eine responsive
Bedienkarte in einem Projekt; eine zweite Chihiros-Integration wird nicht benötigt.

Einstellbar sind Lichtbeginn, Gesamtdauer in halben Stunden, Sonnenaufgang,
Sonnenuntergang, RGB und Gesamthelligkeit. Es gibt Automatik, Manuell und Aus
sowie eine Anzeige des zuletzt erfolgreich gesendeten Befehls.

Die neue eigenständige Integration ist eine Beta. 28 automatisierte Tests,
HACS und hassfest bestehen; erste Praxistests mit einer Nano 30 unter HA OS
2026.11.3 sind ebenfalls bestanden. Stromausfall-, Reichweiten- und Langzeittests
stehen noch aus. Ich suche freiwillige Tester, besonders
mit einer Universal RGB Nano 30. Andere RGB-Profile sind nicht hardwaregeprüft.
Home Assistant muss für den Tagesplan laufen; es wird kein autonomer Plan in
der Lampe gespeichert.

Projekt, Screenshot und Installationsknopf:
https://github.com/vento909works/chihiros-tageslicht

Testanleitung:
https://github.com/vento909works/chihiros-tageslicht/blob/main/docs/BETA_TESTING.md

Bitte vor dem Test ein vollständiges Backup erstellen und die bisherige
Steuerung behalten. Ergebnisse und Probleme lassen sich über die GitHub-
Vorlagen melden. Die Katalogaufnahme ist beantragt; bis zur Freigabe lässt
sich das Projekt als benutzerdefiniertes Repository hinzufügen.

Das Projekt ist unabhängig und steht in keiner offiziellen Verbindung zu
Chihiros, Home Assistant oder der Open Home Foundation. MIT-Lizenz;
Lizenzhinweise zum enthaltenen Treiber liegen bei.

## English

**Title:** Chihiros RGB aquarium lights in Home Assistant – beta testers wanted

Chihiros Tageslicht is a free, open-source Home Assistant integration bundling
a Bluetooth driver and responsive dashboard card. No separate Chihiros
integration or additional card package is required.

It provides start time, half-hour lighting duration steps, sunrise/sunset,
RGB and overall brightness, automatic/manual/off modes and the last
successfully transmitted command.

This new standalone integration is a beta. Its 28 automated tests, HACS and
hassfest checks pass. Initial real-system Nano 30 tests on HA OS 2026.11.3
also passed; lamp power-loss, range-loss and long-term tests remain open.
I am looking for voluntary testers, particularly
with a Universal RGB Nano 30. Other recognised RGB profiles are unverified.
Home Assistant must remain running; no autonomous lamp schedule is uploaded.

Project, screenshot, installation and test guide:
https://github.com/vento909works/chihiros-tageslicht
https://github.com/vento909works/chihiros-tageslicht/blob/main/docs/BETA_TESTING.md

Make a full backup first and keep your previous controller for rollback.
Please report results through the GitHub issue templates. Catalog inclusion
is pending; the custom repository installation link is available now.

Unofficial community project, not affiliated with Chihiros, Home Assistant or
the Open Home Foundation. MIT licensed, with bundled driver license notices.

