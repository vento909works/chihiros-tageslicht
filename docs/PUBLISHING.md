# Veröffentlichung und Katalog

Repository: https://github.com/vento909works/chihiros-tageslicht

Für jede Veröffentlichung:

1. `Tests and download packages` sowie `Marketplace validation` ausführen.
2. HACS und hassfest müssen ohne deaktivierte Prüfungen bestehen.
3. Erst danach das GitHub-Release veröffentlichen und Installations-ZIP,
   Quell-ZIP sowie die passenden SHA256-Prüfsummen anhängen.
4. Den Teststand aus `TESTING.md` im Release ehrlich benennen. Eine erfolgreiche
   Katalogprüfung ist keine Abnahme an echter Hardware.

Die Katalogaufnahme erfolgt per Pull Request an `hacs/default`, Datei
`integration`, mit einem alphabetisch einsortierten Repositorynamen.
Die Vorlage benötigt Links zum Release und zu den bestandenen HACS-/hassfest-
Läufen. Eine Einreichung bedeutet noch keine Aufnahme; die Prüfung durch das
HACS-Team kann Monate dauern. Bis dahin funktioniert der Repository-Link im README.

Anleitung: https://contributors.home-assistant.io/marketplace/guides/catalog/
