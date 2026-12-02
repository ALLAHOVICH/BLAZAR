import json
import os

from data_manager import SAVE_DIR

PATH = os.path.join(SAVE_DIR, "prefs.json")
DEFAULTS = {"shake": True, "hud_scale": 1.0, "auto_pause": True, "particles": True, "boss_effects": True}
HUD_SCALES = (1.0, 0.9, 0.8)
_cache = None


def _read():
    global _cache
    if _cache is None:
        payload = {}
        try:
            with open(PATH, "r", encoding="utf-8") as f:
                payload = json.load(f)
        except (OSError, ValueError):
            payload = {}
        merged = dict(DEFAULTS)
        for key in DEFAULTS:
            if key in payload:
                merged[key] = payload[key]
        _cache = merged
    return _cache


def get(key):
    return _read().get(key, DEFAULTS.get(key))


def set_value(key, value):
    payload = _read()
    payload[key] = value
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
    except OSError:
        pass


def toggle(key):
    set_value(key, not bool(get(key)))


def cycle_hud():
    current = get("hud_scale")
    try:
        index = HUD_SCALES.index(current)
    except ValueError:
        index = 0
    value = HUD_SCALES[(index + 1) % len(HUD_SCALES)]
    set_value("hud_scale", value)
    return value
