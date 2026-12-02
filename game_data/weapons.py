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


WEAPONS ={
0 :{"name":{"en":"Standard","ru":"Стандартное"},"desc":{"en":"Basic bullets","ru":"Обычные пули"},"price":0 ,"color":(255 ,200 ,50 )},
1 :{"name":{"en":"Plasma","ru":"Плазма"},"desc":{"en":"Pierces enemies","ru":"Пробивает врагов"},"price":2000 ,"color":(255 ,100 ,255 )},
2 :{"name":{"en":"Rockets","ru":"Ракеты"},"desc":{"en":"Homing rockets","ru":"Самонаводящиеся"},"price":3500 ,"color":(255 ,180 ,0 )},
3 :{"name":{"en":"Shotgun","ru":"Дробовик"},"desc":{"en":"5 pellets, short range","ru":"5 дробин, близко"},"price":2500 ,"color":(255 ,150 ,100 )},
4 :{"name":{"en":"Laser","ru":"Лазер"},"desc":{"en":"Continuous beam","ru":"Непрерывный луч"},"price":5000 ,"color":(255 ,50 ,50 )},
5 :{"name":{"en":"Rocket Volley","ru":"Ракетный залп"},"desc":{"en":"5 rockets, long reload","ru":"5 ракет, долгая перезарядка"},"price":6000 ,"color":(255 ,140 ,50 )},
6 :{"name":{"en":"Harpoon","ru":"Гарпун"},"desc":{"en":"Pierces 3 enemies","ru":"Пробивает 3 врагов"},"price":4500 ,"color":(120 ,220 ,255 )},
7 :{"name":{"en":"Triple Plasma","ru":"Тройная плазма"},"desc":{"en":"3 plasma bolts","ru":"3 плазменных заряда"},"price":5500 ,"color":(200 ,120 ,255 )},
8 :{"name":{"en":"Pellet Storm","ru":"Шторм дроби"},"desc":{"en":"8 pellets, wide spread","ru":"8 дробин, широко"},"price":5000 ,"color":(255 ,170 ,90 )},
9 :{"name":{"en":"Plasma Fan","ru":"Плазменный веер"},"desc":{"en":"Wide plasma burst","ru":"Широкий плазменный залп"},"price":4000 ,"color":(255 ,120 ,255 )},
10 :{"name":{"en":"Harpoon Volley","ru":"Гарпунный залп"},"desc":{"en":"Piercing rocket salvo","ru":"Пробивной ракетный залп"},"price":4500 ,"color":(120 ,220 ,255 )},
11 :{"name":{"en":"Pellet Beam","ru":"Дробь-луч"},"desc":{"en":"Beam with pellet edge","ru":"Луч с дробью по краям"},"price":5000 ,"color":(255 ,90 ,90 )},
12 :{"name":{"en":"Carpet","ru":"Ковёр"},"desc":{"en":"Seven homing shots","ru":"Семь самонаводящихся снарядов"},"price":5500 ,"color":(255 ,200 ,80 )},
}


def weapon_name (wid ,lang ="en"):
    w =WEAPONS .get (wid ,{})
    n =w .get ("name",{})
    if isinstance (n ,dict ):
        return n .get (lang ,n .get ("en",str (wid )))
    return str (n )


def weapon_desc (wid ,lang ="en"):
    w =WEAPONS .get (wid ,{})
    d =w .get ("desc",{})
    if isinstance (d ,dict ):
        return d .get (lang ,d .get ("en",""))
    return str (d )


def weapon_color (wid ):
    return WEAPONS .get (wid ,{}).get ("color",(255 ,200 ,50 ))


HYBRID_PARENTS ={9 :3 ,10 :5 ,11 :4 ,12 :7 }
HYBRID_BONUS =1.35 

MAX_WEAPON_LEVEL =5 


def weapon_up_lvl (data ,wid ):
    return int (data .get ("weapon_up_lvls",{}).get (str (wid ),1 ))


def weapon_damage_mult (data ,wid ):
    return 1.0 +0.12 *(weapon_up_lvl (data ,wid )-1 )


def weapon_reload_mult (data ,wid ):
    return 1.0 +0.05 *(weapon_up_lvl (data ,wid )-1 )


def weapon_upgrade_price (wid ,lvl ):
    base =WEAPONS .get (wid ,{}).get ("price",0 )
    return max (200 ,int (base *0.3 ))*max (1 ,lvl )


MODIFIERS ={
"ricochet":{
"name":{"en":"Ricochet","ru":"Рикошет"},
"desc":{"en":"Bullets bounce off the walls","ru":"Пули отражаются от стен"},
"color":(0 ,220 ,255 ),
},
"explosive":{
"name":{"en":"Explosive","ru":"Взрывные"},
"desc":{"en":"Kills damage nearby enemies","ru":"Убийства бьют по соседним"},
"color":(255 ,140 ,40 ),
},
"extra_wingman":{
"name":{"en":"Escort","ru":"Эскорт"},
"desc":{"en":"+1 wingman for the run","ru":"+1 ведомый на забег"},
"color":(0 ,255 ,160 ),
},
"more_damage":{
"name":{"en":"Overcharge","ru":"Перегрузка"},
"desc":{"en":"+25% damage","ru":"+25% урона"},
"color":(255 ,80 ,120 ),
},
"rapid_fire":{
"name":{"en":"Rapid Fire","ru":"Скорострельность"},
"desc":{"en":"+15% fire rate","ru":"+15% скорости стрельбы"},
"color":(255 ,230 ,90 ),
},
"repair":{
"name":{"en":"Repair","ru":"Ремонт"},
"desc":{"en":"Restore HP and shield","ru":"Восстанавливает HP и щит"},
"color":(140 ,255 ,140 ),
},
}


def modifier_name (mid ,lang ="en"):
    m =MODIFIERS .get (mid ,{})
    n =m .get ("name",{})
    return n .get (lang ,n .get ("en",mid ))


def modifier_desc (mid ,lang ="en"):
    m =MODIFIERS .get (mid ,{})
    d =m .get ("desc",{})
    return d .get (lang ,d .get ("en",""))
