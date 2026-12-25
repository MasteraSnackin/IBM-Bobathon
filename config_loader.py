"""Reads settings.cfg (simple "key = value" lines)."""

SETTINGS_FILE = "settings.cfg"

KNOWN_KEYS = [
    "service_interval_km",
    "warn_at_percent",
    "report_title",
    "history_file",
    "log_file",
    "mileage_unit",
]


def load_settings(path: str = SETTINGS_FILE) -> dict[str, str]:
    """Load known settings from path. All values stay strings.

    Lines without "=", comments and unknown keys are ignored.
    """
    settings = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)  # split once, so values may contain "="
            key = key.strip()
            if key in KNOWN_KEYS:
                settings[key] = value.strip()
    return settings


def get_int(settings: dict[str, str], key: str, fallback: int) -> int:
    """Return settings[key] as an int, or fallback if missing or not a number."""
    try:
        return int(settings[key])
    except (KeyError, ValueError):
        return fallback
