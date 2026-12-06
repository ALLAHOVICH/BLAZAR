# BLAZAR

Аркадный вертикальный космический шутер на Python + pygame.

## Что внутри

- 5 режимов: кампания (500 уровней), аркада, забег с усилителями, бой с боссом, выживание, испытание.
- 9 видов оружия, 3 слота, прокачка, скины, сезонные скины, достижения.
- Терминал (F1) со скрытыми командами.
- Автообновление через `latest.json` и GitHub Releases.

## Запуск из исходников

Нужен Python 3.13+.

```
pip install pygame
python BLAZAR.py
```

## Сборка exe

В корне проекта:

```
.\build.ps1
```

Скрипт вызывает:

```
python -m PyInstaller --noconfirm --onedir --noconsole --contents-directory . ^
  --icon assets\icon.ico --add-data "assets;assets" ^
  --version-file version_info.txt BLAZAR.py
```

Результат: `dist\BLAZAR\BLAZAR.exe`.

`build.ps1 -Clean` сначала удаляет `build` и `dist`.

## Сборка установщика

Исходники установщика лежат в отдельном репозитории `BLAZAR-Installer`. Локально:

```
powershell -File installer\build.ps1
```

Результат: `dist_setup\BLAZARSetup.exe`.

## Релизы

- Тег вида `v4.1` (формат major.minor, без третьего числа).
- GitHub Actions `.github/workflows/release.yml` собирает `BLAZAR.zip`, `latest.json` и прикладывает их к релизу.
- Деплой сайта из `docs/` на GitHub Pages при пуше в `main`.

## Структура

```
core/        игрок, боссы, пули, враги
game_modes/  режимы
menus/       экраны меню
extras/      хуки, настройки, античит, экран загрузки
ui/          HUD, отрисовка
assets/      спрайты, шрифты, локализация
tools/       публикация
docs/        сайт
```

## Лицензия

Приватный проект, все права у автора.
