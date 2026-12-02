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
from localization import *
from data_manager import *
from data_manager import load_data, save_data
from settings import music_manager


ACHIEVEMENTS ={
"first_blood":{"name":{"en":"First Blood","ru":"Первая кровь"},
"desc":{"en":"Kill your first enemy","ru":"Убей своего первого врага"},"icon":"F"},
"hunter":{"name":{"en":"Hunter","ru":"Охотник"},
"desc":{"en":"Kill 100 enemies","ru":"Убей 100 врагов"},"icon":"H"},
"exterminator":{"name":{"en":"Exterminator","ru":"Истребитель"},
"desc":{"en":"Kill 1000 enemies","ru":"Убей 1000 врагов"},"icon":"X"},
"sharpshooter":{"name":{"en":"Sharpshooter","ru":"Снайпер"},
"desc":{"en":"Kill 5000 enemies","ru":"Убей 5000 врагов"},"icon":"S"},
"annihilator":{"name":{"en":"Annihilator","ru":"Аннигилятор"},
"desc":{"en":"Kill 10 000 enemies","ru":"Убей 10 000 врагов"},"icon":"A"},
"legend_killer":{"name":{"en":"Legend","ru":"Легенда"},
"desc":{"en":"Kill 50 000 enemies","ru":"Убей 50 000 врагов"},"icon":"L"},
"boss_slayer":{"name":{"en":"Boss Slayer","ru":"Убийца боссов"},
"desc":{"en":"Defeat your first boss","ru":"Победи своего первого босса"},"icon":"B"},
"boss_master":{"name":{"en":"Boss Master","ru":"Мастер боссов"},
"desc":{"en":"Defeat 10 bosses","ru":"Победи 10 боссов"},"icon":"M"},
"boss_legend":{"name":{"en":"Boss Legend","ru":"Легенда боссов"},
"desc":{"en":"Defeat 50 bosses","ru":"Победи 50 боссов"},"icon":"L"},
"boss_god":{"name":{"en":"Boss God","ru":"Бог боссов"},
"desc":{"en":"Defeat 100 bosses","ru":"Победи 100 боссов"},"icon":"G"},
"rich":{"name":{"en":"Rich","ru":"Богач"},
"desc":{"en":"Earn 10 000 coins in total","ru":"Заработай 10 000 монет за всё время"},"icon":"$"},
"millionaire":{"name":{"en":"Millionaire","ru":"Миллионер"},
"desc":{"en":"Earn 100 000 coins in total","ru":"Заработай 100 000 монет за всё время"},"icon":"D"},
"collector":{"name":{"en":"Collector","ru":"Коллекционер"},
"desc":{"en":"Earn 1 000 000 coins in total","ru":"Заработай 1 000 000 монет за всё время"},"icon":"C"},
"billionaire":{"name":{"en":"Billionaire","ru":"Миллиардер"},
"desc":{"en":"Earn 10 000 000 coins in total","ru":"Заработай 10 000 000 монет за всё время"},"icon":"B"},
"level_10":{"name":{"en":"Traveler","ru":"Путешественник"},
"desc":{"en":"Complete level 10 of the campaign","ru":"Пройди 10 уровень кампании"},"icon":"T"},
"level_50":{"name":{"en":"Explorer","ru":"Исследователь"},
"desc":{"en":"Complete level 50 of the campaign","ru":"Пройди 50 уровень кампании"},"icon":"E"},
"level_100":{"name":{"en":"Veteran","ru":"Ветеран"},
"desc":{"en":"Complete level 100 of the campaign","ru":"Пройди 100 уровень кампании"},"icon":"V"},
"level_250":{"name":{"en":"Champion","ru":"Чемпион"},
"desc":{"en":"Complete level 250 of the campaign","ru":"Пройди 250 уровень кампании"},"icon":"W"},
"level_500":{"name":{"en":"Immortal","ru":"Бессмертный"},
"desc":{"en":"Complete all 500 levels of the campaign","ru":"Пройди все 500 уровней кампании"},"icon":"I"},
"arcade_10":{"name":{"en":"Arcade Rookie","ru":"Новичок аркады"},
"desc":{"en":"Reach wave 10 in arcade mode","ru":"Достигни 10 волны в аркаде"},"icon":"A"},
"arcade_25":{"name":{"en":"Arcade Pro","ru":"Профи аркады"},
"desc":{"en":"Reach wave 25 in arcade mode","ru":"Достигни 25 волны в аркаде"},"icon":"P"},
"arcade_50":{"name":{"en":"Arcade Master","ru":"Мастер аркады"},
"desc":{"en":"Reach wave 50 in arcade mode","ru":"Достигни 50 волны в аркаде"},"icon":"R"},
"arcade_100":{"name":{"en":"Arcade God","ru":"Бог аркады"},
"desc":{"en":"Reach wave 100 in arcade mode","ru":"Достигни 100 волны в аркаде"},"icon":"G"},
"magnet_user":{"name":{"en":"Magnetic","ru":"Магнетический"},
"desc":{"en":"Pick up 10 magnets","ru":"Подбери 10 магнитов"},"icon":"N"},
"magnet_master":{"name":{"en":"Magnet Master","ru":"Мастер магнита"},
"desc":{"en":"Pick up 100 magnets","ru":"Подбери 100 магнитов"},"icon":"M"},
"wingman_buyer":{"name":{"en":"Not Alone","ru":"Не один"},
"desc":{"en":"Buy both wingmen","ru":"Купи обоих ведомых"},"icon":"W"},
"wingman_max":{"name":{"en":"Squad Leader","ru":"Командир отряда"},
"desc":{"en":"Max out both wingman upgrades","ru":"Прокачай урон и скорость ведомых до максимума"},"icon":"Q"},
"max_upgrade":{"name":{"en":"Maxed Out","ru":"Максимум"},
"desc":{"en":"Max out any one upgrade","ru":"Прокачай любой один апгрейд до максимума"},"icon":"+"},
"full_power":{"name":{"en":"Full Power","ru":"Полная мощь"},
"desc":{"en":"Max out every upgrade","ru":"Прокачай все апгрейды до максимума"},"icon":"!"},
"skin_collector":{"name":{"en":"Skin Collector","ru":"Коллекционер скинов"},
"desc":{"en":"Buy 5 ship skins","ru":"Купи 5 скинов корабля"},"icon":"K"},
"skin_maniac":{"name":{"en":"Skin Maniac","ru":"Маньяк скинов"},
"desc":{"en":"Buy every ship skin","ru":"Купи все скины корабля"},"icon":"K"},
"daily_master":{"name":{"en":"Daily Master","ru":"Мастер награды"},
"desc":{"en":"Claim the daily reward 10 times","ru":"Получи ежедневную награду 10 раз"},"icon":"Y"},
"daily_legend":{"name":{"en":"Daily Legend","ru":"Легенда награды"},
"desc":{"en":"Claim the daily reward 50 times","ru":"Получи ежедневную награду 50 раз"},"icon":"Y"},
"daily_streak_7":{"name":{"en":"Week Streak","ru":"Неделя подряд"},
"desc":{"en":"Claim the daily reward 7 days in a row","ru":"Получай ежедневную награду 7 дней подряд"},"icon":"7"},
"daily_streak_30":{"name":{"en":"Month Streak","ru":"Месяц подряд"},
"desc":{"en":"Claim the daily reward 30 days in a row","ru":"Получай ежедневную награду 30 дней подряд"},"icon":"3"},
"survivor_5min":{"name":{"en":"Survivor","ru":"Выживший"},
"desc":{"en":"Survive 5 minutes in survival mode","ru":"Выживи 5 минут в режиме выживания"},"icon":"Z"},
"survivor_10min":{"name":{"en":"Endurer","ru":"Стойкий"},
"desc":{"en":"Survive 10 minutes in survival mode","ru":"Выживи 10 минут в режиме выживания"},"icon":"Z"},
"survivor_20min":{"name":{"en":"Iron Will","ru":"Железная воля"},
"desc":{"en":"Survive 20 minutes in survival mode","ru":"Выживи 20 минут в режиме выживания"},"icon":"Z"},
"weapon_collector":{"name":{"en":"Gunsmith","ru":"Оружейник"},
"desc":{"en":"Buy 3 different weapons","ru":"Купи 3 разных оружия"},"icon":"W"},
"weapon_master":{"name":{"en":"Weapon Master","ru":"Мастер оружия"},
"desc":{"en":"Buy every weapon in the shop","ru":"Купи всё оружие в магазине"},"icon":"W"},
"plasma_fan":{"name":{"en":"Plasma Fan","ru":"Фанат плазмы"},
"desc":{"en":"Kill 100 enemies with the plasma gun","ru":"Убей 100 врагов из плазмы"},"icon":"P"},
"rocket_scientist":{"name":{"en":"Rocket Scientist","ru":"Ракетчик"},
"desc":{"en":"Kill 100 enemies with rockets","ru":"Убей 100 врагов ракетами"},"icon":"R"},
"shotgunner":{"name":{"en":"Shotgunner","ru":"Дробовик"},
"desc":{"en":"Kill 100 enemies with the shotgun","ru":"Убей 100 врагов из дробовика"},"icon":"S"},
"laser_eye":{"name":{"en":"Laser Eye","ru":"Лазерный глаз"},
"desc":{"en":"Kill 100 enemies with the laser","ru":"Убей 100 врагов лазером"},"icon":"L"},
"shield_absorb":{"name":{"en":"Shielded","ru":"Под щитом"},
"desc":{"en":"Absorb 100 damage with your shield","ru":"Поглоти 100 урона щитом"},"icon":"S"},
"no_damage_run":{"name":{"en":"Untouchable","ru":"Неприкасаемый"},
"desc":{"en":"Complete a level without taking any damage","ru":"Пройди уровень, не получив ни одного урона"},"icon":"U"},
"combo_50":{"name":{"en":"Combo 50","ru":"Комбо 50"},
"desc":{"en":"Kill 50 enemies without taking damage","ru":"Убей 50 врагов подряд без урона"},"icon":"C"},
"combo_100":{"name":{"en":"Combo 100","ru":"Комбо 100"},
"desc":{"en":"Kill 100 enemies without taking damage","ru":"Убей 100 врагов подряд без урона"},"icon":"C"},
}


def ach_name (ach_id ,lang ="en"):
    a =ACHIEVEMENTS .get (ach_id ,{})
    n =a .get ("name",{})
    if isinstance (n ,dict ):
        return n .get (lang ,n .get ("en",ach_id ))
    return str (n )


def ach_desc (ach_id ,lang ="en"):
    a =ACHIEVEMENTS .get (ach_id ,{})
    d =a .get ("desc",{})
    if isinstance (d ,dict ):
        return d .get (lang ,d .get ("en",""))
    return str (d )


def get_achievement_progress (ach_id ,data ):
    from game_data.skins import SKINS
    from game_data.weapons import WEAPONS
    kills =data .get ("total_kills",0 )
    bosses =data .get ("total_boss_kills",0 )
    earned =data .get ("total_coins_earned",0 )
    lvl =data .get ("campaign_level",1 )
    best_wave =data .get ("arcade_best_wave",0 )
    magnets =data .get ("total_magnets_used",0 )
    wingmen =data .get ("wingmen",0 )
    skins_count =len (data .get ("skins_owned",["default"]))
    daily =data .get ("daily_claims",0 )
    streak =data .get ("daily_streak",0 )
    surv =data .get ("survival_best_time",0 )
    weapons_owned =data .get ("weapons_owned",[0 ])
    kills_by_weapon =data .get ("kills_by_weapon",{})
    shield_absorbed =data .get ("total_shield_absorbed",0 )
    best_combo =data .get ("best_combo",0 )

    table ={
    "first_blood":(kills ,1 ),
    "hunter":(kills ,100 ),
    "exterminator":(kills ,1000 ),
    "sharpshooter":(kills ,5000 ),
    "annihilator":(kills ,10000 ),
    "legend_killer":(kills ,50000 ),
    "boss_slayer":(bosses ,1 ),
    "boss_master":(bosses ,10 ),
    "boss_legend":(bosses ,50 ),
    "boss_god":(bosses ,100 ),
    "rich":(earned ,10000 ),
    "millionaire":(earned ,100000 ),
    "collector":(earned ,1000000 ),
    "billionaire":(earned ,10000000 ),
    "level_10":(lvl ,11 ),
    "level_50":(lvl ,51 ),
    "level_100":(lvl ,101 ),
    "level_250":(lvl ,251 ),
    "level_500":(lvl ,501 ),
    "arcade_10":(best_wave ,10 ),
    "arcade_25":(best_wave ,25 ),
    "arcade_50":(best_wave ,50 ),
    "arcade_100":(best_wave ,100 ),
    "magnet_user":(magnets ,10 ),
    "magnet_master":(magnets ,100 ),
    "wingman_buyer":(wingmen ,2 ),
    "wingman_max":(
    min (data .get ("wingman_damage_lvl",1 ),5 )+
    min (data .get ("wingman_speed_lvl",1 ),5 ),10 ),
    "skin_collector":(skins_count ,5 ),
    "skin_maniac":(skins_count ,len (SKINS )),
    "daily_master":(daily ,10 ),
    "daily_legend":(daily ,50 ),
    "daily_streak_7":(streak ,7 ),
    "daily_streak_30":(streak ,30 ),
    "survivor_5min":(surv ,300 ),
    "survivor_10min":(surv ,600 ),
    "survivor_20min":(surv ,1200 ),
    "weapon_collector":(len (weapons_owned ),3 ),
    "weapon_master":(len (weapons_owned ),len (WEAPONS )),
    "plasma_fan":(kills_by_weapon .get ("1",0 ),100 ),
    "rocket_scientist":(kills_by_weapon .get ("2",0 ),100 ),
    "shotgunner":(kills_by_weapon .get ("3",0 ),100 ),
    "laser_eye":(kills_by_weapon .get ("4",0 ),100 ),
    "shield_absorb":(shield_absorbed ,100 ),
    "no_damage_run":(data .get ("no_damage_levels",0 ),1 ),
    "combo_50":(best_combo ,50 ),
    "combo_100":(best_combo ,100 ),
    }

    if ach_id =="max_upgrade":
        levels =[
        data .get ("damage_lvl",1 ),data .get ("fire_lvl",1 ),
        data .get ("speed_lvl",1 ),data .get ("hp_lvl",1 ),
        data .get ("bullet_lvl",1 ),data .get ("crit_lvl",1 ),
        data .get ("shield_lvl",1 ),
        ]
        for lv ,mx in zip (levels ,[10 ,10 ,10 ,10 ,3 ,5 ,10 ]):
            if lv >=mx :
                return (1 ,1 )
        return (0 ,1 )

    if ach_id =="full_power":
        levels =[
        data .get ("damage_lvl",1 ),data .get ("fire_lvl",1 ),
        data .get ("speed_lvl",1 ),data .get ("hp_lvl",1 ),
        data .get ("bullet_lvl",1 ),data .get ("crit_lvl",1 ),
        data .get ("shield_lvl",1 ),
        ]
        maxes =[10 ,10 ,10 ,10 ,3 ,5 ,10 ]
        done =sum (1 for lv ,mx in zip (levels ,maxes )if lv >=mx )
        return (done ,len (maxes ))

    return table .get (ach_id ,(0 ,0 ))


achievement_popups =[]


def unlock_achievement (ach_id ):
    data =load_data ()
    if "achievements"not in data :
        data ["achievements"]=[]
    if ach_id in data ["achievements"]:
        return False 
    if ach_id not in ACHIEVEMENTS :
        return False 
    data ["achievements"].append (ach_id )
    save_data (data )
    achievement_popups .append ({
    "id":ach_id ,
    "timer":4000.0 ,
    "icon":ACHIEVEMENTS [ach_id ]["icon"]
    })
    music_manager .play_sfx ("achievement")
    return True 


def check_achievements ():
    from game_data.skins import SKINS
    from game_data.weapons import WEAPONS
    data =load_data ()
    kills =data .get ("total_kills",0 )
    bosses =data .get ("total_boss_kills",0 )
    earned =data .get ("total_coins_earned",0 )
    lvl =data .get ("campaign_level",1 )
    best_wave =data .get ("arcade_best_wave",0 )
    magnets =data .get ("total_magnets_used",0 )
    wingmen =data .get ("wingmen",0 )
    skins_count =len (data .get ("skins_owned",["default"]))
    daily =data .get ("daily_claims",0 )
    streak =data .get ("daily_streak",0 )
    surv =data .get ("survival_best_time",0 )

    if kills >=1 :unlock_achievement ("first_blood")
    if kills >=100 :unlock_achievement ("hunter")
    if kills >=1000 :unlock_achievement ("exterminator")
    if kills >=5000 :unlock_achievement ("sharpshooter")
    if kills >=10000 :unlock_achievement ("annihilator")
    if kills >=50000 :unlock_achievement ("legend_killer")
    if bosses >=1 :unlock_achievement ("boss_slayer")
    if bosses >=10 :unlock_achievement ("boss_master")
    if bosses >=50 :unlock_achievement ("boss_legend")
    if bosses >=100 :unlock_achievement ("boss_god")
    if earned >=10000 :unlock_achievement ("rich")
    if earned >=100000 :unlock_achievement ("millionaire")
    if earned >=1000000 :unlock_achievement ("collector")
    if earned >=10000000 :unlock_achievement ("billionaire")
    if lvl >10 :unlock_achievement ("level_10")
    if lvl >50 :unlock_achievement ("level_50")
    if lvl >100 :unlock_achievement ("level_100")
    if lvl >250 :unlock_achievement ("level_250")
    if lvl >500 :unlock_achievement ("level_500")
    if best_wave >=10 :unlock_achievement ("arcade_10")
    if best_wave >=25 :unlock_achievement ("arcade_25")
    if best_wave >=50 :unlock_achievement ("arcade_50")
    if best_wave >=100 :unlock_achievement ("arcade_100")
    if magnets >=10 :unlock_achievement ("magnet_user")
    if magnets >=100 :unlock_achievement ("magnet_master")
    if wingmen >=2 :unlock_achievement ("wingman_buyer")
    if (data .get ("wingman_damage_lvl",1 )>=5 and 
    data .get ("wingman_speed_lvl",1 )>=5 ):
        unlock_achievement ("wingman_max")
    all_upgrades_max =(
    data .get ("damage_lvl",1 )>=10 and 
    data .get ("fire_lvl",1 )>=10 and 
    data .get ("speed_lvl",1 )>=10 and 
    data .get ("hp_lvl",1 )>=10 and 
    data .get ("bullet_lvl",1 )>=3 and 
    data .get ("crit_lvl",1 )>=5 and 
    data .get ("shield_lvl",1 )>=10 
    )
    any_upgrade_max =(
    data .get ("damage_lvl",1 )>=10 or 
    data .get ("fire_lvl",1 )>=10 or 
    data .get ("speed_lvl",1 )>=10 or 
    data .get ("hp_lvl",1 )>=10 or 
    data .get ("bullet_lvl",1 )>=3 or 
    data .get ("crit_lvl",1 )>=5 or 
    data .get ("shield_lvl",1 )>=10 or 
    data .get ("wingman_damage_lvl",1 )>=5 or 
    data .get ("wingman_speed_lvl",1 )>=5 
    )
    if any_upgrade_max :unlock_achievement ("max_upgrade")
    if all_upgrades_max :unlock_achievement ("full_power")
    if skins_count >=5 :unlock_achievement ("skin_collector")
    if skins_count >=len (SKINS ):unlock_achievement ("skin_maniac")
    if daily >=10 :unlock_achievement ("daily_master")
    if daily >=50 :unlock_achievement ("daily_legend")
    if streak >=7 :unlock_achievement ("daily_streak_7")
    if streak >=30 :unlock_achievement ("daily_streak_30")
    if surv >=300 :unlock_achievement ("survivor_5min")
    if surv >=600 :unlock_achievement ("survivor_10min")
    if surv >=1200 :unlock_achievement ("survivor_20min")
    weapons_owned =data .get ("weapons_owned",[0 ])
    if len (weapons_owned )>=3 :unlock_achievement ("weapon_collector")
    if len (weapons_owned )>=len (WEAPONS ):unlock_achievement ("weapon_master")
    kills_by_weapon =data .get ("kills_by_weapon",{})
    if kills_by_weapon .get ("1",0 )>=100 :unlock_achievement ("plasma_fan")
    if kills_by_weapon .get ("2",0 )>=100 :unlock_achievement ("rocket_scientist")
    if kills_by_weapon .get ("3",0 )>=100 :unlock_achievement ("shotgunner")
    if kills_by_weapon .get ("4",0 )>=100 :unlock_achievement ("laser_eye")
    if data .get ("total_shield_absorbed",0 )>=100 :
        unlock_achievement ("shield_absorb")
    if data .get ("best_combo",0 )>=50 :unlock_achievement ("combo_50")
    if data .get ("best_combo",0 )>=100 :unlock_achievement ("combo_100")
    if data .get ("no_damage_levels",0 )>=1 :
        unlock_achievement ("no_damage_run")
