"""Constants for the independent Chihiros daylight scheduler."""

DOMAIN = "chihiros_daylight"
VERSION = "0.1.0-beta.3"
PLATFORMS = ["number", "select", "time", "switch", "sensor"]
CONF_ADDRESS = "address"
DEFAULTS = {
    "enabled": False,
    "mode": "automatic",
    "start": "15:00:00",
    "duration": 7.0,
    "sunrise": 30.0,
    "sunset": 30.0,
    "red": 40.0,
    "green": 40.0,
    "blue": 40.0,
    "brightness": 100.0,
}
NUMBERS = {
    "duration": (1, 20, 0.5, "h", "mdi:timer-outline"),
    "sunrise": (0, 180, 1, "min", "mdi:weather-sunset-up"),
    "sunset": (0, 180, 1, "min", "mdi:weather-sunset-down"),
    "red": (0, 100, 1, "%", "mdi:circle"),
    "green": (0, 100, 1, "%", "mdi:circle"),
    "blue": (0, 100, 1, "%", "mdi:circle"),
    "brightness": (0, 100, 1, "%", "mdi:brightness-6"),
}
MODES = ["off", "automatic", "manual"]
