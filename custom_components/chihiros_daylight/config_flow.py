"""Direct Bluetooth setup; no external Chihiros integration required."""

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.components import bluetooth

from .ble import supported_profile
from .const import CONF_ADDRESS, DOMAIN


class DaylightConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    def __init__(self):
        self._devices = {}
        self._selected = None

    async def async_step_bluetooth(self, discovery_info):
        if supported_profile(discovery_info.name) is None:
            return self.async_abort(reason="not_supported")
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self._selected = discovery_info
        return await self.async_step_confirm()

    async def async_step_user(self, user_input=None):
        self._devices = {
            info.address: info for info in bluetooth.async_discovered_service_info(self.hass, connectable=True)
            if supported_profile(info.name) is not None
        }
        if user_input is not None and user_input[CONF_ADDRESS] in self._devices:
            self._selected = self._devices[user_input[CONF_ADDRESS]]
            await self.async_set_unique_id(self._selected.address)
            self._abort_if_unique_id_configured()
            return await self.async_step_confirm()
        if not self._devices:
            return self.async_abort(reason="no_devices")
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required(CONF_ADDRESS): vol.In({addr: f"{info.name} ({addr})" for addr, info in self._devices.items()})
        }))

    async def async_step_confirm(self, user_input=None):
        info = self._selected
        if any(entry.data.get(CONF_ADDRESS, "").upper() == info.address.upper() and entry.disabled_by is None
               for entry in self.hass.config_entries.async_entries("chihiros")):
            return self.async_abort(reason="other_controller")
        if user_input is not None:
            return self.async_create_entry(title=user_input["name"].strip() or info.name,
                                           data={CONF_ADDRESS: info.address, "device_name": info.name})
        return self.async_show_form(step_id="confirm", data_schema=vol.Schema({
            vol.Required("name", default="Chihiros Tageslicht"): str
        }), description_placeholders={"name": info.name})
