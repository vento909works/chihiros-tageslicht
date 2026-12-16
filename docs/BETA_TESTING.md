# Beta testen / Beta testing

Die neue Integration benötigt Rückmeldungen von echten Home-Assistant-Systemen.
Die bisherigen automatisierten Tests ersetzen keine Hardware-Abnahme.

The new integration needs testing on real Home Assistant systems. Automated
tests do not establish hardware compatibility. English installation instructions
are in [README.en.md](../README.en.md).

## Vorbereiten / Prepare

- Vollständiges HA-Backup erstellen; Datei und Verschlüsselungsschlüssel außerhalb
  des HA-Geräts aufbewahren. Create a full backup and keep its file and encryption
  key outside the Home Assistant device.
- Bestehende Steuerung und Einstellungen erhalten. Keep the existing controller
  and record its settings; disable it for testing instead of deleting it.
- Nur eine Bluetooth-Steuerung pro Lampe aktivieren; Hersteller-App schließen.
  Run one controller per lamp and close the manufacturer's app.
- In einem beaufsichtigten Zeitfenster mit niedriger Helligkeit testen. Test
  while present, with low brightness and without disrupting the aquarium cycle.

## Prüfen / Check

1. Installation und HA-Neustart ohne Integrationsfehler / Installation and restart.
2. Lampe im Einrichtungsdialog auswählen; Entitäten und Karte vorhanden / Setup,
   entities and card appear.
3. Bei deaktivierter Tagessteuerung keine Lampenbefehle / Disabled control sends
   no light commands.
4. Manuell mit z. B. R/G/B je 5 %, dann Aus / Low manual RGB, then Off.
5. Automatik: Beginn, Gesamtdauer und beide Dimmphasen nachvollziehen / Confirm
   start, total duration and both fades.
6. Dauer um einen halben Stundenwert erhöhen und zurückstellen; Handy bedienen /
   Change duration by 30 minutes and back; check touch controls and scrolling.
7. HA neu starten: gespeicherte Einstellungen und aktiven Steuerungszustand prüfen /
   Restart and confirm persisted settings and enabled state.
8. Wenn im eigenen Aufbau vertretbar: Lampe kurz vom Strom trennen und Wiederkehr
   beobachten. Bis zu fünf Minuten für die regelmäßige erneute Übertragung lassen /
   If appropriate, briefly power-cycle the lamp and observe recovery, allowing up
   to five minutes for a periodic refresh.
9. Bei einem Verbindungsfehler keine falsche Erfolgsmeldung; nach Wiederkehr
   erneut senden / No false success on connection failure; retry after recovery.

Bei Problemen deaktivieren und zur alten Steuerung zurückkehren, siehe
[Migration](MIGRATION.md). If a problem occurs, disable the new controller and
return to the previous one; see the English README for rollback instructions.

## Ergebnis melden / Report results

[Testbericht oder Fehler auf GitHub melden](https://github.com/vento909works/chihiros-tageslicht/issues/new/choose).
Include:

- Lampenmodell / Lamp model (no MAC address needed).
- Home-Assistant- und Integrationsversion / Versions.
- Bluetooth lokal oder Proxy / Local Bluetooth or proxy.
- Bestandene und fehlgeschlagene Schritte / Passed and failed steps.
- Erwartetes und beobachtetes Verhalten / Expected and observed behaviour.

Keine Tokens, Schlüssel, vollständigen Backups, privaten Adressen oder
ungeprüften Diagnosedateien hochladen. Do not upload credentials, backup keys,
full backups, private addresses or unreviewed diagnostic files.
