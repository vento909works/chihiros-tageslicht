"""Persistent scheduler with a directly owned Bluetooth connection."""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
from time import monotonic

from homeassistant.const import EVENT_HOMEASSISTANT_STARTED
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import CONF_ADDRESS, DOMAIN
from .ble import BluetoothLamp
from .schedule import calculate, restored_settings, validate

_LOGGER = logging.getLogger(__name__)


class DaylightController:
    """One controller per lamp; serialize Bluetooth writes and coalesce changes."""

    def __init__(self, hass, entry, backend=None):
        self.hass = hass
        self.entry = entry
        self.backend = backend or BluetoothLamp(hass, entry.data[CONF_ADDRESS], entry.data["device_name"])
        self.store = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self.settings = restored_settings(None)
        self.entities = {}
        self.listeners = set()
        self.sent_rgb = None
        self.last_sent = None
        self.last_error = None
        self._last_signature = None
        self._last_write = 0.0
        self._task = None
        self._pending = False
        self._force = False
        self._stopping = False
        self._unsubs = []

    async def async_load(self):
        self.settings = restored_settings(await self.store.async_load())

    @property
    def output(self):
        now = dt_util.now()
        return calculate(self.settings, now.hour * 60 + now.minute)

    @callback
    def notify(self):
        for listener in tuple(self.listeners):
            listener()

    @callback
    def subscribe(self, listener):
        self.listeners.add(listener)
        return lambda: self.listeners.discard(listener)

    @callback
    def set_value(self, key, value):
        self.settings[key] = validate(key, value)
        self.store.async_delay_save(lambda: dict(self.settings), 1)
        self.notify()
        self.request(force=True)

    async def async_start(self):
        self._unsubs.append(async_track_time_interval(self.hass, self._tick, timedelta(minutes=1)))
        self._unsubs.append(bluetooth_subscribe(self.hass, self.entry.data[CONF_ADDRESS], self._advertised))
        from homeassistant.components import bluetooth
        self._unsubs.append(bluetooth.async_track_unavailable(
            self.hass, self._unavailable, self.entry.data[CONF_ADDRESS], connectable=True
        ))
        if self.hass.is_running:
            self.request(force=True)
        else:
            self._unsubs.append(self.hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, self._started))

    @callback
    def _started(self, _event):
        self.request(force=True)

    @callback
    def _tick(self, _now):
        self.notify()
        self.request()

    @callback
    def _advertised(self, _info, _change):
        # An advertisement following an error can signal return after power loss.
        if self.last_error:
            self.request(force=True)

    @callback
    def _unavailable(self, _info):
        self.last_error = "target_unavailable"
        self.notify()

    @callback
    def request(self, force=False):
        if self._stopping:
            return
        self._pending = True
        self._force |= force
        if self._task is None or self._task.done():
            self._task = self.entry.async_create_background_task(self.hass, self._worker(), "Chihiros daylight writer")

    async def _worker(self):
        while self._pending and not self._stopping:
            await asyncio.sleep(0.35)
            force, self._force = self._force, False
            self._pending = False
            await self.async_apply(force)

    async def async_apply(self, force=False):
        """Apply a snapshot. Failure never updates the last-success display."""
        if not self.settings["enabled"]:
            await self.backend.disconnect()
            return
        if not self.backend.available:
            self.last_error = "target_unavailable"
            self.notify()
            return
        output = self.output
        signature = (output.rgb, max(output.rgb) > 0)
        if not force and signature == self._last_signature and monotonic() - self._last_write < 300:
            return
        try:
            async with asyncio.timeout(45):
                if not self.settings["enabled"] or self._stopping:
                    return
                sent_rgb = await self.backend.write(output.rgb)
        except Exception as err:  # Retry next tick; preserve last successful command.
            self.last_error = "command_failed"
            _LOGGER.warning("Chihiros daylight Bluetooth command failed: %s", err)
        else:
            self._last_signature = signature
            self._last_write = monotonic()
            self.sent_rgb = tuple(sent_rgb) if sent_rgb is not None else output.rgb
            self.last_sent = dt_util.utcnow().isoformat()
            self.last_error = None
        self.notify()

    async def async_stop(self):
        self._stopping = True
        for unsub in self._unsubs:
            unsub()
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        await self.store.async_save(dict(self.settings))
        await self.backend.disconnect()

    async def async_remove(self):
        await self.store.async_remove()


def bluetooth_subscribe(hass, address, listener):
    from homeassistant.components import bluetooth
    return bluetooth.async_register_callback(hass, listener, {"address": address}, bluetooth.BluetoothScanningMode.PASSIVE)
