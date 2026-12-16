"""Generate matching German/English integration translations."""

import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
COMPONENT=ROOT/"custom_components"/"chihiros_daylight"
names_de={"duration":"Lichtdauer gesamt","sunrise":"Sonnenaufgang","sunset":"Sonnenuntergang","red":"Rot","green":"Grün","blue":"Blau","brightness":"Gesamthelligkeit"}
names_en={"duration":"Total light duration","sunrise":"Sunrise","sunset":"Sunset","red":"Red","green":"Green","blue":"Blue","brightness":"Master brightness"}

for language,names in (("de",names_de),("en",names_en)):
    de=language=="de"
    data={
        "title":"Chihiros Tageslicht",
        "config":{
            "step":{
                "user":{"title":"Chihiros-Lampe auswählen" if de else "Select Chihiros lamp","data":{"address":"Bluetooth-Lampe" if de else "Bluetooth lamp"}},
                "confirm":{"title":"Chihiros Tageslicht","description":"{name}: Bluetooth-Treiber, Tagessteuerung und Bedienkarte sind enthalten. Die Steuerung startet deaktiviert." if de else "{name}: Bluetooth driver, daily scheduler and card are included. Control starts disabled.","data":{"name":"Name"}},
            },
            "abort":{
                "already_configured":"Diese Lampe ist bereits eingerichtet." if de else "This lamp is already configured.",
                "no_devices":"Keine unterstützte RGB-Lampe gefunden. Bluetooth in Home Assistant aktivieren, Lampe mit Strom versorgen und die Hersteller-App schließen. Danach erneut versuchen." if de else "No supported RGB lamp found. Enable Home Assistant Bluetooth, power the lamp and close the manufacturer's app, then retry.",
                "not_supported":"Dieses Modell wird von dieser Version nicht unterstützt." if de else "This model is not supported by this version.",
                "other_controller":"Für diese Lampe ist die bisherige Chihiros-Integration aktiv. Zuerst deren Geräteeintrag deaktivieren, damit nur eine Integration Bluetooth steuert." if de else "The previous Chihiros integration is active for this lamp. Disable its device entry first so that only one integration controls Bluetooth.",
            },
        },
        "entity":{
            "number":{key:{"name":name} for key,name in names.items()},
            "select":{"mode":{"name":"Betriebsart" if de else "Operating mode","state":{"off":"Aus" if de else "Off","automatic":"Automatik" if de else "Automatic","manual":"Manuell" if de else "Manual"}}},
            "time":{"start":{"name":"Lichtbeginn" if de else "Light start"}},
            "switch":{"enabled":{"name":"Tagessteuerung aktiv" if de else "Daily control enabled"}},
            "sensor":{"status":{"name":"Status"}},
        },
    }
    target=COMPONENT/"translations"/f"{language}.json"
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    if language=="en":(COMPONENT/"strings.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
