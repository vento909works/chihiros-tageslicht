"""Day phase and card discovery attributes."""

from homeassistant.components.sensor import SensorEntity
from .entity import DaylightEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DaylightStatus(entry.runtime_data, "status")])


class DaylightStatus(DaylightEntity, SensorEntity):
    _attr_icon = "mdi:weather-sunset"

    @property
    def native_value(self):
        return self.controller.output.phase

    @property
    def extra_state_attributes(self):
        ctl = self.controller
        output = ctl.output
        return {
            "chihiros_daylight": True,
            "entities": dict(ctl.entities),
            "settings": dict(ctl.settings),
            "controller_id": ctl.entry.entry_id,
            "active_profile": ctl.active_profile,
            "profiles": {name: dict(profile) for name, profile in ctl.profiles.items()},
            "factor": round(output.factor * 100, 1),
            "planned_rgb": list(output.rgb),
            "sent_rgb": list(ctl.sent_rgb) if ctl.sent_rgb is not None else None,
            "last_sent": ctl.last_sent,
            "last_error": ctl.last_error,
            "bluetooth_available": ctl.backend.available,
        }
