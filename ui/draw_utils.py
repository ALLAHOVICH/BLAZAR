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
from data_manager import load_data
from game_data.achievements import ach_desc, ach_name, achievement_popups
from game_data.skins import hud_skin_colors, hud_skin_name
from game_data.weapons import weapon_color
from localization import get_text
from settings import BLAZAR_YELLOW, DARK_GRAY, GOLD, HEIGHT, WHITE, WIDTH, font, frame_dt, screen, small_font


_TITLE_ART ={
"МАГАЗИН":"shop_ru","SHOP":"shop_en",
"ДОСТИЖЕНИЯ":"achievements_ru","ACHIEVEMENTS":"achievements_en",
"СКИНЫ":"skins_ru","SKINS":"skins_en",
"АНГАР":"hangar_ru","HANGAR":"hangar_en",
"НАСТРОЙКИ":"settings_ru","SETTINGS":"settings_en",
"ЕЖЕДНЕВНАЯ НАГРАДА":"daily_reward_ru","DAILY REWARD":"daily_reward_en",
}
_TITLE_CACHE ={}


def _title_surface (text ):
    key =_TITLE_ART .get (str (text ).strip ())
    if not key :
        return None 
    if key not in _TITLE_CACHE :
        _img =settings .load_image ("ui/titles/%s.png"%key )
        if _img is not None :
            _h =_img .get_height ()
            _nh =64 
            _img =pygame .transform .smoothscale (_img ,(max (1 ,int (_img .get_width ()*_nh /_h )),_nh ))
        _TITLE_CACHE [key ]=_img 
    return _TITLE_CACHE [key ]


def draw_centered (text ,font_obj ,color ,y ):
    art =_title_surface (text )
    if art is not None :
        rect =art .get_rect (center =(WIDTH //2 ,y ))
        settings .screen .blit (art ,rect )
        return rect 
    surf =font_obj .render (text ,True ,color )
    rect =surf .get_rect (center =(WIDTH //2 ,y ))
    settings.screen .blit (surf ,rect )
    return rect 


def draw_scroll_text (text ,font_obj ,color ,x ,y ,max_w ,speed =55 ):
    surf =font_obj .render (text ,True ,color )
    w =surf .get_width ()
    if w <=max_w :
        settings.screen .blit (surf ,(x +max_w -w ,y ))
        return w 
    gap =40 
    cycle =w +gap 
    offset =int ((pygame .time .get_ticks ()/1000.0 *speed )%cycle )
    prev =settings.screen .get_clip ()
    settings.screen .set_clip (pygame .Rect (x ,y ,max_w ,surf .get_height ()))
    settings.screen .blit (surf ,(x -offset ,y ))
    settings.screen .blit (surf ,(x -offset +cycle ,y ))
    settings.screen .set_clip (prev )
    return max_w 


def draw_weapon_icon (surface ,wid ,cx ,cy ,scale =1.0 ,max_size =None ):
    color =weapon_color (wid )
    names =("bullet","plasma","rocket","shotgun","laser","volley","harpoon","triple","storm")
    if 0 <=wid <len (names ):
        size =max (8 ,int (48 *scale ))
        if max_size is not None :
            size =max (8 ,min (size ,int (max_size )))
        icon =load_image ("sprites/weapons/%d_%s.png"%(wid ,names [wid ]),(size ,size ))
        if icon is not None :
            surface .blit (icon ,(int (cx )-size //2 ,int (cy )-size //2 ))
            return 
    if wid ==0 :
        pygame .draw .rect (surface ,color ,(cx -2 *scale ,cy -6 *scale ,4 *scale ,12 *scale ))
        pygame .draw .rect (surface ,BLAZAR_YELLOW ,(cx -1 *scale ,cy -4 *scale ,2 *scale ,8 *scale ))
    elif wid ==1 :
        pygame .draw .circle (surface ,(255 ,100 ,255 ),(int (cx ),int (cy )),int (6 *scale ))
        pygame .draw .circle (surface ,(255 ,255 ,255 ),(int (cx ),int (cy )),int (3 *scale ))
    elif wid ==2 :
        pygame .draw .polygon (surface ,color ,[
        (cx ,cy -8 *scale ),(cx -4 *scale ,cy +6 *scale ),
        (cx ,cy +2 *scale ),(cx +4 *scale ,cy +6 *scale )
        ])
        pygame .draw .circle (surface ,WHITE ,(int (cx ),int (cy -2 *scale )),int (2 *scale ))
    elif wid ==3 :
        for dx ,dy in [(-3 ,-3 ),(3 ,-3 ),(0 ,2 )]:
            pygame .draw .circle (surface ,color ,(int (cx +dx *scale ),int (cy +dy *scale )),int (3 *scale ))
            pygame .draw .circle (surface ,WHITE ,(int (cx +dx *scale ),int (cy +dy *scale )),int (1 *scale ))
    elif wid ==4 :
        pygame .draw .line (surface ,color ,(cx -6 *scale ,cy ),(cx +6 *scale ,cy ),int (4 *scale ))
        pygame .draw .line (surface ,WHITE ,(cx -6 *scale ,cy ),(cx +6 *scale ,cy ),int (1 *scale ))
    elif wid ==5 :
        for dx in (-4 ,0 ,4 ):
            pygame .draw .polygon (surface ,color ,[
            (cx +dx *scale ,cy -7 *scale ),(cx +dx *scale -2 *scale ,cy +4 *scale ),
            (cx +dx *scale +2 *scale ,cy +4 *scale )])
    elif wid ==6 :
        pygame .draw .line (surface ,color ,(cx ,cy +7 *scale ),(cx ,cy -7 *scale ),int (3 *scale ))
        pygame .draw .polygon (surface ,WHITE ,[(cx ,cy -8 *scale ),(cx -3 *scale ,cy -3 *scale ),(cx +3 *scale ,cy -3 *scale )])
    elif wid ==7 :
        for dx ,dy in ((-4 ,-2 ),(4 ,-2 ),(0 ,4 )):
            pygame .draw .circle (surface ,color ,(int (cx +dx *scale ),int (cy +dy *scale )),int (3 *scale ))
            pygame .draw .circle (surface ,WHITE ,(int (cx +dx *scale ),int (cy +dy *scale )),int (1 *scale ))
    elif wid ==8 :
        for dx ,dy in ((-6 ,-3 ),(-3 ,-7 ),(0 ,-9 ),(3 ,-7 ),(6 ,-3 )):
            pygame .draw .circle (surface ,color ,(int (cx +dx *scale ),int (cy +dy *scale )),int (2 *scale ))


def achievement_icon_kind (ach_id ):
    if ach_id .startswith ("boss"):
        return "crown"
    if ach_id in ("rich","millionaire","collector","billionaire"):
        return "coin"
    if ach_id .startswith ("level"):
        return "flag"
    if ach_id .startswith ("arcade"):
        return "wave"
    if ach_id .startswith ("magnet"):
        return "magnet"
    if ach_id .startswith ("wingman"):
        return "wing"
    if ach_id in ("max_upgrade","full_power"):
        return "bolt"
    if ach_id .startswith ("skin"):
        return "diamond"
    if ach_id .startswith ("daily"):
        return "calendar"
    if ach_id .startswith ("survivor"):
        return "clock"
    if ach_id in ("shield_absorb","no_damage_run"):
        return "shield"
    if ach_id .startswith ("combo"):
        return "bolt"
    if ach_id .startswith ("weapon")or ach_id in ("plasma_fan","rocket_scientist","shotgunner","laser_eye"):
        return "bullet"
    return "target"


def draw_achievement_icon (surf ,rect ,kind ,color ):
    cx ,cy =rect .centerx ,rect .centery 
    s =max (8 ,min (rect .width ,rect .height )//2 -8 )
    icon =load_image ("ui/badges/icons/%s.png"%kind ,(s *2 ,s *2 ))
    if icon is not None :
        tinted =icon .copy ()
        tinted .fill ((*color ,255 ),special_flags =pygame .BLEND_RGBA_MULT )
        surf .blit (tinted ,(cx -s ,cy -s ))
        return 
    light =tuple (min (255 ,c +70 )for c in color )
    dark =tuple (max (0 ,c -120 )for c in color )

    if kind =="target":
        pygame .draw .circle (surf ,color ,(cx ,cy ),s ,2 )
        pygame .draw .circle (surf ,light ,(cx ,cy ),max (2 ,s //2 ),2 )
        pygame .draw .circle (surf ,color ,(cx ,cy ),2 )
        pygame .draw .line (surf ,color ,(cx -s -3 ,cy ),(cx -s //2 ,cy ),2 )
        pygame .draw .line (surf ,color ,(cx +s //2 ,cy ),(cx +s +3 ,cy ),2 )
    elif kind =="crown":
        pts =[(cx -s ,cy +s ),(cx +s ,cy +s ),(cx +s ,cy -s //2 ),
        (cx +s //3 ,cy +s //3 ),(cx ,cy -s ),(cx -s //3 ,cy +s //3 ),
        (cx -s ,cy -s //2 )]
        pygame .draw .polygon (surf ,color ,pts )
        pygame .draw .polygon (surf ,dark ,pts ,1 )
    elif kind =="coin":
        pygame .draw .circle (surf ,color ,(cx ,cy ),s )
        pygame .draw .circle (surf ,dark ,(cx ,cy ),s ,2 )
        pygame .draw .circle (surf ,light ,(cx ,cy ),max (2 ,s -6 ),2 )
    elif kind =="flag":
        pygame .draw .line (surf ,color ,(cx -s //2 ,cy -s ),(cx -s //2 ,cy +s ),3 )
        pygame .draw .polygon (surf ,color ,[(cx -s //2 ,cy -s ),(cx +s ,cy -s //3 ),(cx -s //2 ,cy +s //4 )])
    elif kind =="wave":
        for k in range (3 ):
            r =s -k *3 
            pygame .draw .arc (surf ,light if k ==1 else color ,(cx -r ,cy -r //2 ,2 *r ,r ),3.5 ,5.9 ,2 )
    elif kind =="magnet":
        pygame .draw .rect (surf ,color ,(cx -s ,cy -s ,6 ,2 *s ),border_radius =3 )
        pygame .draw .rect (surf ,color ,(cx +s -6 ,cy -s ,6 ,2 *s ),border_radius =3 )
        pygame .draw .arc (surf ,color ,(cx -s ,cy -s ,2 *s ,2 *s ),3.14 ,6.28 ,6 )
        pygame .draw .rect (surf ,light ,(cx -s ,cy +s -5 ,6 ,5 ))
        pygame .draw .rect (surf ,light ,(cx +s -6 ,cy +s -5 ,6 ,5 ))
    elif kind =="wing":
        pygame .draw .polygon (surf ,color ,[(cx -s ,cy +s //2 ),(cx +s //4 ,cy ),(cx -s +4 ,cy -s //2 )])
        pygame .draw .polygon (surf ,light ,[(cx +s ,cy +s //2 ),(cx -s //4 ,cy ),(cx +s -4 ,cy -s //2 )])
    elif kind =="bolt":
        pts =[(cx +s //3 ,cy -s ),(cx -s //2 ,cy +2 ),(cx -s //10 ,cy +2 ),
        (cx -s //3 ,cy +s ),(cx +s //2 ,cy -2 ),(cx +s //10 ,cy -2 )]
        pygame .draw .polygon (surf ,color ,pts )
        pygame .draw .polygon (surf ,dark ,pts ,1 )
    elif kind =="diamond":
        pts =[(cx ,cy -s ),(cx +s ,cy ),(cx ,cy +s ),(cx -s ,cy )]
        pygame .draw .polygon (surf ,color ,pts )
        pygame .draw .polygon (surf ,light ,[(cx ,cy -s //2 ),(cx +s //2 ,cy ),(cx ,cy +s //2 ),(cx -s //2 ,cy )],2 )
    elif kind =="calendar":
        pygame .draw .rect (surf ,color ,(cx -s ,cy -s +4 ,2 *s ,2 *s -4 ),2 ,border_radius =3 )
        pygame .draw .line (surf ,color ,(cx -s ,cy -s +10 ),(cx +s ,cy -s +10 ),2 )
        pygame .draw .line (surf ,color ,(cx -s //2 ,cy -s ),(cx -s //2 ,cy -s +6 ),2 )
        pygame .draw .line (surf ,color ,(cx +s //2 ,cy -s ),(cx +s //2 ,cy -s +6 ),2 )
        for dx in (-s //3 ,0 ,s //3 ):
            pygame .draw .circle (surf ,light ,(cx +dx ,cy +4 ),2 )
    elif kind =="clock":
        pygame .draw .circle (surf ,color ,(cx ,cy ),s ,2 )
        pygame .draw .line (surf ,light ,(cx ,cy ),(cx ,cy -s +4 ),2 )
        pygame .draw .line (surf ,light ,(cx ,cy ),(cx +s //2 ,cy +2 ),2 )
    elif kind =="shield":
        pts =[(cx ,cy -s ),(cx +s ,cy -s //2 ),(cx +s //2 ,cy +s ),
        (cx -s //2 ,cy +s ),(cx -s ,cy -s //2 )]
        pygame .draw .polygon (surf ,color ,pts )
        pygame .draw .polygon (surf ,light ,[(cx ,cy -s //2 ),(cx +s //2 ,cy -s //4 ),
        (cx ,cy +s //2 ),(cx -s //2 ,cy -s //4 )],2 )
    elif kind =="bullet":
        pygame .draw .rect (surf ,color ,(cx -s //3 ,cy -s //2 ,2 *s //3 ,s ),border_radius =3 )
        pygame .draw .circle (surf ,color ,(cx ,cy -s //2 ),max (3 ,s //3 ))
        pygame .draw .line (surf ,light ,(cx ,cy -s //2 ),(cx ,cy +s //3 ),2 )


def draw_achievement_popups (screen ):
    if not achievement_popups :
        return 
    current_data =load_data ()
    current_lang =current_data .get ("language","en")
    base_x =WIDTH -400 
    base_y =HEIGHT -100 
    offset_y =0 
    for popup in achievement_popups [:]:
        popup ["timer"]-=frame_dt ()*(1000.0 /60.0 )
        alpha =255 
        slide =0 
        if popup ["timer"]>3500 :
            progress =(4000 -popup ["timer"])/500 
            alpha =int (255 *progress )
            slide =int (60 *(1 -progress ))
        elif popup ["timer"]<1000 :
            progress =popup ["timer"]/1000 
            alpha =int (255 *progress )
            slide =int (60 *(1 -progress ))
        alpha =max (0 ,min (255 ,alpha ))
        popup_w =380 
        popup_h =90 
        popup_x =base_x +slide 
        popup_y =base_y -offset_y -popup_h 
        pop_surf =pygame .Surface ((popup_w ,popup_h ),pygame .SRCALPHA )
        pygame .draw .rect (pop_surf ,(15 ,20 ,30 ,min (240 ,alpha )),(0 ,0 ,popup_w ,popup_h ),border_radius =6 )
        pygame .draw .rect (pop_surf ,(255 ,215 ,0 ,alpha ),(0 ,0 ,popup_w ,3 ))
        pygame .draw .rect (pop_surf ,(60 ,60 ,80 ,alpha ),(0 ,0 ,popup_w ,popup_h ),1 ,border_radius =6 )
        icon_bg =pygame .Surface ((70 ,70 ),pygame .SRCALPHA )
        pygame .draw .rect (icon_bg ,(30 ,30 ,50 ,alpha ),(0 ,0 ,70 ,70 ),border_radius =4 )
        pygame .draw .rect (icon_bg ,(255 ,215 ,0 ,alpha ),(0 ,0 ,70 ,70 ),2 ,border_radius =4 )
        draw_achievement_icon (icon_bg ,pygame .Rect (0 ,0 ,70 ,70 ),achievement_icon_kind (popup .get ("id","")),GOLD )
        icon_bg .set_alpha (alpha )
        pop_surf .blit (icon_bg ,(10 ,10 ))
        ach_id =popup .get ("id","")
        header =get_text ('achievement_unlocked',current_lang )
        title_surf =small_font .render (header ,True ,(255 ,215 ,0 ))
        title_surf .set_alpha (alpha )
        pop_surf .blit (title_surf ,(95 ,12 ))
        name_surf =font .render (ach_name (ach_id ,current_lang ),True ,WHITE )
        name_surf .set_alpha (alpha )
        pop_surf .blit (name_surf ,(95 ,34 ))
        desc_surf =small_font .render (ach_desc (ach_id ,current_lang ),True ,(170 ,170 ,190 ))
        desc_surf .set_alpha (alpha )
        pop_surf .blit (desc_surf ,(95 ,60 ))
        settings.screen .blit (pop_surf ,(popup_x ,popup_y ))
        offset_y +=popup_h +8 
        if popup ["timer"]<=0 :
            achievement_popups .remove (popup )


def draw_hud_preview (x ,y ,w ,h ,skin_id ,main_color ,lang ="en"):
    panel ,accent ,xp ,coin =hud_skin_colors (skin_id ,main_color )
    box =pygame .Rect (x ,y ,w ,h )
    pygame .draw .rect (settings.screen ,(15 ,15 ,25 ),box ,border_radius =8 )
    pygame .draw .rect (settings.screen ,accent ,box ,2 ,border_radius =8 )

    label =small_font .render (hud_skin_name (skin_id ,lang ),True ,WHITE )
    settings.screen .blit (label ,(x +12 ,y +10 ))

    strip =pygame .Surface ((w -24 ,58 ),pygame .SRCALPHA )
    for i in range (58 ):
        alpha =int (220 *(1 -i /58 ))
        pygame .draw .line (strip ,(*panel ,alpha ),(0 ,i ),(w -24 ,i ))
    pygame .draw .line (strip ,(*accent ,180 ),(0 ,56 ),(w -24 ,56 ),3 )

    pygame .draw .rect (strip ,(30 ,30 ,50 ),(10 ,8 ,110 ,12 ),border_radius =5 )
    pygame .draw .rect (strip ,(0 ,255 ,100 ),(12 ,10 ,70 ,8 ),border_radius =4 )
    pygame .draw .rect (strip ,(*accent ,80 ),(10 ,8 ,110 ,12 ),1 ,border_radius =5 )

    pygame .draw .rect (strip ,(30 ,30 ,50 ),(10 ,26 ,110 ,12 ),border_radius =5 )
    for i in range (70 ):
        t =i /69 
        col =(int (xp [0 ][0 ]+(xp [1 ][0 ]-xp [0 ][0 ])*t ),
        int (xp [0 ][1 ]+(xp [1 ][1 ]-xp [0 ][1 ])*t ),
        int (xp [0 ][2 ]+(xp [1 ][2 ]-xp [0 ][2 ])*t ))
        pygame .draw .line (strip ,col ,(12 +i ,28 ),(12 +i ,36 ))
    pygame .draw .rect (strip ,(*accent ,60 ),(10 ,26 ,110 ,12 ),1 ,border_radius =5 )

    for i in range (3 ):
        pygame .draw .rect (strip ,(20 ,20 ,30 ),(135 +i *26 ,8 ,22 ,22 ),border_radius =4 )
        pygame .draw .rect (strip ,accent if i ==0 else DARK_GRAY ,(135 +i *26 ,8 ,22 ,22 ),2 ,border_radius =4 )

    coin_txt =small_font .render ("1234",True ,coin )
    strip .blit (coin_txt ,(10 ,42 ))
    settings.screen .blit (strip ,(x +12 ,y +32 ))
