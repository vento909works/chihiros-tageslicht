"""Persisted RGB percentages and timings."""

from homeassistant.components.number import NumberEntity, NumberMode
from .const import NUMBERS
from .entity import DaylightEntity


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities(DaylightNumber(entry.runtime_data, key) for key in NUMBERS)


class DaylightNumber(DaylightEntity, NumberEntity):
    _attr_mode = NumberMode.BOX

    def __init__(self, controller, key):
        super().__init__(controller, key)
        low, high, step, unit, icon = NUMBERS[key]
        self._attr_native_min_value = low
        self._attr_native_max_value = high
        self._attr_native_step = step
        self._attr_native_unit_of_measurement = unit
        self._attr_icon = icon

    @property
    def native_value(self):
        return self.controller.settings[self.key]

    async def async_set_native_value(self, value):
        self.controller.set_value(self.key, value)
