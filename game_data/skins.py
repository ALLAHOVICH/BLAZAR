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
from settings import GOLD


SKIN_CATEGORIES =[
{"key":"common","name":{"en":"Common","ru":"Базовые"},"color":(180 ,180 ,200 )},
{"key":"rare","name":{"en":"Rare","ru":"Редкие"},"color":(80 ,160 ,255 )},
{"key":"epic","name":{"en":"Epic","ru":"Эпические"},"color":(180 ,80 ,255 )},
{"key":"mythic","name":{"en":"Mythic","ru":"Мифические"},"color":(255 ,60 ,180 )},
{"key":"legendary","name":{"en":"Legendary","ru":"Легендарные"},"color":(255 ,215 ,0 )},
]


SKINS ={
"default":{"name":{"en":"Standard","ru":"Стандарт"},"price":0 ,"main":None ,"light":None ,"category":"common"},
"crimson":{"name":{"en":"Crimson","ru":"Багровый"},"price":500 ,"main":(200 ,20 ,60 ),"light":(255 ,80 ,120 ),"category":"common"},
"emerald":{"name":{"en":"Emerald","ru":"Изумруд"},"price":750 ,"main":(20 ,200 ,80 ),"light":(100 ,255 ,150 ),"category":"common"},
"neon":{"name":{"en":"Neon","ru":"Неон"},"price":1200 ,"main":(0 ,255 ,200 ),"light":(255 ,0 ,200 ),"category":"common"},
"copper":{"name":{"en":"Copper","ru":"Медный"},"price":600 ,"main":(184 ,115 ,51 ),"light":(255 ,160 ,100 ),"category":"common"},
"navy":{"name":{"en":"Navy","ru":"Морской"},"price":800 ,"main":(0 ,50 ,120 ),"light":(50 ,150 ,255 ),"category":"common"},
"olive":{"name":{"en":"Olive","ru":"Оливковый"},"price":900 ,"main":(107 ,142 ,35 ),"light":(180 ,220 ,80 ),"category":"common"},
"slate":{"name":{"en":"Slate","ru":"Сланцевый"},"price":1000 ,"main":(70 ,80 ,90 ),"light":(130 ,140 ,150 ),"category":"common"},

"gold":{"name":{"en":"Golden","ru":"Золотой"},"price":1500 ,"main":(255 ,200 ,30 ),"light":(255 ,240 ,100 ),"category":"rare"},
"midnight":{"name":{"en":"Midnight","ru":"Полночь"},"price":1800 ,"main":(15 ,15 ,60 ),"light":(60 ,60 ,150 ),"category":"rare"},
"shadow":{"name":{"en":"Shadow","ru":"Тень"},"price":2000 ,"main":(60 ,60 ,90 ),"light":(120 ,120 ,160 ),"category":"rare"},
"lava":{"name":{"en":"Lava","ru":"Лава"},"price":2200 ,"main":(180 ,40 ,10 ),"light":(255 ,120 ,30 ),"category":"rare"},
"steel":{"name":{"en":"Steel","ru":"Сталь"},"price":1600 ,"main":(120 ,130 ,140 ),"light":(200 ,210 ,220 ),"category":"rare"},
"amethyst":{"name":{"en":"Amethyst","ru":"Аметист"},"price":1900 ,"main":(130 ,50 ,200 ),"light":(180 ,100 ,255 ),"category":"rare"},
"ruby":{"name":{"en":"Ruby","ru":"Рубин"},"price":2100 ,"main":(180 ,0 ,40 ),"light":(255 ,50 ,100 ),"category":"rare"},

"arctic":{"name":{"en":"Arctic","ru":"Арктика"},"price":2400 ,"main":(180 ,230 ,255 ),"light":(255 ,255 ,255 ),"category":"epic"},
"toxic":{"name":{"en":"Toxic","ru":"Токсичный"},"price":2500 ,"main":(100 ,255 ,0 ),"light":(200 ,255 ,100 ),"category":"epic"},
"royal":{"name":{"en":"Royal","ru":"Королевский"},"price":2800 ,"main":(120 ,40 ,200 ),"light":(200 ,120 ,255 ),"category":"epic"},
"frozen":{"name":{"en":"Frozen","ru":"Ледяной"},"price":3000 ,"main":(100 ,200 ,255 ),"light":(200 ,240 ,255 ),"category":"epic"},
"rust":{"name":{"en":"Rust","ru":"Ржавый"},"price":3200 ,"main":(140 ,70 ,30 ),"light":(200 ,120 ,60 ),"category":"epic"},
"sapphire":{"name":{"en":"Sapphire","ru":"Сапфир"},"price":2600 ,"main":(0 ,80 ,200 ),"light":(50 ,150 ,255 ),"category":"epic"},
"bronze":{"name":{"en":"Bronze","ru":"Бронза"},"price":2700 ,"main":(205 ,127 ,50 ),"light":(255 ,180 ,100 ),"category":"epic"},

"plasma":{"name":{"en":"Plasma","ru":"Плазма"},"price":3500 ,"main":(255 ,0 ,150 ),"light":(255 ,150 ,255 ),"category":"mythic"},
"cyber":{"name":{"en":"Cyber","ru":"Кибер"},"price":3800 ,"main":(0 ,220 ,120 ),"light":(120 ,255 ,200 ),"category":"mythic"},
"inferno":{"name":{"en":"Inferno","ru":"Адский"},"price":4000 ,"main":(255 ,80 ,0 ),"light":(255 ,180 ,50 ),"category":"mythic"},
"blood":{"name":{"en":"Blood","ru":"Кровавый"},"price":4200 ,"main":(120 ,0 ,0 ),"light":(220 ,30 ,30 ),"category":"mythic"},
"sand":{"name":{"en":"Sand","ru":"Песчаный"},"price":4500 ,"main":(210 ,180 ,120 ),"light":(255 ,230 ,180 ),"category":"mythic"},
"rainbow":{"name":{"en":"Rainbow","ru":"Радуга"},"price":5000 ,"main":(255 ,0 ,200 ),"light":(0 ,255 ,255 ),"category":"mythic"},
"ender":{"name":{"en":"Ender","ru":"Эндер"},"price":3600 ,"main":(20 ,60 ,50 ),"light":(0 ,200 ,150 ),"category":"mythic"},
"magma":{"name":{"en":"Magma","ru":"Магма"},"price":3900 ,"main":(200 ,50 ,0 ),"light":(255 ,100 ,0 ),"category":"mythic"},

"matrix":{"name":{"en":"Matrix","ru":"Матрица"},"price":5500 ,"main":(0 ,90 ,0 ),"light":(0 ,255 ,0 ),"category":"legendary"},
"aurora":{"name":{"en":"Aurora","ru":"Аврора"},"price":6000 ,"main":(100 ,255 ,200 ),"light":(200 ,150 ,255 ),"category":"legendary"},
"obsidian":{"name":{"en":"Obsidian","ru":"Обсидиан"},"price":6500 ,"main":(20 ,20 ,30 ),"light":(100 ,80 ,150 ),"category":"legendary"},
"void":{"name":{"en":"Void","ru":"Пустота"},"price":7500 ,"main":(30 ,0 ,60 ),"light":(150 ,0 ,200 ),"category":"legendary"},
"sakura":{"name":{"en":"Sakura","ru":"Сакура"},"price":8000 ,"main":(255 ,150 ,200 ),"light":(255 ,220 ,240 ),"category":"legendary"},
"quantum":{"name":{"en":"Quantum","ru":"Квант"},"price":10000 ,"main":(0 ,200 ,255 ),"light":(255 ,0 ,255 ),"category":"legendary"},
"omega":{"name":{"en":"Omega","ru":"Омега"},"price":15000 ,"main":(255 ,215 ,0 ),"light":(255 ,100 ,0 ),"category":"legendary"},
"celestial":{"name":{"en":"Celestial","ru":"Небесный"},"price":12000 ,"main":(255 ,255 ,150 ),"light":(200 ,200 ,255 ),"category":"legendary"},
"supernova":{"name":{"en":"Supernova","ru":"Сверхновая"},"price":18000 ,"main":(255 ,50 ,0 ),"light":(255 ,200 ,0 ),"category":"legendary"},
}


SHIPS ={
"fighter":{
"name":{"en":"Fighter","ru":"Истребитель"},
"desc":{"en":"Balanced hull, 3 slots","ru":"Сбалансированный корпус, 3 слота"},
"price":0 ,"hp":1.0 ,"damage":1.0 ,"fire":1.0 ,"bullet":1.0 ,"slots":3 ,
},
"scout":{
"name":{"en":"Scout","ru":"Разведчик"},
"desc":{"en":"Fast shots, fragile, 3 slots","ru":"Быстрые выстрелы, хрупкий, 3 слота"},
"price":4000 ,"hp":0.8 ,"damage":0.9 ,"fire":1.3 ,"bullet":1.35 ,"slots":3 ,
},
"tank":{
"name":{"en":"Bastion","ru":"Бастион"},
"desc":{"en":"Heavy armor, slow guns, 2 slots","ru":"Тяжёлая броня, медленные пушки, 2 слота"},
"price":12000 ,"hp":1.7 ,"damage":1.0 ,"fire":0.8 ,"bullet":0.9 ,"slots":2 ,
},
"gunship":{
"name":{"en":"Gunship","ru":"Штурмовик"},
"desc":{"en":"High damage, 3 slots","ru":"Высокий урон, 3 слота"},
"price":25000 ,"hp":1.2 ,"damage":1.35 ,"fire":0.9 ,"bullet":1.0 ,"slots":3 ,
},
}


def ship_name (ship_id ,lang ="en"):
    s =SHIPS .get (ship_id ,SHIPS ["fighter"])
    n =s .get ("name",{})
    return n .get (lang ,n .get ("en",ship_id ))


def ship_desc (ship_id ,lang ="en"):
    s =SHIPS .get (ship_id ,SHIPS ["fighter"])
    d =s .get ("desc",{})
    return d .get (lang ,d .get ("en",""))


def ship_slot_count (data ):
    return int (SHIPS .get (data .get ("ship","fighter"),SHIPS ["fighter"]).get ("slots",3 ))


def clamp_weapon_slots (data ,ship_id ):
    total =int (SHIPS .get (ship_id ,SHIPS ["fighter"]).get ("slots",3 ))
    slots =data .get ("weapon_slots",[0 ,-1 ,-1 ])
    for i in range (total ,3 ):
        slots [i ]=-1 
    data ["weapon_slots"]=slots 
    if data .get ("active_slot",0 )>=total :
        data ["active_slot"]=0 


def skin_name (skin_id ,lang ="en"):
    s =SKINS .get (skin_id ,{})
    n =s .get ("name",{})
    if isinstance (n ,dict ):
        return n .get (lang ,n .get ("en",skin_id ))
    return str (n )


def skins_in_category (category_key ):
    result =[sid for sid ,s in SKINS .items ()if s .get ("category")==category_key ]
    result .sort (key =lambda sid :SKINS [sid ].get ("price",0 ))
    return result 


def category_name (cat_key ,lang ="en"):
    for c in SKIN_CATEGORIES :
        if c ["key"]==cat_key :
            n =c ["name"]
            return n .get (lang ,n .get ("en",cat_key ))
    return cat_key 


def category_color (cat_key ):
    for c in SKIN_CATEGORIES :
        if c ["key"]==cat_key :
            return c ["color"]
    return (180 ,180 ,200 )


def skin_category (skin_id ):
    return SKINS .get (skin_id ,{}).get ("category","common")


HUD_SKINS ={
"default":{"name":{"en":"Standard","ru":"Стандарт"},"price":0 ,
"panel":None ,"accent":None ,"xp":None ,"coin":None },
"neon":{"name":{"en":"Neon","ru":"Неон"},"price":6 ,
"panel":(10 ,20 ,30 ),"accent":(0 ,210 ,255 ),
"xp":((0 ,120 ,255 ),(0 ,255 ,220 )),"coin":(0 ,255 ,200 )},
"crimson":{"name":{"en":"Crimson","ru":"Багровый"},"price":10 ,
"panel":(28 ,8 ,12 ),"accent":(255 ,60 ,90 ),
"xp":((160 ,20 ,40 ),(255 ,120 ,120 )),"coin":(255 ,160 ,120 )},
"gold":{"name":{"en":"Golden","ru":"Золотой"},"price":14 ,
"panel":(28 ,22 ,6 ),"accent":(255 ,205 ,60 ),
"xp":((200 ,140 ,20 ),(255 ,230 ,120 )),"coin":(255 ,225 ,120 )},
"matrix":{"name":{"en":"Matrix","ru":"Матрица"},"price":20 ,
"panel":(6 ,24 ,10 ),"accent":(0 ,255 ,90 ),
"xp":((0 ,140 ,50 ),(140 ,255 ,160 )),"coin":(120 ,255 ,140 )},
"void":{"name":{"en":"Void","ru":"Пустота"},"price":30 ,
"panel":(14 ,8 ,28 ),"accent":(170 ,90 ,255 ),
"xp":((90 ,40 ,200 ),(220 ,140 ,255 )),"coin":(200 ,170 ,255 )},
"ice":{"name":{"en":"Ice","ru":"Лёд"},"price":4 ,
"panel":(8 ,22 ,32 ),"accent":(120 ,220 ,255 ),
"xp":((40 ,120 ,200 ),(200 ,245 ,255 )),"coin":(170 ,235 ,255 )},
"ember":{"name":{"en":"Ember","ru":"Угли"},"price":8 ,
"panel":(26 ,10 ,4 ),"accent":(255 ,120 ,30 ),
"xp":((150 ,40 ,0 ),(255 ,210 ,90 )),"coin":(255 ,180 ,80 )},
"toxic":{"name":{"en":"Toxic","ru":"Токсин"},"price":12 ,
"panel":(10 ,26 ,6 ),"accent":(170 ,255 ,0 ),
"xp":((60 ,140 ,0 ),(220 ,255 ,120 )),"coin":(200 ,255 ,110 )},
"royal":{"name":{"en":"Royal","ru":"Королевский"},"price":16 ,
"panel":(12 ,10 ,34 ),"accent":(120 ,130 ,255 ),
"xp":((50 ,40 ,180 ),(190 ,200 ,255 )),"coin":(185 ,195 ,255 )},
"mono":{"name":{"en":"Mono","ru":"Моно"},"price":24 ,
"panel":(20 ,20 ,20 ),"accent":(200 ,200 ,200 ),
"xp":((90 ,90 ,90 ),(245 ,245 ,245 )),"coin":(235 ,235 ,235 )},
"cyber":{"name":{"en":"Cyber","ru":"Кибер"},"price":40 ,
"panel":(20 ,4 ,26 ),"accent":(255 ,40 ,200 ),
"xp":((0 ,200 ,220 ),(255 ,90 ,220 )),"coin":(255 ,140 ,230 )},
}


def hud_skin_name (skin_id ,lang ="en"):
    skin =HUD_SKINS .get (skin_id ,HUD_SKINS ["default"])
    name =skin .get ("name",{})
    return name .get (lang ,name .get ("en",skin_id ))


def hud_skin_colors (skin_id ,main_color ):
    skin =HUD_SKINS .get (skin_id ,HUD_SKINS ["default"])
    panel =skin .get ("panel")or (8 ,8 ,16 )
    accent =skin .get ("accent")or main_color 
    xp =skin .get ("xp")or ((150 ,50 ,255 ),(255 ,105 ,200 ))
    coin =skin .get ("coin")or GOLD 
    return panel ,accent ,xp ,coin 
