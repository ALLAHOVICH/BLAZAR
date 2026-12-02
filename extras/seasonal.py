import datetime

from data_manager import load_data, save_data

SEASON_SKINS = {12: "navy", 1: "navy", 2: "navy",
                3: "emerald", 4: "emerald", 5: "emerald",
                6: "gold", 7: "gold", 8: "gold",
                9: "copper", 10: "copper", 11: "copper"}


def current_skin():
    return SEASON_SKINS.get(datetime.date.today().month, "default")


def auto_apply():
    try:
        data = load_data()
        skin = current_skin()
        if data.get("selected_skin") != skin:
            data["selected_skin"] = skin
            owned = data.get("owned_skins")
            if isinstance(owned, list) and skin not in owned:
                owned.append(skin)
            save_data(data)
    except Exception:
        pass
