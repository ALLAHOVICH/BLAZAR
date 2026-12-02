from data_manager import load_data, save_data
from game_data.achievements import ACHIEVEMENTS
from settings import music_manager

SECRET = {
    "secret_click_10": {
        "name": {"en": "Clicker: Warm-up", "ru": "Кликер: разминка"},
        "desc": {"en": "Click 10 times in the terminal", "ru": "10 кликов в терминале"},
        "icon": "C",
    },
    "secret_click_50": {
        "name": {"en": "Clicker: Persistence", "ru": "Кликер: упорство"},
        "desc": {"en": "Click 50 times in the terminal", "ru": "50 кликов в терминале"},
        "icon": "C",
    },
    "secret_click_100": {
        "name": {"en": "Clicker: Hundred", "ru": "Кликер: сотня"},
        "desc": {"en": "Click 100 times in the terminal", "ru": "100 кликов в терминале"},
        "icon": "C",
    },
    "secret_click_500": {
        "name": {"en": "Clicker: Marathon", "ru": "Кликер: марафон"},
        "desc": {"en": "Click 500 times in the terminal", "ru": "500 кликов в терминале"},
        "icon": "C",
    },
    "secret_click_1000": {
        "name": {"en": "Clicker: Legend", "ru": "Кликер: легенда"},
        "desc": {"en": "Click 1000 times in the terminal", "ru": "1000 кликов в терминале"},
        "icon": "C",
    },
    "secret_snake_3": {
        "name": {"en": "Snake: First Tail", "ru": "Змейка: первый хвост"},
        "desc": {"en": "Eat 3 apples in the terminal snake", "ru": "Съешь 3 яблока в змейке"},
        "icon": "S",
    },
    "secret_snake_5": {
        "name": {"en": "Snake: Appetite", "ru": "Змейка: аппетит"},
        "desc": {"en": "Eat 5 apples in the terminal snake", "ru": "Съешь 5 яблок в змейке"},
        "icon": "S",
    },
    "secret_snake_10": {
        "name": {"en": "Snake: Ten", "ru": "Змейка: десятка"},
        "desc": {"en": "Eat 10 apples in the terminal snake", "ru": "Съешь 10 яблок в змейке"},
        "icon": "S",
    },
    "secret_snake_20": {
        "name": {"en": "Snake: Master", "ru": "Змейка: мастер"},
        "desc": {"en": "Eat 20 apples in the terminal snake", "ru": "Съешь 20 яблок в змейке"},
        "icon": "S",
    },
    "secret_snake_30": {
        "name": {"en": "Snake: King", "ru": "Змейка: король"},
        "desc": {"en": "Eat 30 apples in the terminal snake", "ru": "Съешь 30 яблок в змейке"},
        "icon": "S",
    },
}

CLICKER = [("secret_click_10", 10), ("secret_click_50", 50), ("secret_click_100", 100),
           ("secret_click_500", 500), ("secret_click_1000", 1000)]
SNAKE = [("secret_snake_3", 3), ("secret_snake_5", 5), ("secret_snake_10", 10),
         ("secret_snake_20", 20), ("secret_snake_30", 30)]


def register():
    for ach_id, payload in SECRET.items():
        ACHIEVEMENTS.setdefault(ach_id, payload)
    return len(SECRET)


def unlock(ach_id):
    data = load_data()
    owned = data.get("achievements", [])
    if ach_id in owned:
        return False
    owned.append(ach_id)
    data["achievements"] = owned
    save_data(data)
    try:
        music_manager.play_sfx("achievement")
    except Exception:
        pass
    return True


def check_clicker(count):
    for ach_id, need in CLICKER:
        if count >= need:
            unlock(ach_id)


def check_snake(score):
    for ach_id, need in SNAKE:
        if score >= need:
            unlock(ach_id)
