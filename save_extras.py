import logging
import os
import sys
import time
import traceback

from data_manager import (BACKUP_DIR, CRASH_DIR, FILES, LOGS_DIR, SAVE_DIR,
                          SAVE_FILES, _ensure_dirs, _read_json, _write_json)

README_TEXT = """BLAZAR - папка сохранений

profile.json       профиль: ник, язык, корабль, скины, пройдено ли обучение
settings.json      настройки: FPS, качество частиц, тема, громкость музыки и звуков
progress.json      прогресс: монеты, кристаллы, апгрейды, оружие, уровень кампании
achievements.json  достижения
stats.json         статистика: убийства, рекорды, время в выживании
misc.json          прочие данные
prefs.json         тряска, масштаб HUD, авто-пауза

backups/           автобэкапы сохранений, хранятся 5 последних
logs/game.log      журнал запусков и ошибок
crashes/           отчёты о падениях игры
screenshots/       скриншоты по клавише F2

Сброс прогресса: закройте игру, удалите JSON-файлы из этой папки и запустите игру.
Восстановление: закройте игру, возьмите нужный файл из backups/ и замените им JSON-файлы.
"""


def ensure_readme():
    try:
        path = os.path.join(SAVE_DIR, "README.txt")
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(README_TEXT)
        return path
    except OSError:
        return None


def backup_saves(keep=5):
    try:
        _ensure_dirs()
        payload = {}
        for name in SAVE_FILES:
            data = _read_json(FILES[name])
            if data:
                payload[name] = data
        if not payload:
            return None
        stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        path = os.path.join(BACKUP_DIR, stamp + ".json")
        _write_json(path, payload)
        files = sorted(f for f in os.listdir(BACKUP_DIR) if f.endswith(".json"))
        if keep > 0:
            for old in files[:-keep]:
                try:
                    os.remove(os.path.join(BACKUP_DIR, old))
                except OSError:
                    pass
        return path
    except (OSError, TypeError, ValueError):
        return None


def install_logging():
    try:
        _ensure_dirs()
        logging.basicConfig(filename=os.path.join(LOGS_DIR, "game.log"),
                            level=logging.INFO,
                            format="%(asctime)s %(levelname)s %(message)s",
                            encoding="utf-8")
        logging.info("BLAZAR start")

        def _handle(exc_type, exc, tb):
            text = "".join(traceback.format_exception(exc_type, exc, tb))
            logging.error("Unhandled exception\n%s", text)
            try:
                stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
                with open(os.path.join(CRASH_DIR, "crash_%s.txt" % stamp),
                          "w", encoding="utf-8") as f:
                    f.write(text)
            except OSError:
                pass
            sys.__excepthook__(exc_type, exc, tb)

        sys.excepthook = _handle
    except OSError:
        pass
