import math
import random
import os
import sys
import copy
import json
import time
import datetime

import pygame

import settings
from settings import *


T ={
"en":{
"settings":"SETTINGS","nickname":"NICKNAME","language":"LANGUAGE",
"back":"BACK","shop":"SHOP","coins":"COINS","upgrades":"UPGRADES",
"wingmen":"WINGMEN","damage":"DAMAGE","fire_rate":"FIRE RATE",
"speed":"SPEED","hp":"HP","bullets":"BULLETS","buy":"BUY","no":"NO",
"current_wingmen":"CURRENT WINGMEN:","campaign":"CAMPAIGN","level":"Level",
"arcade":"ARCADE","boss_battle":"BOSS BATTLE","exit":"EXIT",
"welcome":"Welcome","game_over":"GAME OVER","retry":"Press R to retry",
"restart":"Press R to restart","level_complete":"LEVEL COMPLETE!",
"reward":"Reward","continue":"Press ESC to continue","pause":"PAUSED",
"resume":"RESUME","main_menu":"MAIN MENU",


"fullscreen":"F11 - Fullscreen","version":"v4.0",
"vsync":"V-SYNC","crystals":"CRYSTALS","hud_skins":"HUD SKINS",
"campaign_level":"CAMPAIGN LEVEL","arcade_wave":"ARCADE WAVE",
"boss_battle_lvl":"BOSS BATTLE (LVL","score":"SCORE",
"hp_text":"HP","lvl_text":"LVL","esc_map":"ESC - map",
"esc_pause":"ESC - pause",
"boss_defeated":"BOSS DEFEATED! (LVL","fight_again":"Press R to fight again",
"wingman_owned":"WINGMAN {0} [OWNED]","wingman_buy":"WINGMAN {0}",
"enemies":"Enemies","fps_limit":"FPS LIMIT",
"particle_quality":"PARTICLE QUALITY","show_fps":"SHOW FPS",
"color_theme":"COLOR THEME","screenshot_saved":"Screenshot saved","low":"Low","medium":"Medium","high":"High",
"on":"ON","off":"OFF","orange":"Orange","blue":"Blue","green":"Green",
"red":"Red","purple":"Purple","unlimited":"Unlimited","save":"SAVE",



"achievements":"ACHIEVEMENTS","skins":"SKINS",
"achievement_unlocked":"ACHIEVEMENT UNLOCKED",
"active":"ACTIVE","owned":"OWNED","select":"SELECT","purchase":"BUY",
"music":"MUSIC","sfx":"SOUND EFFECT",
"daily_reward":"DAILY REWARD","claim":"CLAIM",
"claimed":"CLAIMED","come_back":"Come back tomorrow!",
"wingman_upgrades":"WINGMAN UPGRADES",
"wingman_damage":"WINGMAN DAMAGE","wingman_speed":"WINGMAN SPEED",
"crit_chance":"CRIT CHANCE","shield":"SHIELD",
"survival":"SURVIVAL","trial":"TRIAL",
"survival_time":"Survived","survival_best":"Best",
"trial_desc":"Trial: 1 HP, no upgrades",
"locked":"LOCKED","unlocked":"UNLOCKED","quests":"QUESTS"
},
"ru":{
"settings":"НАСТРОЙКИ","nickname":"НИКНЕЙМ","language":"ЯЗЫК",
"back":"НАЗАД","shop":"МАГАЗИН","coins":"МОНЕТЫ","upgrades":"УЛУЧШЕНИЯ",
"wingmen":"ВЕДОМЫЕ","damage":"УРОН","fire_rate":"СКОРОСТРЕЛЬНОСТЬ",
"speed":"СКОРОСТЬ ПУЛИ","hp":"ЗДОРОВЬЕ","bullets":"ПУЛИ",
"buy":"КУПИТЬ","no":"НЕТ","current_wingmen":"ВЕДОМЫХ:",
"campaign":"КАМПАНИЯ","level":"Уровень","arcade":"АРКАДА",
"boss_battle":"БОСС","exit":"ВЫХОД","welcome":"Добро пожаловать",
"game_over":"ИГРА ОКОНЧЕНА","retry":"Нажмите R для повтора",
"restart":"Нажмите R для рестарта","level_complete":"УРОВЕНЬ ПРОЙДЕН!",
"reward":"Награда","continue":"ESC для продолжения","pause":"ПАУЗА",
"resume":"ПРОДОЛЖИТЬ","main_menu":"ГЛАВНОЕ МЕНЮ",


"fullscreen":"F11 - Полный экран",
"version":"v4.0","campaign_level":"УРОВЕНЬ КАМПАНИИ",
"vsync":"V-SYNC","crystals":"КРИСТАЛЛЫ","hud_skins":"СКИНЫ HUD",
"arcade_wave":"ВОЛНА","boss_battle_lvl":"БОСС (УРОВЕНЬ",
"score":"ОЧКИ","hp_text":"ЖИЗНИ","lvl_text":"УРОВЕНЬ",
"esc_map":"ESC - карта","esc_pause":"ESC - пауза",
"boss_defeated":"БОСС ПОБЕЖДЕН! (УРОВЕНЬ",
"fight_again":"R для реванша","wingman_owned":"ВЕДОМЫЙ {0} [КУПЛЕН]",
"wingman_buy":"ВЕДОМЫЙ {0}","enemies":"Враги",
"fps_limit":"ОГРАНИЧЕНИЕ FPS","particle_quality":"КАЧЕСТВО ЧАСТИЦ",
"show_fps":"ПОКАЗЫВАТЬ FPS","color_theme":"ЦВЕТОВАЯ ТЕМА",
"screenshot_saved":"Скриншот сохранён","low":"Низкое","medium":"Среднее","high":"Высокое",
"on":"ВКЛ","off":"ВЫКЛ","orange":"Оранжевая","blue":"Синяя",
"green":"Зеленая","red":"Красная","purple":"Фиолетовая",
"unlimited":"Безлимит","save":"СОХРАНИТЬ",



"achievements":"ДОСТИЖЕНИЯ","skins":"СКИНЫ",
"achievement_unlocked":"ДОСТИЖЕНИЕ РАЗБЛОКИРОВАНО",
"active":"АКТИВЕН","owned":"КУПЛЕН","select":"ВЫБРАТЬ","purchase":"КУПИТЬ",
"music":"МУЗЫКА","sfx":"ЗВУКИ",
"daily_reward":"ЕЖЕДНЕВНАЯ НАГРАДА","claim":"ПОЛУЧИТЬ",
"claimed":"ПОЛУЧЕНО","come_back":"Возвращайся завтра!",
"wingman_upgrades":"УЛУЧШЕНИЯ ВЕДОМЫХ",
"wingman_damage":"УРОН","wingman_speed":"СКОРОСТРЕЛЬНОСТЬ",
"crit_chance":"КРИТ. ШАНС","shield":"ЩИТ",
"survival":"ВЫЖИВАНИЕ","trial":"ИСПЫТАНИЕ",
"survival_time":"Продержался","survival_best":"Рекорд",
"trial_desc":"Испытание: 1 HP, без апгрейдов",
"locked":"ЗАБЛОКИРОВАННО","unlocked":"РАЗБЛОКИРОВАНО","quests":"ЗАДАНИЯ"
}
}


def _load_locale_files ():
    for lang in ("en","ru"):
        path =os .path .join (settings .ASSET_DIR ,"data","localization",lang +".json")
        try :
            with open (path ,"r",encoding ="utf-8")as f :
                data =json .load (f )
        except (OSError ,ValueError ):
            continue 
        if isinstance (data ,dict )and data :
            T .setdefault (lang ,{}).update (data )


_load_locale_files ()


def get_text (key ,lang ="en"):
    return T .get (lang ,T ["en"]).get (key ,key )


def format_number (n ,lang ="en"):
    n =int (n )
    if n <1000 :
        return str (n )
    suffixes =[(10 **9 ,"млрд"if lang =="ru"else "B"),
    (10 **6 ,"млн"if lang =="ru"else "M"),
    (10 **3 ,"тыс."if lang =="ru"else "K")]
    for idx ,(div ,suffix )in enumerate (suffixes ):
        if n >=div :
            value =n /div 
            if value >=999.5 and idx >0 :
                div ,suffix =suffixes [idx -1 ]
                value =n /div 
            text =f"{value :.1f}".rstrip ("0").rstrip (".")
            if lang =="ru":
                text =text .replace (".",",")
            return f"{text } {suffix }"
    return str (n )
