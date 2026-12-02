from game_data.weapons import HYBRID_PARENTS, WEAPONS, weapon_color, weapon_name

RECIPE_BASE = 10000


def hybrid_for(a, b):
    if a is None or b is None or a == b:
        return None
    return RECIPE_BASE + a * 100 + b


def _parents(hid):
    rest = hid - RECIPE_BASE
    return rest // 100, rest % 100


def hybrid_name(hid, lang="en"):
    a, b = _parents(hid)
    return "%s + %s" % (weapon_name(a, lang), weapon_name(b, lang))


def register(data, hid):
    if hid in WEAPONS:
        return hid
    a, b = _parents(hid)
    WEAPONS[hid] = {"name": {"en": hybrid_name(hid, "en"), "ru": hybrid_name(hid, "ru")},
                    "desc": {"en": "Crafted hybrid", "ru": "Скрафченный гибрид"},
                    "price": 0, "color": weapon_color(a)}
    HYBRID_PARENTS[hid] = a
    saved = data.setdefault("crafted_hybrids", [])
    if hid not in saved:
        saved.append(hid)
    return hid


def register_saved():
    try:
        from data_manager import load_data
        data = load_data()
        for hid in data.get("crafted_hybrids", []):
            register(data, hid)
    except Exception:
        pass


def owned_weapons(data):
    return [w for w in data.get("weapons_owned", [0]) if w in WEAPONS]


def can_craft(data, a, b):
    hid = hybrid_for(a, b)
    if hid is None:
        return None
    if hid in data.get("weapons_owned", []):
        return None
    return hid


def grant(data, hid):
    register(data, hid)
    owned = data.setdefault("weapons_owned", [0])
    if hid not in owned:
        owned.append(hid)
