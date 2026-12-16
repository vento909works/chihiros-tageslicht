# Veröffentlichung vorbereiten

Vorgesehener Repositoryname: `vento909works/chihiros-tageslicht`.
Solange das Repository nicht angelegt und befüllt ist, sind die entsprechenden
Links in `manifest.json` nur die vorgesehene Zieladresse.

1. Auf GitHub ein öffentliches Repository `chihiros-tageslicht` unter `Vento909`
   anlegen. Beschreibung: „Chihiros RGB daylight control for Home Assistant,
   including Bluetooth driver and responsive card“.
2. Den Inhalt dieses Projektordners in das Repository übernehmen; `dist` und
   Python-Caches werden nicht eingecheckt.
3. Den Workflow **Tests and download packages** vollständig durchlaufen lassen.
4. Die HA- und Hardware-Abnahme aus `TESTING.md` durchführen.
5. Für die Vorabversion ein Release mit Tag `v0.1.0-beta.1` anlegen und als
   **Pre-release** markieren. Installations-ZIP, Quell-ZIP und SHA256SUMS anhängen.
6. Im Release auf die noch offenen Prüfungen hinweisen. Erst nach erfolgter
   Hardware-Abnahme eine stabile Version markieren.

Für eine Marketplace-/Katalogaufnahme müssen zusätzlich die dann aktuellen
Vorgaben des Home-Assistant-Projekts erfüllt werden. Ein GitHub-Release allein
ist keine offizielle Katalogfreigabe.

Soll ein anderer Repositoryname oder Besitzer verwendet werden, die Dokumentations-
und Issue-Links in `manifest.json` sowie dieses Dokument entsprechend ändern.
