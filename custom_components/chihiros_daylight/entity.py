"""Shared push-based entity implementation."""

from homeassistant.helpers.entity import DeviceInfo, Entity

from .const import DOMAIN, VERSION


class DaylightEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, controller, key):
        self.controller = controller
        self.key = key
        self._attr_unique_id = f"{controller.entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, controller.entry.entry_id)},
            name=controller.entry.title,
            manufacturer="Chihiros Tageslicht Community",
            model="RGB Tagessteuerung",
            sw_version=VERSION,
        )

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.controller.entities[self.key] = self.entity_id
        self.async_on_remove(self.controller.subscribe(self.async_write_ha_state))
        self.controller.notify()

    async def async_will_remove_from_hass(self):
        self.controller.entities.pop(self.key, None)
        await super().async_will_remove_from_hass()
