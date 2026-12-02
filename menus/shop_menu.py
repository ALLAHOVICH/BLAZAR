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
from effects.meteors import set_meteor_mode
from effects.particles import draw_all_fx, update_all_fx
from effects.weather import star_field
from game_data.achievements import check_achievements
from game_data.skins import HUD_SKINS, hud_skin_colors, hud_skin_name
from game_data.weapons import (MAX_WEAPON_LEVEL, WEAPONS, weapon_color, weapon_desc,
    weapon_name, weapon_up_lvl, weapon_upgrade_price)
from localization import format_number, get_text
from settings import BLACK, DARK_GRAY, GOLD, GRAY, HEIGHT, NEON_BLUE, NEON_GREEN, NEON_RED, ORANGE_DIM, WHITE, WIDTH, font, frame_dt, get_theme_color, huge_font, music_manager, screen, small_font, tick_fps, toggle_fullscreen
from ui.draw_utils import draw_achievement_popups, draw_centered, draw_hud_preview, draw_scroll_text, draw_weapon_icon


def shop_menu ():
    scroll_y =0 
    tab =0 
    selected_slot_edit =0 

    UPGRADES =[
    ("damage","damage","damage_lvl",10 ,100 ,"Урон"),
    ("fire","fire_rate","fire_lvl",10 ,120 ,"Скорость стрельбы"),
    ("speed","speed","speed_lvl",10 ,90 ,"Скорость пули"),
    ("hp","hp","hp_lvl",10 ,150 ,"Здоровье"),
    ("bullets","bullets","bullet_lvl",3 ,500 ,"Количество пуль"),
    ("crit","crit_chance","crit_lvl",5 ,300 ,"Крит. шанс"),
    ("shield","shield","shield_lvl",10 ,250 ,"Щит"),
    ]

    WINGMAN_UPGRADES =[
    ("wingman_damage_lvl","wingman_damage",5 ,200 ),
    ("wingman_speed_lvl","fire_rate",5 ,150 ),
    ]

    WINGMAN_WEAPONS ={
    0 :{"name":{"en":"Standard","ru":"Стандарт"},"desc":{"en":"Basic bullets","ru":"Обычные пули"},"price":0 },
    1 :{"name":{"en":"Plasma","ru":"Плазма"},"desc":{"en":"Piercing plasma","ru":"Пробивающая плазма"},"price":1500 },
    2 :{"name":{"en":"Rockets","ru":"Ракеты"},"desc":{"en":"Homing rockets","ru":"Самонаводящиеся"},"price":2500 },
    3 :{"name":{"en":"Shotgun","ru":"Дробовик"},"desc":{"en":"Spread pellets","ru":"Разброс дроби"},"price":2000 },
    5 :{"name":{"en":"Rocket Volley","ru":"Ракетный залп"},"desc":{"en":"3 rockets","ru":"3 ракеты"},"price":4500 },
    6 :{"name":{"en":"Harpoon","ru":"Гарпун"},"desc":{"en":"Piercing spear","ru":"Пробивающий гарпун"},"price":4000 },
    7 :{"name":{"en":"Triple Plasma","ru":"Тройная плазма"},"desc":{"en":"3 plasma bolts","ru":"3 плазменных заряда"},"price":5000 },
    8 :{"name":{"en":"Pellet Storm","ru":"Шторм дроби"},"desc":{"en":"8 pellets","ru":"8 дробин"},"price":4500 },
        }

    def recalc_stats (d ):
        dmg_lvl =d .get ("damage_lvl",1 )
        fire_lvl =d .get ("fire_lvl",1 )
        spd_lvl =d .get ("speed_lvl",1 )
        hp_lvl =d .get ("hp_lvl",1 )
        bul_lvl =d .get ("bullet_lvl",1 )
        crit_lvl =d .get ("crit_lvl",1 )
        d ["damage"]=1 +(dmg_lvl -1 )
        d ["shoot_delay"]=max (2 ,8 -(fire_lvl -1 ))
        d ["bullet_speed"]=10 +(spd_lvl -1 )*2 
        d ["max_hp"]=10 +(hp_lvl -1 )*3 
        d ["bullet_count"]=min (3 ,bul_lvl )
        d ["crit_chance"]=(crit_lvl -1 )*0.05 
        return d 

    max_scroll =0 

    while True :
        data =load_data ()
        lang =data .get ("language","en")
        main_color =get_theme_color (data .get ("color_theme","orange"),"main")
        settings.screen .fill (BLACK )
        set_meteor_mode ("menu")
        star_field .update (frame_dt ())
        star_field .draw ()
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")

        draw_centered (get_text ('shop',lang ),huge_font ,main_color ,30 )

        if data ["coins"]==-1 :
            coin_display =get_text ('unlimited',lang )
        else :
            coin_display =format_number (data ["coins"],lang )
        draw_scroll_text (f"{get_text ('coins',lang )}: {coin_display }",font ,GOLD ,WIDTH -300 ,30 ,290 )
        draw_scroll_text (f"{get_text ('crystals',lang )}: {format_number (data .get ('crystals',0 ),lang )}",font ,(140 ,220 ,255 ),WIDTH -300 ,52 ,290 )

        tab_w =160 
        tab_gap =10 
        tabs_total_w =4 *tab_w +3 *tab_gap 
        tabs_x =WIDTH //2 -tabs_total_w //2 
        tab_upg =pygame .Rect (tabs_x ,75 ,tab_w ,40 )
        tab_wm =pygame .Rect (tabs_x +tab_w +tab_gap ,75 ,tab_w ,40 )
        tab_wp =pygame .Rect (tabs_x +2 *(tab_w +tab_gap ),75 ,tab_w ,40 )
        tab_hud =pygame .Rect (tabs_x +3 *(tab_w +tab_gap ),75 ,tab_w ,40 )

        tab_labels =[
        (tab_upg ,get_text ('upgrades',lang ),0 ),
        (tab_wm ,get_text ('wingmen',lang ),1 ),
        (tab_wp ,"ОРУЖИЕ"if lang =="ru"else "WEAPONS",2 ),
        (tab_hud ,get_text ('hud_skins',lang ),3 ),
        ]
        for rect ,label ,idx in tab_labels :
            bg =main_color if tab ==idx else ORANGE_DIM 
            pygame .draw .rect (settings.screen ,bg ,rect ,border_radius =8 )
            pygame .draw .rect (settings.screen ,WHITE ,rect ,2 ,border_radius =8 )
            txt =font .render (label ,True ,WHITE )
            settings.screen .blit (txt ,(rect .centerx -txt .get_width ()//2 ,
            rect .centery -txt .get_height ()//2 ))

        click =False 
        mp =pygame .mouse .get_pos ()
        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return "exit"
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                click =True 
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_ESCAPE :
                    return "menu"
                if e .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                if e .key ==pygame .K_1 :
                    tab =0 ;scroll_y =0 
                elif e .key ==pygame .K_2 :
                    tab =1 ;scroll_y =0 
                elif e .key ==pygame .K_3 :
                    tab =2 ;scroll_y =0 
                elif e .key ==pygame .K_4 :
                    tab =3 ;scroll_y =0 
            if e .type ==pygame .MOUSEWHEEL :
                scroll_y -=e .y *30 

        max_scroll =0 
        if tab ==0 :
            max_scroll =max (0 ,len (UPGRADES )*75 -(HEIGHT -220 ))
        elif tab ==1 :
            max_scroll =max (0 ,(2 +len (WINGMAN_UPGRADES ))*90 -(HEIGHT -220 ))
        elif tab ==2 :
            max_scroll =max (0 ,len (WEAPONS )*90 +200 +len (WINGMAN_WEAPONS )*90 -(HEIGHT -350 ))
        else :
            max_scroll =max (0 ,len (HUD_SKINS )*90 -(HEIGHT -200 ))

        scroll_y =max (0 ,min (scroll_y ,max_scroll ))

        if click :
            if tab_upg .collidepoint (mp ):
                tab =0 ;scroll_y =0 
            elif tab_wm .collidepoint (mp ):
                tab =1 ;scroll_y =0 
            elif tab_wp .collidepoint (mp ):
                tab =2 ;scroll_y =0 
            elif tab_hud .collidepoint (mp ):
                tab =3 ;scroll_y =0 

        action =None 
        y =140 -scroll_y 

        if tab ==0 :
            for key ,label_key ,lvl_key ,max_lvl ,base_price ,_rus in UPGRADES :
                if y >-80 and y <HEIGHT -80 :
                    lvl =data .get (lvl_key ,1 )
                    b =pygame .Rect (WIDTH //2 -300 ,y ,600 ,65 )
                    pygame .draw .rect (settings.screen ,(25 ,25 ,40 ),b ,border_radius =8 )
                    pygame .draw .rect (settings.screen ,main_color ,b ,2 ,border_radius =8 )
                    if lvl_key =="crit_lvl":
                        label_text =f"{get_text ('crit_chance',lang )}  LVL {lvl }/{max_lvl }"
                    elif lvl_key =="shield_lvl":
                        label_text =f"{get_text ('shield',lang )}  LVL {lvl }/{max_lvl }"
                    else :
                        label_text =f"{get_text (label_key ,lang )}  LVL {lvl }/{max_lvl }"
                    label =font .render (label_text ,True ,WHITE )
                    settings.screen .blit (label ,(b .x +15 ,b .y +10 ))
                    if lvl >=max_lvl :
                        status =font .render ("MAX",True ,GOLD )
                        settings.screen .blit (status ,(b .x +15 ,b .y +35 ))
                    else :
                        price =base_price *lvl 
                        can_buy =data ["coins"]==-1 or data ["coins"]>=price 
                        price_color =GOLD if can_buy else NEON_RED 
                        price_surf =font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,price_color )
                        settings.screen .blit (price_surf ,(b .x +15 ,b .y +35 ))
                        btn =pygame .Rect (b .right -130 ,b .y +15 ,115 ,35 )
                        btn_color =NEON_GREEN if can_buy else GRAY 
                        pygame .draw .rect (settings.screen ,btn_color ,btn ,border_radius =6 )
                        btn_txt =small_font .render (get_text ('buy',lang ),True ,WHITE )
                        settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,btn .centery -btn_txt .get_height ()//2 ))
                        if click and btn .collidepoint (mp )and can_buy :
                            action =("upgrade",key ,lvl_key ,price )
                y +=75 
        elif tab ==1 :
            owned_wm =data .get ("wingmen",0 )
            wm_prices =[0 ,1000 ,5000 ]
            for i in range (1 ,3 ):
                if y >-100 and y <HEIGHT -80 :
                    b =pygame .Rect (WIDTH //2 -300 ,y ,600 ,80 )
                    pygame .draw .rect (settings.screen ,(25 ,25 ,40 ),b ,border_radius =8 )
                    pygame .draw .rect (settings.screen ,main_color ,b ,2 ,border_radius =8 )
                    if owned_wm >=i :
                        label =font .render (get_text ('wingman_owned',lang ).format (i ),True ,NEON_GREEN )
                        settings.screen .blit (label ,(b .x +15 ,b .y +15 ))
                    else :
                        label =font .render (get_text ('wingman_buy',lang ).format (i ),True ,WHITE )
                        settings.screen .blit (label ,(b .x +15 ,b .y +15 ))
                        price =wm_prices [i ]
                        can_buy =data ["coins"]==-1 or data ["coins"]>=price 
                        price_color =GOLD if can_buy else NEON_RED 
                        price_surf =font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,price_color )
                        settings.screen .blit (price_surf ,(b .x +15 ,b .y +45 ))
                        btn =pygame .Rect (b .right -130 ,b .y +22 ,115 ,35 )
                        btn_color =NEON_GREEN if can_buy else GRAY 
                        pygame .draw .rect (settings.screen ,btn_color ,btn ,border_radius =6 )
                        btn_txt =small_font .render (get_text ('buy',lang ),True ,WHITE )
                        settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,btn .centery -btn_txt .get_height ()//2 ))
                        if click and btn .collidepoint (mp )and can_buy :
                            action =("wingman",i ,price )
                y +=90 
            for lvl_key ,label_key ,max_lvl ,base_price in WINGMAN_UPGRADES :
                if y >-100 and y <HEIGHT -80 :
                    lvl =data .get (lvl_key ,1 )
                    b =pygame .Rect (WIDTH //2 -300 ,y ,600 ,80 )
                    pygame .draw .rect (settings.screen ,(25 ,25 ,40 ),b ,border_radius =8 )
                    pygame .draw .rect (settings.screen ,main_color ,b ,2 ,border_radius =8 )
                    label =font .render (f"{get_text (label_key ,lang )}  LVL {lvl }/{max_lvl }",True ,WHITE )
                    settings.screen .blit (label ,(b .x +15 ,b .y +15 ))
                    if lvl >=max_lvl :
                        status =font .render ("MAX",True ,GOLD )
                        settings.screen .blit (status ,(b .x +15 ,b .y +45 ))
                    else :
                        price =base_price *lvl 
                        can_buy =(data ["coins"]==-1 or data ["coins"]>=price )and owned_wm >0 
                        price_color =GOLD if can_buy else NEON_RED 
                        price_surf =font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,price_color )
                        settings.screen .blit (price_surf ,(b .x +15 ,b .y +45 ))
                        btn =pygame .Rect (b .right -130 ,b .y +22 ,115 ,35 )
                        btn_color =NEON_GREEN if can_buy else GRAY 
                        pygame .draw .rect (settings.screen ,btn_color ,btn ,border_radius =6 )
                        btn_txt =small_font .render (get_text ('buy',lang ),True ,WHITE )
                        settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,btn .centery -btn_txt .get_height ()//2 ))
                        if click and btn .collidepoint (mp )and can_buy :
                            action =("upgrade",None ,lvl_key ,price )
                y +=90 
        elif tab ==2 :
            owned_wp =data .get ("weapons_owned",[0 ])
            current_slots =data .get ("weapon_slots",[0 ,-1 ,-1 ])

            slot_size =60 
            slot_gap =15 
            total_w =3 *slot_size +2 *slot_gap 
            start_x =WIDTH //2 -total_w //2 
            slot_y =130 

            for i in range (3 ):
                sx =start_x +i *(slot_size +slot_gap )
                rect =pygame .Rect (sx ,slot_y ,slot_size ,slot_size )

                is_editing =(i ==selected_slot_edit )
                bg_col =(40 ,40 ,60 )if is_editing else (20 ,20 ,30 )
                border_col =main_color if is_editing else DARK_GRAY 

                pygame .draw .rect (settings.screen ,bg_col ,rect ,border_radius =8 )
                pygame .draw .rect (settings.screen ,border_col ,rect ,3 ,border_radius =8 )

                num_surf =small_font .render (str (i +1 ),True ,WHITE if is_editing else GRAY )
                settings.screen .blit (num_surf ,(sx +5 ,slot_y +5 ))

                wid =current_slots [i ]
                if wid !=-1 :
                    draw_weapon_icon (settings.screen ,wid ,sx +slot_size //2 ,slot_y +slot_size //2 +8 ,scale =1.5 ,max_size =slot_size -16 )
                    w_color =weapon_color (wid )
                    name_txt =small_font .render (weapon_name (wid ,lang ),True ,w_color )
                    settings.screen .blit (name_txt ,(sx +slot_size //2 -name_txt .get_width ()//2 ,slot_y +slot_size +5 ))

                if click and rect .collidepoint (mp ):
                    selected_slot_edit =i 

            list_y =230 -scroll_y 

            for wid in sorted (WEAPONS .keys ()):
                w =WEAPONS [wid ]
                if list_y >-100 and list_y <HEIGHT -80 :
                    b =pygame .Rect (WIDTH //2 -320 ,list_y ,640 ,80 )
                    is_owned =wid in owned_wp 

                    pygame .draw .rect (settings.screen ,(25 ,25 ,35 ),b ,border_radius =8 )
                    pygame .draw .rect (settings.screen ,GRAY ,b ,2 ,border_radius =8 )

                    draw_weapon_icon (settings.screen ,wid ,b .x +40 ,b .centery ,scale =1.5 )

                    name_text =weapon_name (wid ,lang )
                    if is_owned :
                        name_text =f"{name_text }  {weapon_up_lvl (data ,wid )}/{MAX_WEAPON_LEVEL }"
                    name_surf =font .render (name_text ,True ,WHITE )
                    settings.screen .blit (name_surf ,(b .x +75 ,b .y +10 ))
                    desc_surf =small_font .render (weapon_desc (wid ,lang ),True ,(200 ,200 ,220 ))
                    settings.screen .blit (desc_surf ,(b .x +75 ,b .y +40 ))

                    if is_owned :
                        current_slot_for_this =-1 
                        for slot_i in range (3 ):
                            if current_slots [slot_i ]==wid :
                                current_slot_for_this =slot_i 
                                break 

                        up_lvl =weapon_up_lvl (data ,wid )
                        if up_lvl <MAX_WEAPON_LEVEL :
                            up_btn =pygame .Rect (b .right -360 ,b .y +22 ,150 ,36 )
                            up_price =weapon_upgrade_price (wid ,up_lvl )
                            can_up =data ["coins"]==-1 or data ["coins"]>=up_price 
                            pygame .draw .rect (settings.screen ,(30 ,60 ,90 )if can_up else (60 ,30 ,30 ),up_btn ,border_radius =6 )
                            pygame .draw .rect (settings.screen ,NEON_BLUE if can_up else NEON_RED ,up_btn ,2 ,border_radius =6 )
                            up_txt =small_font .render (f"+{format_number (up_price ,lang )} {get_text ('coins',lang ).lower ()}",True ,WHITE if can_up else (220 ,150 ,150 ))
                            settings.screen .blit (up_txt ,(up_btn .centerx -up_txt .get_width ()//2 ,up_btn .centery -up_txt .get_height ()//2 ))
                            if click and up_btn .collidepoint (mp )and can_up :
                                action =("upgrade_weapon",wid )
                        else :
                            max_txt =small_font .render ("MAX",True ,GOLD )
                            settings.screen .blit (max_txt ,(b .right -340 ,b .y +30 ))
                        btn =pygame .Rect (b .right -180 ,b .y +22 ,160 ,36 )
                        if current_slot_for_this ==selected_slot_edit :
                            pygame .draw .rect (settings.screen ,(30 ,70 ,30 ),btn ,border_radius =6 )
                            pygame .draw .rect (settings.screen ,NEON_GREEN ,btn ,2 ,border_radius =6 )
                            st =small_font .render ("УЖЕ В СЛОТЕ",True ,NEON_GREEN )
                            settings.screen .blit (st ,(btn .centerx -st .get_width ()//2 ,btn .centery -st .get_height ()//2 ))
                        else :
                            pygame .draw .rect (settings.screen ,main_color ,btn ,border_radius =6 )
                            st =small_font .render ("ПОЛОЖИТЬ В СЛОТ",True ,WHITE )
                            settings.screen .blit (st ,(btn .centerx -st .get_width ()//2 ,btn .centery -st .get_height ()//2 ))
                            if click and btn .collidepoint (mp ):
                                action =("assign_slot",wid ,selected_slot_edit )
                    else :
                        btn =pygame .Rect (b .right -150 ,b .y +22 ,135 ,36 )
                        price =w ["price"]
                        can_buy =data ["coins"]==-1 or data ["coins"]>=price 
                        if can_buy :
                            pygame .draw .rect (settings.screen ,GOLD ,btn ,border_radius =6 )
                            price_txt =small_font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,BLACK )
                        else :
                            pygame .draw .rect (settings.screen ,NEON_RED ,btn ,border_radius =6 )
                            price_txt =small_font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,WHITE )
                        settings.screen .blit (price_txt ,(btn .centerx -price_txt .get_width ()//2 ,btn .centery -price_txt .get_height ()//2 ))
                        if click and btn .collidepoint (mp )and can_buy :
                            action =("buy_weapon",wid ,price )
                list_y +=90 

            list_y +=10 
            header =font .render ("ОРУЖИЕ ВЕДОМЫХ"if lang =="ru"else "WINGMEN WEAPONS",True ,NEON_BLUE )
            settings.screen .blit (header ,(WIDTH //2 -header .get_width ()//2 ,list_y ))
            list_y +=40 

            owned_ww =data .get ("wingman_weapons_owned",[0 ])
            current_ww =data .get ("wingman_weapon_type",0 )

            for wid ,w in WINGMAN_WEAPONS .items ():
                if list_y >-100 and list_y <HEIGHT -80 :
                    b =pygame .Rect (WIDTH //2 -320 ,list_y ,640 ,80 )
                    is_owned =wid in owned_ww 

                    pygame .draw .rect (settings.screen ,(25 ,25 ,35 ),b ,border_radius =8 )
                    pygame .draw .rect (settings.screen ,GRAY ,b ,2 ,border_radius =8 )

                    draw_weapon_icon (settings.screen ,wid ,b .x +40 ,b .centery ,scale =1.5 )

                    name_surf =font .render (w ["name"][lang ],True ,WHITE )
                    settings.screen .blit (name_surf ,(b .x +75 ,b .y +10 ))
                    desc_surf =small_font .render (w ["desc"][lang ],True ,(200 ,200 ,220 ))
                    settings.screen .blit (desc_surf ,(b .x +75 ,b .y +40 ))

                    if not is_owned :
                        btn =pygame .Rect (b .right -150 ,b .y +22 ,135 ,36 )
                        price =w ["price"]
                        can_buy =data ["coins"]==-1 or data ["coins"]>=price 
                        if can_buy :
                            pygame .draw .rect (settings.screen ,GOLD ,btn ,border_radius =6 )
                            price_txt =small_font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,BLACK )
                        else :
                            pygame .draw .rect (settings.screen ,NEON_RED ,btn ,border_radius =6 )
                            price_txt =small_font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",True ,WHITE )
                        settings.screen .blit (price_txt ,(btn .centerx -price_txt .get_width ()//2 ,btn .centery -price_txt .get_height ()//2 ))
                        if click and btn .collidepoint (mp )and can_buy :
                            action =("buy_wingman_weapon",wid ,price )
                    else :
                        if current_ww ==wid :
                            st =small_font .render ("ВЫБРАНО",True ,NEON_GREEN )
                            settings.screen .blit (st ,(b .right -150 ,b .y +30 ))
                        else :
                            btn =pygame .Rect (b .right -150 ,b .y +22 ,135 ,36 )
                            pygame .draw .rect (settings.screen ,main_color ,btn ,border_radius =6 )
                            st =small_font .render ("ВЫБРАТЬ",True ,WHITE )
                            settings.screen .blit (st ,(btn .centerx -st .get_width ()//2 ,btn .centery -st .get_height ()//2 ))
                            if click and btn .collidepoint (mp ):
                                action =("select_wingman_weapon",wid )
                list_y +=90 
        else :
            owned_hud =data .get ("hud_skins_owned",["default"])
            current_hud =data .get ("hud_skin","default")
            preview_sid =current_hud 
            for sid ,skin in HUD_SKINS .items ():
                if y >-100 and y <HEIGHT -80 :
                    b =pygame .Rect (WIDTH //2 -320 ,y ,640 ,80 )
                    hovered =b .collidepoint (mp )
                    if hovered :
                        preview_sid =sid 
                    pygame .draw .rect (settings.screen ,(25 ,25 ,35 ),b ,border_radius =8 )
                    pygame .draw .rect (settings.screen ,(120 ,120 ,160 )if hovered else GRAY ,b ,2 ,border_radius =8 )

                    p_col ,a_col ,x_col ,c_col =hud_skin_colors (sid ,main_color )
                    pygame .draw .rect (settings.screen ,p_col ,(b .x +20 ,b .y +22 ,36 ,36 ),border_radius =6 )
                    pygame .draw .rect (settings.screen ,a_col ,(b .x +20 ,b .y +22 ,36 ,36 ),2 ,border_radius =6 )
                    pygame .draw .rect (settings.screen ,c_col ,(b .x +26 ,b .y +28 ,24 ,6 ),border_radius =3 )
                    pygame .draw .rect (settings.screen ,x_col [0 ],(b .x +26 ,b .y +40 ,11 ,10 ))
                    pygame .draw .rect (settings.screen ,x_col [1 ],(b .x +39 ,b .y +40 ,11 ,10 ))

                    name_surf =font .render (hud_skin_name (sid ,lang ),True ,WHITE )
                    settings.screen .blit (name_surf ,(b .x +75 ,b .y +26 ))

                    if sid in owned_hud :
                        if sid ==current_hud :
                            st =small_font .render ("ВЫБРАНО"if lang =="ru"else "EQUIPPED",True ,NEON_GREEN )
                            settings.screen .blit (st ,(b .right -150 ,b .y +30 ))
                        else :
                            btn =pygame .Rect (b .right -150 ,b .y +22 ,135 ,36 )
                            pygame .draw .rect (settings.screen ,main_color ,btn ,border_radius =6 )
                            st =small_font .render ("ВЫБРАТЬ"if lang =="ru"else "EQUIP",True ,WHITE )
                            settings.screen .blit (st ,(btn .centerx -st .get_width ()//2 ,btn .centery -st .get_height ()//2 ))
                            if click and btn .collidepoint (mp ):
                                action =("select_hud_skin",sid )
                    else :
                        btn =pygame .Rect (b .right -150 ,b .y +22 ,135 ,36 )
                        price =skin ["price"]
                        can_buy =data .get ("crystals",0 )>=price 
                        if can_buy :
                            pygame .draw .rect (settings.screen ,(140 ,220 ,255 ),btn ,border_radius =6 )
                            price_txt =small_font .render (f"{format_number (price ,lang )} {get_text ('crystals',lang ).lower ()}",True ,BLACK )
                        else :
                            pygame .draw .rect (settings.screen ,NEON_RED ,btn ,border_radius =6 )
                            price_txt =small_font .render (f"{format_number (price ,lang )} {get_text ('crystals',lang ).lower ()}",True ,WHITE )
                        settings.screen .blit (price_txt ,(btn .centerx -price_txt .get_width ()//2 ,btn .centery -price_txt .get_height ()//2 ))
                        if click and btn .collidepoint (mp )and can_buy :
                            action =("buy_hud_skin",sid ,price )
                y +=90 

            px =WIDTH //2 +340 
            if px +340 <=WIDTH -10 :
                draw_hud_preview (px ,140 ,340 ,150 ,preview_sid ,main_color ,lang )

        if action :
            data =load_data ()
            kind =action [0 ]
            if kind =="upgrade":
                _ ,key ,lvl_key ,price =action 
                if data ["coins"]!=-1 :
                    data ["coins"]-=price 
                data [lvl_key ]=data .get (lvl_key ,1 )+1 
                recalc_stats (data )
                save_data (data )
                music_manager .play_sfx ("ui_click")
                check_achievements ()
            elif kind =="wingman":
                _ ,idx ,price =action 
                if data ["coins"]!=-1 :
                    data ["coins"]-=price 
                data ["wingmen"]=max (data .get ("wingmen",0 ),idx )
                save_data (data )
                music_manager .play_sfx ("ui_click")
                check_achievements ()
            elif kind =="buy_weapon":
                _ ,wid ,price =action 
                if data ["coins"]!=-1 :
                    data ["coins"]-=price 
                if "weapons_owned"not in data :
                    data ["weapons_owned"]=[0 ]
                if wid not in data ["weapons_owned"]:
                    data ["weapons_owned"].append (wid )
                save_data (data )
                music_manager .play_sfx ("ui_click")
            elif kind =="upgrade_weapon":
                _ ,wid =action 
                lvls =data .setdefault ("weapon_up_lvls",{})
                lvl =int (lvls .get (str (wid ),1 ))
                if lvl <MAX_WEAPON_LEVEL :
                    price =weapon_upgrade_price (wid ,lvl )
                    if data ["coins"]==-1 or data ["coins"]>=price :
                        if data ["coins"]!=-1 :
                            data ["coins"]-=price 
                        lvls [str (wid )]=lvl +1 
                        save_data (data )
                        music_manager .play_sfx ("ui_click")
            elif kind =="assign_slot":
                _ ,wid ,slot_idx =action 
                slots =data .get ("weapon_slots",[0 ,-1 ,-1 ])
                for s_i in range (3 ):
                    if slots [s_i ]==wid :
                        slots [s_i ]=-1 
                slots [slot_idx ]=wid 
                data ["weapon_slots"]=slots 
                save_data (data )
                music_manager .play_sfx ("ui_click")
            elif kind =="buy_wingman_weapon":
                _ ,wid ,price =action 
                if data ["coins"]!=-1 :
                    data ["coins"]-=price 
                if "wingman_weapons_owned"not in data :
                    data ["wingman_weapons_owned"]=[0 ]
                if wid not in data ["wingman_weapons_owned"]:
                    data ["wingman_weapons_owned"].append (wid )
                data ["wingman_weapon_type"]=wid 
                save_data (data )
                music_manager .play_sfx ("ui_click")
            elif kind =="select_wingman_weapon":
                _ ,wid =action 
                data ["wingman_weapon_type"]=wid 
                save_data (data )
                music_manager .play_sfx ("ui_click")
            elif kind =="buy_hud_skin":
                _ ,sid ,price =action 
                if data .get ("crystals",0 )>=price :
                    data ["crystals"]=data ["crystals"]-price 
                    owned_hud =data .setdefault ("hud_skins_owned",["default"])
                    if sid not in owned_hud :
                        owned_hud .append (sid )
                    data ["hud_skin"]=sid 
                    save_data (data )
                    music_manager .play_sfx ("ui_click")
                    check_achievements ()
            elif kind =="select_hud_skin":
                _ ,sid =action 
                data ["hud_skin"]=sid 
                save_data (data )
                music_manager .play_sfx ("ui_click")

        back =pygame .Rect (20 ,HEIGHT -55 ,120 ,40 )
        pygame .draw .rect (settings.screen ,main_color ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,back .centery -back_txt .get_height ()//2 ))
        if click and back .collidepoint (mp ):
            return "menu"

        draw_achievement_popups (settings.screen )
        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()
