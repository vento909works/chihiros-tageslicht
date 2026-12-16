"""Use the real bundled driver with a recording transport, never real hardware."""

from datetime import datetime
import importlib
import unittest

from test_schedule import PACKAGE

driver=importlib.import_module(f"{PACKAGE}.vendor.chihiros_led_control.devices.led")
registry=importlib.import_module(f"{PACKAGE}.vendor.chihiros_led_control.registry")
frame=importlib.import_module(f"{PACKAGE}.vendor.chihiros_led_control.protocol.frame")


class Device:
    address="00:11:22:33:44:55"
    name="DYUR_TEST_NANO"


class RecordingTransport:
    def __init__(self):
        self.frames=[]
        self.connected=False
        self.fail=False

    def update_device(self,device,advertisement):
        pass

    def set_callbacks(self,**callbacks):
        self.prelude=callbacks["prelude_callback"]

    async def send(self,frames,**kwargs):
        if self.fail:
            raise ConnectionError("Simulated Bluetooth failure")
        if not self.connected:
            self.frames.extend(await self.prelude())
            self.connected=True
        self.frames.extend(frames)

    async def disconnect(self):
        self.connected=False


class DriverTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.transport=RecordingTransport()
        self.device=driver.ChihirosDevice(Device(),registry.GENERIC_RGB,transport=self.transport,
                                          clock=lambda:datetime(2026,12,16,15,30,0))

    async def test_rgb_all_channels_in_one_transaction_after_manual_mode(self):
        await self.device.set_brightness({"red":50,"green":45,"blue":40})
        # Connection authentication + clock, then manual mode and all RGB channels.
        self.assertEqual([f[5] for f in self.transport.frames[:2]],[4,9])
        self.assertEqual([list(f[6:-1]) for f in self.transport.frames[-3:]],[[0,50],[1,45],[2,40]])
        for encoded in self.transport.frames:
            self.assertEqual(encoded[-1],frame.calculate_checksum(encoded[:-1]))

    async def test_reconnect_resends_current_local_clock(self):
        await self.device.set_brightness({"red":10,"green":10,"blue":10})
        await self.transport.disconnect()
        self.transport.frames.clear()
        await self.device.set_brightness({"red":20,"green":20,"blue":20})
        self.assertEqual(list(self.transport.frames[1][6:-1]),[26,12,3,15,30,0])

    async def test_off_writes_zero_on_every_channel(self):
        await self.device.turn_off()
        self.assertEqual([list(f[6:-1]) for f in self.transport.frames[-3:]],[[0,0],[1,0],[2,0]])

    async def test_failed_transport_propagates_error(self):
        self.transport.fail=True
        with self.assertRaises(ConnectionError):
            await self.device.set_brightness({"red":10,"green":10,"blue":10})

    async def test_wrong_channel_and_out_of_range_are_rejected(self):
        for levels in ({"red":101},{"white":100}):
            with self.assertRaises((ValueError,KeyError)):
                await self.device.set_brightness(levels)


if __name__ == "__main__":
    unittest.main()
