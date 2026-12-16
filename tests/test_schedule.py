"""Public curve behavior. Runs without Home Assistant or Bluetooth hardware."""

import importlib
from pathlib import Path
import sys
from types import ModuleType
import unittest

# Load the pure submodule without executing the HA integration's setup module.
PACKAGE = "daylight_under_test"
root = Path(__file__).resolve().parents[1] / "custom_components" / "chihiros_daylight"
namespace = sys.modules.setdefault(PACKAGE, ModuleType(PACKAGE))
namespace.__path__ = [str(root)]
schedule = importlib.import_module(f"{PACKAGE}.schedule")
const = importlib.import_module(f"{PACKAGE}.const")


class ScheduleTests(unittest.TestCase):
    def settings(self, **changes):
        return {**const.DEFAULTS, "enabled": True, **changes}

    def test_disabled_never_claims_output(self):
        self.assertEqual(schedule.calculate(const.DEFAULTS, 1000).phase, "disabled")

    def test_daily_boundaries(self):
        settings = self.settings(duration=7)
        for minute, phase, factor in [(899,"night",0),(900,"sunrise",0),(915,"sunrise",.5),
                                       (930,"day",1),(1290,"sunset",1),(1305,"sunset",.5),(1320,"night",0)]:
            with self.subTest(minute=minute):
                out = schedule.calculate(settings, minute)
                self.assertEqual(out.phase, phase)
                self.assertAlmostEqual(out.factor, factor)

    def test_midnight_is_inside_previous_day_schedule(self):
        settings = self.settings(start="22:00:00",duration=4)
        self.assertEqual(schedule.calculate(settings,0).phase,"day")
        self.assertEqual(schedule.calculate(settings,120).phase,"night")
        self.assertEqual(schedule.calculate(settings,1319).phase,"night")

    def test_zero_ramps(self):
        settings = self.settings(sunrise=0,sunset=0)
        self.assertEqual(schedule.calculate(settings,900).factor,1)
        self.assertEqual(schedule.calculate(settings,1319).factor,1)
        self.assertEqual(schedule.calculate(settings,1320).factor,0)

    def test_long_ramps_are_capped(self):
        settings=self.settings(duration=1,sunrise=180,sunset=180)
        self.assertAlmostEqual(schedule.calculate(settings,915).factor,.5)
        self.assertAlmostEqual(schedule.calculate(settings,930).factor,1)
        self.assertAlmostEqual(schedule.calculate(settings,945).factor,.5)

    def test_manual_uses_channels_and_master(self):
        out=schedule.calculate(self.settings(mode="manual",red=100,green=50,blue=0,brightness=50),0)
        self.assertEqual(out.rgb,(128,64,0))
        self.assertEqual(out.phase,"manual")

    def test_off(self):
        self.assertEqual(schedule.calculate(self.settings(mode="off"),1000).rgb,(0,0,0))

    def test_half_hours_and_no_quarter_hours(self):
        for value in (1,7,7.5,8,20):
            self.assertEqual(schedule.validate("duration",value),value)
        for value in (7.25,7.75,0,20.5,float("nan"),float("inf"),True):
            with self.subTest(value=value), self.assertRaises((ValueError,TypeError)):
                schedule.validate("duration",value)

    def test_time_and_modes_validation(self):
        self.assertEqual(schedule.validate("start","15:30"),"15:30:00")
        for key,value in [("start","25:30"),("start","15:00:00+02:00"),("mode","mystery"),("red",101),("green",-1),("blue",40.5),("enabled",1)]:
            with self.subTest(key=key),self.assertRaises((ValueError,TypeError)):
                schedule.validate(key,value)

    def test_restore_keeps_valid_values_and_rejects_bad_fields(self):
        restored=schedule.restored_settings({"duration":7.25,"red":55,"enabled":True,"unexpected":42})
        self.assertEqual(restored["duration"],7)
        self.assertEqual(restored["red"],55)
        self.assertTrue(restored["enabled"])
        self.assertNotIn("unexpected",restored)
        self.assertEqual(schedule.restored_settings([]),const.DEFAULTS)

    def test_all_minutes_stay_in_range(self):
        for start in ("00:00:00","15:00:00","23:45:00"):
            settings=self.settings(start=start,red=100,green=0,blue=100,duration=20,sunrise=180,sunset=0)
            for minute in range(1440):
                out=schedule.calculate(settings,minute)
                self.assertTrue(0 <= out.factor <= 1)
                self.assertTrue(all(0 <= channel <= 255 for channel in out.rgb))


if __name__ == "__main__":
    unittest.main()
