"""Pure, deterministic daily curve. No Home Assistant dependency."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import time
import math
from typing import Any

from .const import DEFAULTS, MODES, NUMBERS


def validate(key: str, value: Any) -> Any:
    """Reject non-finite, out-of-range and off-grid settings."""
    if key in NUMBERS:
        if isinstance(value, bool):
            raise ValueError("A number is required")
        number = float(value)
        low, high, step, _, _ = NUMBERS[key]
        if not math.isfinite(number) or not low <= number <= high:
            raise ValueError("Number outside allowed range")
        if not math.isclose((number - low) / step, round((number - low) / step), abs_tol=1e-8):
            raise ValueError("Number does not match the step size")
        return number
    if key == "mode" and value in MODES:
        return value
    if key == "enabled" and isinstance(value, bool):
        return value
    if key == "start" and isinstance(value, str):
        parsed = time.fromisoformat(value)
        if parsed.tzinfo is not None or parsed.microsecond:
            raise ValueError("Local time required")
        return parsed.replace(second=0).isoformat()
    raise ValueError("Invalid setting")


def restored_settings(saved: dict | None) -> dict:
    """Validate persisted data per field; never use corrupt saved values."""
    result = DEFAULTS.copy()
    for key, value in (saved if isinstance(saved, dict) else {}).items():
        if key in result:
            try:
                result[key] = validate(key, value)
            except (ValueError, TypeError, OverflowError):
                pass
    return result


@dataclass(frozen=True)
class Output:
    factor: float
    phase: str
    rgb: tuple[int, int, int]


def calculate(settings: dict, minute: float) -> Output:
    """Calculate absolute RGB levels, including schedules crossing midnight.

    Duration includes both ramps. Ramps are capped at half the total duration.
    The local wall clock is authoritative, also after a DST transition/restart.
    """
    if not settings["enabled"]:
        return Output(0, "disabled", (0, 0, 0))
    mode = settings["mode"]
    if mode == "off":
        return Output(0, "off", (0, 0, 0))
    if mode == "manual":
        factor, phase = 1.0, "manual"
    else:
        start = time.fromisoformat(settings["start"])
        elapsed = (minute - start.hour * 60 - start.minute) % 1440
        duration = settings["duration"] * 60
        rise = min(settings["sunrise"], duration / 2)
        fall = min(settings["sunset"], duration / 2)
        if elapsed >= duration:
            factor, phase = 0.0, "night"
        else:
            factor = min(1.0, elapsed / rise if rise else 1.0,
                         (duration - elapsed) / fall if fall else 1.0)
            phase = "sunrise" if elapsed < rise else "sunset" if elapsed >= duration - fall else "day"
    master = settings["brightness"] / 100
    rgb = tuple(max(0, min(255, int(settings[c] / 100 * 255 * master * factor + 0.5)))
                for c in ("red", "green", "blue"))
    return Output(factor, phase, rgb)
