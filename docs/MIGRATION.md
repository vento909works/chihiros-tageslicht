# Migration aus der bisherigen YAML-Steuerung

Die bestehende Aquariumsteuerung kann bis zum bewussten Umstieg weiterlaufen.
Die neue Integration ersetzt sie nicht automatisch.

1. Home-Assistant-Backup anlegen und die bisherigen Einstellungen notieren:
   Lichtbeginn, Gesamtdauer, beide Dimmphasen, RGB, Gesamthelligkeit und Betriebsart.
2. Neue Integration installieren und Home Assistant neu starten. Noch nicht die
   neue Tagessteuerung aktivieren.
3. Alte Automation **Chihiros – Tagessteuerung und Wiederanlauf** deaktivieren.
   Die ältere Automation zur nativen Wiederherstellung ebenfalls deaktiviert lassen.
4. Auf der Integrationsseite den bisherigen Chihiros-Geräteeintrag für diese Lampe
   **deaktivieren**, damit dessen Bluetooth-Client nicht weiter verbunden bleibt.
   Er muss nicht gelöscht werden. Andere Lampeneinträge können weiterlaufen.
5. **Chihiros Tageslicht** hinzufügen und dieselbe physische Lampe auswählen.
6. Die notierten Werte in den neuen Entitäten eintragen und die neue Karte
   zunächst zusätzlich ins Dashboard setzen.
7. Tagessteuerung aktivieren. Tagsüber einen manuellen kleinen RGB-Wert testen,
   danach wieder auf Automatik stellen. Aus, Neustart und Stromwiederkehr testen.
8. Erst nach erfolgreicher Abnahme die alte Dashboardkarte entfernen. Alte
   Helfer/YAML-Datei zunächst als Rückfallmöglichkeit aufbewahren.

Eine bisherige Dauer von z. B. 7,25 h muss bewusst auf 7 oder 7,5 h gesetzt werden.
Die neue Integration importiert keine alten Werte und rundet keine vorhandenen
Laufzeitwerte heimlich um.

## Rückkehr zur alten Lösung

Neue Tagessteuerung deaktivieren, den neuen Integrationseintrag deaktivieren,
dann den alten Chihiros-Eintrag wieder aktivieren. Anschließend die alte
Tagessteuerungsautomation einschalten. Niemals beide gleichzeitig aktivieren.

Die neue Integration schreibt keine nativen automatischen Lampenzeitpläne.
Manuelle RGB-Befehle schalten den Lampencontroller in den manuellen Modus.
