"""Explicit ownership of the physical lamp."""

from homeassistant.components.switch import SwitchEntity
from .entity import DaylightEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DaylightEnabled(entry.runtime_data, "enabled")])


class DaylightEnabled(DaylightEntity, SwitchEntity):
    _attr_icon = "mdi:calendar-clock"

    @property
    def is_on(self):
        return self.controller.settings["enabled"]

    async def async_turn_on(self, **kwargs):
        self.controller.set_value("enabled", True)

    async def async_turn_off(self, **kwargs):
        # Release ownership; deliberately do not change the physical lamp.
        self.controller.set_value("enabled", False)
