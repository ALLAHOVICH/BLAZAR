import math
import random
import os
import sys
import copy
import json
import shutil
import time
import datetime

import pygame

import settings
from settings import *
from localization import *
from localization import T
from settings import COLOR_THEMES


BASE_DIR = os.path.dirname(sys.executable) if getattr(sys, 'frozen', False) else os.path.dirname(os.path.abspath(__file__))

if os.name == "nt":
    SAVE_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "BLAZAR")
else:
    SAVE_DIR = os.path.join(os.path.expanduser("~"), ".blazar")

SAVE_FILE = os.path.join(SAVE_DIR, "save.json")
LEGACY_SAVE_FILE = os.path.join(BASE_DIR, "save.json")
BACKUP_DIR = os.path.join(SAVE_DIR, "backups")
LOGS_DIR = os.path.join(SAVE_DIR, "logs")
SCREENSHOTS_DIR = os.path.join(SAVE_DIR, "screenshots")
CRASH_DIR = os.path.join(SAVE_DIR, "crashes")

SAVE_FILES = {
    "profile.json": (
        "nickname", "language", "ship", "ships_owned", "ship_skin",
        "skins_owned", "hud_skin", "hud_skins_owned", "tutorial_done",
    ),
    "settings.json": (
        "fps_limit", "particle_quality", "show_fps", "color_theme",
        "music_volume", "sfx_volume",
    ),
    "progress.json": (
        "coins", "crystals", "damage", "shoot_delay", "bullet_speed",
        "bullet_count", "max_hp", "damage_lvl", "fire_lvl", "speed_lvl",
        "hp_lvl", "bullet_lvl", "crit_lvl", "crit_chance", "shield_lvl",
        "wingmen", "wingman_weapons_owned", "wingman_weapon_type",
        "wingman_damage_lvl", "wingman_speed_lvl", "weapons_owned",
        "weapon_slots", "active_slot", "weapon_up_lvls", "boss_wins", "campaign_level",
    ),
    "achievements.json": ("achievements",),
    "stats.json": (
        "total_kills", "total_boss_kills", "total_coins_earned",
        "total_magnets_used", "total_levels_completed", "arcade_best_wave",
        "arcade_best_score", "survival_best_time", "daily_claims",
        "last_daily_reward", "last_reward_time", "daily_streak",
        "kills_today", "coins_today", "levels_today", "kills_by_weapon",
        "total_shield_absorbed", "best_combo", "no_damage_levels",
    ),
    "misc.json": (),
}

KEY_TO_FILE = {k: name for name, keys in SAVE_FILES.items() for k in keys}
FILES = {name: os.path.join(SAVE_DIR, name) for name in SAVE_FILES}
USER_DIRS = (SAVE_DIR, BACKUP_DIR, LOGS_DIR, SCREENSHOTS_DIR, CRASH_DIR)

for _d in USER_DIRS:
    try:
        os.makedirs(_d, exist_ok=True)
    except OSError:
        pass

if not any(os.path.exists(p) for p in FILES.values()) and os.path.exists(LEGACY_SAVE_FILE):
    try:
        import shutil
        shutil.copy2(LEGACY_SAVE_FILE, SAVE_FILE)
    except OSError:
        pass


DEFAULT_DATA ={
"coins":0 ,"crystals":0 ,"damage":1 ,"shoot_delay":8 ,"bullet_speed":10 ,
"bullet_count":1 ,"max_hp":10 ,"damage_lvl":1 ,
"fire_lvl":1 ,"speed_lvl":1 ,"hp_lvl":1 ,"bullet_lvl":1 ,
"crit_lvl":1 ,"crit_chance":0.0 ,
"shield_lvl":1 ,
"wingman_weapons_owned":[0 ],
"wingman_weapon_type":0 ,
"boss_wins":0 ,"campaign_level":1 ,
"nickname":"You","language":"ru","wingmen":0 ,
"fps_limit":60 ,"particle_quality":"medium",
"show_fps":True ,"color_theme":"orange",
"achievements":[],
"ship_skin":"default",
"skins_owned":["default"],
"ship":"fighter",
"ships_owned":["fighter"],
"hud_skin":"default",
"hud_skins_owned":["default"],
"tutorial_done":False ,
"total_kills":0 ,
"total_boss_kills":0 ,
"total_coins_earned":0 ,
"total_magnets_used":0 ,
"total_levels_completed":0 ,
"arcade_best_wave":0 ,
"arcade_best_score":0 ,
"survival_best_time":0 ,
"daily_claims":0 ,
"music_volume":50 ,
"sfx_volume":70 ,
"last_daily_reward":0 ,
"last_reward_time":0 ,
"daily_streak":0 ,
"wingman_damage_lvl":1 ,
"wingman_speed_lvl":1 ,
"kills_today":0 ,
"coins_today":0 ,
"levels_today":0 ,
"weapons_owned":[0 ],
"weapon_up_lvls":{},
"weapon_slots":[0 ,-1 ,-1 ],
"active_slot":0 ,
"kills_by_weapon":{},
"total_shield_absorbed":0 ,
"best_combo":0 ,
"no_damage_levels":0 ,
}


_data_cache =None 


def _read_json (path ):
    try :
        with open (path ,"r",encoding ="utf-8")as f :
            payload =json .load (f )
        return payload if isinstance (payload ,dict )else {}
    except (OSError ,json .JSONDecodeError ,TypeError ,ValueError ):
        return {}


def _write_json (path ,payload ):
    with open (path ,"w",encoding ="utf-8")as f :
        json .dump (payload ,f ,ensure_ascii =False ,indent =2 )


def _ensure_dirs ():
    for _path in USER_DIRS :
        os .makedirs (_path ,exist_ok =True )


def migrate_single_file ():
    if not os .path .exists (SAVE_FILE ):
        return
    saved =_read_json (SAVE_FILE )
    for name ,keys in SAVE_FILES .items ():
        path =FILES [name ]
        if os .path .exists (path ):
            continue 
        _write_json (path ,{k :saved [k ]for k in keys if k in saved })
    misc ={k :v for k ,v in saved .items ()if k not in KEY_TO_FILE }
    if misc :
        merged =_read_json (FILES ["misc.json"])
        merged .update (misc )
        _write_json (FILES ["misc.json"],merged )
    try :
        os .makedirs (BACKUP_DIR ,exist_ok =True )
        shutil .move (SAVE_FILE ,os .path .join (BACKUP_DIR ,"save.json.bak"))
    except OSError :
        pass 


def reset_all ():
    global _data_cache 
    for path in list (FILES .values ())+[SAVE_FILE ]:
        try :
            os .remove (path )
        except OSError :
            pass 
    _data_cache =None 


migrate_single_file ()


PROTECTED_KEYS =("coins","crystals","damage","max_hp","weapon_up_lvls",
"weapons_owned","boss_wins","campaign_level","player_level","player_xp",
"skins_owned","ships_owned","wingmen","wingman_damage_lvl","wingman_speed_lvl",
"total_kills","total_boss_kills")


def load_data (force =False ):
    from game_data.skins import SHIPS
    global _data_cache 
    if _data_cache is not None and not force :
        return _data_cache 
    data =copy .deepcopy (DEFAULT_DATA )
    for name in SAVE_FILES :
        data .update (_read_json (FILES [name ]))
    if data .get ("language")not in T :
        data ["language"]="en"
    if data .get ("color_theme")not in COLOR_THEMES :
        data ["color_theme"]="orange"
    if data .get ("particle_quality")not in ("low","medium","high"):
        data ["particle_quality"]="medium"
    if data .get ("wingman_weapon_type")==4 :
        data ["wingman_weapon_type"]=0 
    if not isinstance (data .get ("weapon_up_lvls"),dict ):
        data ["weapon_up_lvls"]={}
    if 4 in data .get ("wingman_weapons_owned",[]):
        data ["wingman_weapons_owned"]=[w for w in data ["wingman_weapons_owned"]if w !=4 ]or [0 ]
    if not isinstance (data .get ("fps_limit"),int )or data ["fps_limit"]<0 or data ["fps_limit"]>260 :
        data ["fps_limit"]=60 
    if "weapon_slots"not in data or not isinstance (data ["weapon_slots"],list )or len (data ["weapon_slots"])!=3 :
        data ["weapon_slots"]=[0 ,-1 ,-1 ]
    if "active_slot"not in data :
        data ["active_slot"]=0 
    if not isinstance (data .get ("crystals"),int )or data ["crystals"]<0 :
        data ["crystals"]=0 
    if data .get ("ship")not in SHIPS :
        data ["ship"]="fighter"
    owned_ships =data .get ("ships_owned")
    if not isinstance (owned_ships ,list )or "fighter"not in owned_ships :
        data ["ships_owned"]=["fighter"]+[s for s in (owned_ships or [])if s in SHIPS and s !="fighter"]
    if data ["ship"]not in data ["ships_owned"]:
        data ["ship"]="fighter"
    _snap =data .get ("state_snapshot")
    if isinstance (_snap ,dict ):
        _diff =[k for k in _snap if data .get (k )!=_snap [k ]]
        if _diff :
            for k in _diff :
                data [k ]=_snap [k ]
            data ["_cheat_rollback"]=len (_diff )
    _data_cache =data 
    return _data_cache 


def save_data (d ):
    global _data_cache 
    d ["state_snapshot"]={k :copy .deepcopy (d .get (k ))for k in PROTECTED_KEYS}
    try :
        _ensure_dirs ()
        payloads ={name :{}for name in SAVE_FILES }
        for k ,v in d .items ():
            payloads [KEY_TO_FILE .get (k ,"misc.json")][k ]=v 
        for name ,payload in payloads .items ():
            _write_json (FILES [name ],payload )
        _data_cache =d 
        return True 
    except (OSError ,TypeError ,ValueError ):
        _data_cache =d 
        return False 


_kill_combo =0 


def reset_kill_combo ():
    global _kill_combo 
    _kill_combo =0 


def register_kill (data ,weapon_id =0 ,persist =True ):
    global _kill_combo 
    _kill_combo +=1 
    if _kill_combo >data .get ("best_combo",0 ):
        data ["best_combo"]=_kill_combo 
    data ["total_kills"]=data .get ("total_kills",0 )+1 
    data ["kills_today"]=data .get ("kills_today",0 )+1 
    if weapon_id :
        kills =data .get ("kills_by_weapon")
        if not isinstance (kills ,dict ):
            kills ={}
        key =str (int (weapon_id ))
        kills [key ]=kills .get (key ,0 )+1 
        data ["kills_by_weapon"]=kills 
    if persist :
        save_data (data )


CRYSTAL_DROPS =((1 ,50 ),(2 ,28 ),(3 ,14 ),(4 ,6 ),(5 ,2 ))


def roll_crystal_drop ():
    values =[value for value ,_ in CRYSTAL_DROPS ]
    weights =[weight for _ ,weight in CRYSTAL_DROPS ]
    return random .choices (values ,weights =weights ,k =1 )[0 ]
