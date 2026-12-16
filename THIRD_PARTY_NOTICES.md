# Enthaltener Bluetooth-Treiber

Dieses Projekt enthält eine unveränderte Runtime-Kopie von
[TheMicDiet/chihiros-led-control](https://github.com/TheMicDiet/chihiros-led-control).

- Autor: Michael Dietrich / TheMicDiet und Mitwirkende.
- Lizenz: MIT, Copyright (c) 2023 TheMicDiet.
- Bezugsstand: Commit `b0a4b9b6e331c74575fde529e71d1e5071c8f0ee`.
- Pfad: `custom_components/chihiros_daylight/vendor/chihiros_led_control/`.
- Vollständiger Lizenztext: `custom_components/chihiros_daylight/vendor/LICENSE.chihiros-led-control`.
- Die Kopie stammt aus dem vom Originalprojekt generierten Runtime-Verzeichnis.
- Der CLI- und Test-Harness des Originalprojekts sind nicht enthalten.

Die darüberliegende Tagessteuerung und die Bedienkarte sind eigener Code.
Es besteht keine offizielle Verbindung zum Lampenhersteller.

`bleak` wird durch Home Assistants Bluetooth-Unterstützung bereitgestellt.
`bleak-retry-connector` wird von Home Assistant anhand der manifest.json
automatisch installiert. Nutzer müssen keine zweite Chihiros-Integration und
keine weitere Dashboardkarten-Erweiterung installieren.
