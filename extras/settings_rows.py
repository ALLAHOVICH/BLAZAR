import extras.prefs as prefs
from data_manager import load_data, save_data

LABELS = {
    "ru": {
        "shake": "Тряска экрана",
        "hud": "Масштаб HUD",
        "auto": "Авто-пауза",
        "particles": "Частицы",
        "control": "Управление",
        "profile": "Профиль",
        "reset": "Сбросить прогресс",
        "on": "ВКЛ",
        "off": "ВЫКЛ",
    },
    "en": {
        "shake": "Screen shake",
        "hud": "HUD scale",
        "auto": "Auto pause",
        "particles": "Particles",
        "control": "Controls",
        "profile": "Profile",
        "reset": "Reset progress",
        "on": "ON",
        "off": "OFF",
    },
}


def _state(value, lang):
    text = LABELS.get(lang, LABELS["ru"])
    return text["on"] if value else text["off"]


def rows(lang):
    text = LABELS.get(lang, LABELS["ru"])
    scale = int(round(float(prefs.get("hud_scale") or 1.0) * 100))
    mode = load_data().get("control_mode", "mouse")
    mode_text = "WASD" if mode == "wasd" else ("Мышь" if lang == "ru" else "Mouse")
    return [
        ("extra_control", text["control"], mode_text),
        ("extra_shake", text["shake"], _state(prefs.get("shake"), lang)),
        ("extra_hud", text["hud"], "%d%%" % scale),
        ("extra_auto", text["auto"], _state(prefs.get("auto_pause"), lang)),
        ("extra_particles", text["particles"], _state(prefs.get("particles"), lang)),
        ("extra_profile", text["profile"], ">"),
        ("extra_reset", text["reset"], ""),
    ]


def handle(key, lang):
    if key == "extra_shake":
        prefs.toggle("shake")
    elif key == "extra_auto":
        prefs.toggle("auto_pause")
    elif key == "extra_hud":
        prefs.cycle_hud()
    elif key == "extra_particles":
        prefs.toggle("particles")
    elif key == "extra_control":
        d = load_data()
        d["control_mode"] = "mouse" if d.get("control_mode") == "wasd" else "wasd"
        save_data(d)
    elif key == "extra_profile":
        from extras.profile_screen import profile_menu
        profile_menu()
    elif key == "extra_reset":
        return "reset"
    return None
