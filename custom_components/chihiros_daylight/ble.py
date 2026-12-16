"""Home Assistant Bluetooth adapter for the bundled, unmodified MIT driver."""

from homeassistant.components import bluetooth
from homeassistant.util import dt as dt_util

from .vendor.chihiros_led_control.devices.led import ChihirosDevice
from .vendor.chihiros_led_control.registry import GENERIC_RGB, detect_model


def supported_profile(name):
    """Only RGB lamps, with an explicit Nano fallback; no WRGB/CO2/heaters."""
    if name and name.startswith("DYUR"):
        return GENERIC_RGB
    model = detect_model(name)
    if not model.needs_device_type and set(model.color_channels) == {"red", "green", "blue"}:
        return model
    return None


class BluetoothLamp:
    """Refresh HA's BLE device object before each write (supports HA proxies)."""

    def __init__(self, hass, address, name):
        self.hass = hass
        self.address = address
        self.name = name
        self.model = supported_profile(name)
        self.device = None

    @property
    def available(self):
        return bluetooth.async_ble_device_from_address(self.hass, self.address, connectable=True) is not None

    async def write(self, rgb):
        ble_device = bluetooth.async_ble_device_from_address(self.hass, self.address, connectable=True)
        if ble_device is None:
            raise ConnectionError("Lamp is not reachable over Home Assistant Bluetooth")
        if self.device is None:
            self.device = ChihirosDevice(ble_device, self.model, clock=dt_util.now)
        else:
            self.device.set_ble_device_and_advertisement_data(ble_device, None)
        # HA RGB values use 0..255; the driver's API uses model-specific raw units.
        levels = {color: int(rgb[index] * self.model.spec.max_level(self.model.color_channels[color]) / 255 + 0.5)
                  for index, color in enumerate(("red", "green", "blue"))}
        await self.device.set_brightness(levels)
        return tuple(round(levels[color] / self.model.spec.max_level(self.model.color_channels[color]) * 255)
                     for color in ("red", "green", "blue"))

    async def disconnect(self):
        if self.device:
            await self.device.disconnect()
