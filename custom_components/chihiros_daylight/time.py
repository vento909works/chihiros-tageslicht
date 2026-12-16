"""Daily light start, shown as a regular clock field."""

from datetime import time
from homeassistant.components.time import TimeEntity
from .entity import DaylightEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DaylightTime(entry.runtime_data, "start")])


class DaylightTime(DaylightEntity, TimeEntity):
    _attr_icon = "mdi:clock-outline"

    @property
    def native_value(self):
        return time.fromisoformat(self.controller.settings["start"])

    async def async_set_value(self, value):
        self.controller.set_value("start", value.isoformat())
