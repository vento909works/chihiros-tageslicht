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
        self.profiles = {}
        self.active_profile = None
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
        saved = await self.store.async_load()
        self.settings = restored_settings(saved)
        if isinstance(saved, dict) and isinstance(saved.get('_profiles'), dict):
            for name, profile in saved['_profiles'].items():
                try:
                    self.profiles[self._name(name)] = self._profile(profile)
                except (ValueError, TypeError, OverflowError):
                    continue
            active = saved.get('_active_profile')
            if isinstance(active, str) and active in self.profiles and self.settings['mode'] != 'off':
                self.active_profile = active
                self.settings.update(self.profiles[active])
            else:
                self.active_profile = None
                self.settings['mode'] = 'off'
        else:
            normal = self._snapshot()
            normal['mode'] = 'automatic'
            full = {**normal, 'mode': 'manual', 'red': 100.0, 'green': 100.0, 'blue': 100.0, 'brightness': 100.0}
            if self.settings['mode'] == 'manual':
                full = self._snapshot()
            self.profiles = {'Mein Tagesplan': normal, 'Vollgas': full}
            self.active_profile = {'automatic': 'Mein Tagesplan', 'manual': 'Vollgas'}.get(self.settings['mode'])

    def _snapshot(self):
        return {key: value for key, value in self.settings.items() if key != 'enabled'}

    @staticmethod
    def _name(name):
        if not isinstance(name, str) or not name.strip() or len(name.strip()) > 40:
            raise ValueError('Profile name must contain 1–40 characters')
        name = name.strip()
        if name.casefold() in {'off', 'aus'}:
            raise ValueError('This profile name is reserved')
        return name

    def _profile(self, profile):
        keys = set(self.settings) - {'enabled'}
        if not isinstance(profile, dict) or set(profile) != keys:
            raise ValueError('Incomplete profile')
        result = {key: validate(key, profile[key]) for key in keys}
        if result['mode'] not in ('automatic', 'manual'):
            raise ValueError('A profile must be automatic or manual')
        return result

    def _saved(self):
        # Extra keys are ignored by older versions: existing settings stay compatible.
        return {**self.settings, '_profiles': {n: dict(p) for n, p in self.profiles.items()},
                '_active_profile': self.active_profile}

    def _changed(self):
        self.store.async_delay_save(self._saved, 1)
        self.notify()
        self.request(force=True)

    @callback
    def select_profile(self, name):
        if name not in self.profiles:
            raise ValueError('Unknown profile')
        profile = self._profile(self.profiles[name])
        self.settings.update(profile)
        self.active_profile = name
        self._changed()

    @callback
    def save_profile(self, name, mode='automatic'):
        name = self._name(name)
        if any(n.casefold() == name.casefold() for n in self.profiles):
            raise ValueError('Profile name already exists')
        if len(self.profiles) >= 20:
            raise ValueError('All 20 profile slots are occupied')
        profile = self._profile({**self._snapshot(), 'mode': mode})
        self.profiles[name] = profile
        self.settings.update(profile)
        self.active_profile = name
        self._changed()

    @callback
    def rename_profile(self, name, new_name):
        if name not in self.profiles:
            raise ValueError('Unknown profile')
        new_name = self._name(new_name)
        if any(n != name and n.casefold() == new_name.casefold() for n in self.profiles):
            raise ValueError('Profile name already exists')
        self.profiles = {new_name if n == name else n: p for n, p in self.profiles.items()}
        if self.active_profile == name:
            self.active_profile = new_name
        self._changed()

    @callback
    def delete_profile(self, name):
        if name not in self.profiles:
            raise ValueError('Unknown profile')
        del self.profiles[name]
        if self.active_profile == name:
            self.active_profile = None
            self.settings['mode'] = 'off'
        self._changed()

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
        if key == 'mode':
            self.active_profile = None
        elif key != 'enabled' and self.active_profile in self.profiles:
            self.profiles[self.active_profile] = self._snapshot()
        self._changed()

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
        await self.store.async_save(self._saved())
        await self.backend.disconnect()

    async def async_remove(self):
        await self.store.async_remove()


def bluetooth_subscribe(hass, address, listener):
    from homeassistant.components import bluetooth
    return bluetooth.async_register_callback(hass, listener, {"address": address}, bluetooth.BluetoothScanningMode.PASSIVE)
