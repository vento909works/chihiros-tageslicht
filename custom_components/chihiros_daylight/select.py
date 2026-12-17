"""Operating mode."""

from homeassistant.components.select import SelectEntity
from .entity import DaylightEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([DaylightMode(entry.runtime_data, "mode")])


class DaylightMode(DaylightEntity, SelectEntity):
    _attr_icon = "mdi:theme-light-dark"

    @property
    def options(self):
        return ['off'] + ['profile:' + name for name in self.controller.profiles]

    @property
    def current_option(self):
        name = self.controller.active_profile
        return 'profile:' + name if name else 'off'

    async def async_select_option(self, option):
        if option == 'off':
            self.controller.set_value('mode', 'off')
        elif option.startswith('profile:'):
            self.controller.select_profile(option[8:])
        else:
            raise ValueError('Select Off or a saved profile')
