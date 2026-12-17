"""Scheduler tests with HA storage/timers and the BLE boundary simulated.

These are component tests, not a claim of a full Home Assistant boot test.
"""

import asyncio
from copy import deepcopy
from datetime import datetime, timezone
import importlib
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch

from test_schedule import PACKAGE


class MemoryStore:
    database={}
    def __init__(self,hass,version,key):
        self.key=key
    async def async_load(self):
        return deepcopy(self.database.get(self.key))
    async def async_save(self,value):
        self.database[self.key]=deepcopy(value)
    def async_delay_save(self,factory,delay):
        self.database[self.key]=deepcopy(factory())
    async def async_remove(self):
        self.database.pop(self.key,None)


class Clock:
    current=datetime(2026,12,16,16,0,tzinfo=timezone.utc)
    @classmethod
    def now(cls): return cls.current
    @classmethod
    def utcnow(cls): return cls.current


def module(name,**values):
    result=ModuleType(name)
    result.__dict__.update(values)
    return result


ha_stubs={
    "homeassistant":module("homeassistant"),
    "homeassistant.const":module("homeassistant.const",EVENT_HOMEASSISTANT_STARTED="start"),
    "homeassistant.core":module("homeassistant.core",callback=lambda fn:fn),
    "homeassistant.helpers":module("homeassistant.helpers"),
    "homeassistant.helpers.event":module("homeassistant.helpers.event",async_track_time_interval=lambda *args:lambda:None),
    "homeassistant.helpers.storage":module("homeassistant.helpers.storage",Store=MemoryStore),
    "homeassistant.util":module("homeassistant.util",dt=Clock),
    "homeassistant.components":module("homeassistant.components",bluetooth=SimpleNamespace()),
}
with patch.dict("sys.modules",ha_stubs):
    controller_module=importlib.import_module(f"{PACKAGE}.controller")
    ble_module=importlib.import_module(f"{PACKAGE}.ble")
Controller=controller_module.DaylightController


class FakeLamp:
    available=True
    fail=False
    disconnected=False
    def __init__(self):self.commands=[]
    async def write(self,rgb):
        await asyncio.sleep(0)
        if self.fail:raise ConnectionError("test BLE failure")
        self.commands.append(tuple(rgb))
        return rgb
    async def disconnect(self):self.disconnected=True


class FakeEntry:
    entry_id="test_controller"
    data={"address":"00:11:22:33:44:55","device_name":"DYUR_TEST"}
    def async_create_background_task(self,hass,coro,name):return asyncio.create_task(coro,name=name)


class ControllerTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        MemoryStore.database.clear()
        Clock.current=datetime(2026,12,16,16,0,tzinfo=timezone.utc)
        self.lamp=FakeLamp()
        self.controller=Controller(SimpleNamespace(),FakeEntry(),self.lamp)
        await self.controller.async_load()

    async def asyncTearDown(self):
        await self.controller.async_stop()

    async def test_default_does_not_write_to_lamp(self):
        await self.controller.async_apply(True)
        self.assertEqual(self.lamp.commands,[])
        self.assertIsNone(self.controller.sent_rgb)

    async def test_profiles_keep_independent_settings_across_switch_and_restart(self):
        c = self.controller
        c.select_profile('Mein Tagesplan')
        c.set_value('sunrise', 100)
        c.set_value('duration', 7.5)
        c.select_profile('Vollgas')
        c.set_value('sunrise', 30)
        c.set_value('red', 90)
        c.select_profile('Mein Tagesplan')
        self.assertEqual((c.settings['sunrise'], c.settings['duration'], c.settings['red']), (100, 7.5, 40))
        c.set_value('mode', 'off')
        self.assertIsNone(c.active_profile)
        self.assertEqual(c.profiles['Mein Tagesplan']['mode'], 'automatic')
        await c.async_stop()
        restored = Controller(SimpleNamespace(), FakeEntry(), FakeLamp())
        await restored.async_load()
        self.assertIsNone(restored.active_profile)
        restored.select_profile('Vollgas')
        self.assertEqual((restored.settings['sunrise'], restored.settings['red']), (30, 90))
        restored.select_profile('Mein Tagesplan')
        self.assertEqual(restored.settings['sunrise'], 100)
        self.assertFalse(restored.settings['enabled'])
        await restored.async_stop()

    async def test_profile_management_validates_before_mutation(self):
        c = self.controller
        c.save_profile('Abend <warm>', 'manual')
        c.set_value('brightness', 15)
        c.rename_profile('Abend <warm>', 'Abend')
        self.assertEqual(c.active_profile, 'Abend')
        self.assertEqual(c.profiles['Abend']['brightness'], 15)
        before = deepcopy(c._saved())
        for action in (lambda: c.save_profile('abend'), lambda: c.rename_profile('Abend', 'Aus'),
                       lambda: c.save_profile('bad', 'off'), lambda: c.select_profile('missing')):
            with self.assertRaises(ValueError):
                action()
            self.assertEqual(c._saved(), before)
        c.delete_profile('Abend')
        self.assertEqual(c.settings['mode'], 'off')
        self.assertIsNone(c.active_profile)
        self.assertNotIn('Abend', c.profiles)

    async def test_legacy_migration_preserves_manual_output_and_ownership(self):
        saved = {**self.controller.settings, 'mode': 'manual', 'red': 5, 'enabled': True}
        MemoryStore.database[self.controller.store.key] = saved
        await self.controller.async_load()
        self.assertEqual(self.controller.active_profile, 'Vollgas')
        self.assertEqual(self.controller.profiles['Vollgas']['red'], 5)
        self.assertTrue(self.controller.settings['enabled'])
        self.assertNotIn('enabled', self.controller.profiles['Vollgas'])

    async def test_enabled_and_off_send_zero(self):
        self.controller.settings.update(enabled=True,mode="off")
        await self.controller.async_apply(True)
        self.assertEqual(self.lamp.commands,[(0,0,0)])
        self.assertEqual(self.controller.sent_rgb,(0,0,0))

    async def test_failure_retains_last_success_and_retry_recovers(self):
        self.controller.settings.update(enabled=True)
        await self.controller.async_apply(True)
        sent=self.controller.sent_rgb
        self.controller.settings["red"]=80
        self.lamp.fail=True
        await self.controller.async_apply(True)
        self.assertEqual(self.controller.last_error,"command_failed")
        self.assertEqual(self.controller.sent_rgb,sent)
        self.lamp.fail=False
        await self.controller.async_apply(True)
        self.assertIsNone(self.controller.last_error)
        self.assertGreater(self.controller.sent_rgb[0],sent[0])

    async def test_unavailable_never_reports_success(self):
        self.controller.settings["enabled"]=True
        self.lamp.available=False
        await self.controller.async_apply(True)
        self.assertEqual(self.lamp.commands,[])
        self.assertIsNone(self.controller.last_sent)
        self.assertEqual(self.controller.last_error,"target_unavailable")

    async def test_unchanged_output_does_not_flood_bluetooth(self):
        self.controller.settings["enabled"]=True
        await self.controller.async_apply(True)
        await self.controller.async_apply()
        await self.controller.async_apply()
        self.assertEqual(len(self.lamp.commands),1)

    async def test_restart_restores_all_settings(self):
        self.controller.set_value("duration",7.5)
        self.controller.set_value("red",55)
        self.controller.set_value("start","22:00:00")
        await self.controller.async_stop()
        restored=Controller(SimpleNamespace(),FakeEntry(),FakeLamp())
        await restored.async_load()
        self.assertEqual(restored.settings["duration"],7.5)
        self.assertEqual(restored.settings["red"],55)
        self.assertEqual(restored.settings["start"],"22:00:00")
        await restored.async_stop()

    async def test_rapid_settings_are_coalesced_to_latest_values(self):
        self.controller.set_value("enabled",True)
        self.controller.set_value("red",10)
        self.controller.set_value("red",20)
        self.controller.set_value("red",30)
        await asyncio.sleep(.5)
        self.assertEqual(self.lamp.commands,[(77,102,102)])

    async def test_sunrise_changes_are_applied_at_current_clock(self):
        self.controller.settings.update(enabled=True)
        Clock.current=datetime(2026,12,16,15,15,tzinfo=timezone.utc)
        await self.controller.async_apply(True)
        self.assertEqual(self.lamp.commands[-1],(51,51,51))

    async def test_disabled_releases_connection_without_off_command(self):
        self.controller.settings["enabled"]=True
        await self.controller.async_apply(True)
        self.controller.settings["enabled"]=False
        await self.controller.async_apply(True)
        self.assertTrue(self.lamp.disconnected)
        self.assertEqual(len(self.lamp.commands),1)

    async def test_quarter_hour_is_rejected_without_changing_setting(self):
        with self.assertRaises(ValueError):
            self.controller.set_value("duration",7.25)
        self.assertEqual(self.controller.settings["duration"],7)

    async def test_bluetooth_adapter_uses_home_assistant_device_and_raw_percentages(self):
        class Adapter:
            @staticmethod
            def async_ble_device_from_address(hass,address,connectable):
                return SimpleNamespace(address=address,name="DYUR_TEST_NANO")
        from test_ble_driver import RecordingTransport
        lamp=ble_module.BluetoothLamp(SimpleNamespace(),"00:11:22:33:44:55","DYUR_TEST_NANO")
        transport=RecordingTransport()
        driver=importlib.import_module(f"{PACKAGE}.vendor.chihiros_led_control.devices.led")
        lamp.device=driver.ChihirosDevice(Adapter.async_ble_device_from_address(None,"00:11:22:33:44:55",True),
                                          lamp.model,transport=transport,clock=Clock.now)
        with patch.object(ble_module,"bluetooth",Adapter):
            self.assertTrue(lamp.available)
            actual=await lamp.write((128,115,102))
            self.assertEqual(actual,(128,115,102))
            self.assertEqual([list(f[6:-1]) for f in transport.frames[-3:]],[[0,50],[1,45],[2,40]])
        await lamp.disconnect()

    async def test_profile_selection_excludes_white_and_non_lamp_devices(self):
        self.assertIsNotNone(ble_module.supported_profile("DYUR_TEST_NANO"))
        self.assertIsNotNone(ble_module.supported_profile("DYWRGB_TEST"))
        for name in (None,"random","DYNA2_TEST","DYDOSE_TEST","DYHET_TEST","DYWPRO30_TEST"):
            with self.subTest(name=name):
                self.assertIsNone(ble_module.supported_profile(name))


if __name__ == "__main__":unittest.main()
