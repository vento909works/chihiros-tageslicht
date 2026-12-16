"""Operating mode."""

from homeassistant.components.select import SelectEntity
from .const import MODES
from .entity import DaylightEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DaylightMode(entry.runtime_data, "mode")])


class DaylightMode(DaylightEntity, SelectEntity):
    _attr_options = MODES
    _attr_icon = "mdi:theme-light-dark"

    @property
    def current_option(self):
        return self.controller.settings["mode"]

    async def async_select_option(self, option):
        self.controller.set_value("mode", option)
