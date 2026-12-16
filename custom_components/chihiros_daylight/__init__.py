"""Chihiros Tageslicht: schedules and controls for an existing RGB light."""

from pathlib import Path

from homeassistant.components.http import StaticPathConfig
from homeassistant.helpers.typing import ConfigType
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, PLATFORMS
from .controller import DaylightController

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


async def async_setup(hass, config: ConfigType) -> bool:
    """Serve the self-contained card once. Add its module as a dashboard resource."""
    await hass.http.async_register_static_paths([
        StaticPathConfig("/chihiros_daylight/chihiros-daylight-card.js",
                         str(Path(__file__).parent / "frontend" / "chihiros-daylight-card.js"), False)
    ])
    return True


async def async_setup_entry(hass, entry) -> bool:
    from homeassistant.exceptions import ConfigEntryError
    from .const import CONF_ADDRESS
    if any(other.data.get(CONF_ADDRESS, "").upper() == entry.data[CONF_ADDRESS].upper()
           and other.disabled_by is None for other in hass.config_entries.async_entries("chihiros")):
        raise ConfigEntryError("Disable the previous Chihiros integration for this lamp before starting Chihiros Tageslicht")
    controller = DaylightController(hass, entry)
    await controller.async_load()
    entry.runtime_data = controller
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await controller.async_start()
    return True


async def async_unload_entry(hass, entry) -> bool:
    controller = entry.runtime_data
    if await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await controller.async_stop()
        return True
    return False


async def async_remove_entry(hass, entry):
    """Remove only this integration's persisted settings."""
    from homeassistant.helpers.storage import Store
    await Store(hass, 1, f"{DOMAIN}.{entry.entry_id}").async_remove()
