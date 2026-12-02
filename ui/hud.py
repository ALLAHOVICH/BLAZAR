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
from game_data.skins import hud_skin_colors, ship_slot_count
from localization import format_number, get_text
from settings import DARK_GRAY, GOLD, GRAY, HEIGHT, NEON_BLUE, NEON_GREEN, NEON_PINK, NEON_PURPLE, NEON_RED, WHITE, WIDTH, big_font, clock, font, get_theme_color, huge_font, screen, small_font


def draw_low_hp_pulse (target_screen ,player ):
    if player .max_hp <=0 :
        return 
    ratio =player .hp /player .max_hp 
    if ratio >=0.25 or player .hp <=0 :
        return 
    intensity =1.0 -(ratio /0.25 )
    t =pygame .time .get_ticks ()/1000.0 
    pulse =0.5 +0.5 *math .sin (t *8 )
    alpha =int (120 *intensity *pulse )
    if alpha <=0 :
        return 
    overlay =pygame .Surface ((WIDTH ,HEIGHT ),pygame .SRCALPHA )
    border =40 
    for i in range (4 ):
        a =int (alpha *(1 -i /4 ))
        pygame .draw .rect (overlay ,(255 ,0 ,0 ,a ),(0 ,i *border //4 ,WIDTH ,border //4 ))
        pygame .draw .rect (overlay ,(255 ,0 ,0 ,a ),
        (0 ,HEIGHT -(i +1 )*border //4 ,WIDTH ,border //4 ))
        pygame .draw .rect (overlay ,(255 ,0 ,0 ,a ),
        (i *border //4 ,0 ,border //4 ,HEIGHT ))
        pygame .draw .rect (overlay ,(255 ,0 ,0 ,a ),
        (WIDTH -(i +1 )*border //4 ,0 ,border //4 ,HEIGHT ))
    target_screen .blit (overlay ,(0 ,0 ))


def draw_hud (player ,wave ,spawned ,max_wave ,score ,mode ,boss_level =0 ,boss =None ,
campaign_level =0 ,wingmen_count =0 ,lang ="en",survival_time =0 ,effects =None ):
    from ui.draw_utils import draw_scroll_text
    from ui.draw_utils import draw_weapon_icon
    data =load_data ()
    color_theme =data .get ("color_theme","orange")
    main_color =get_theme_color (color_theme ,"main")
    panel_rgb ,accent ,xp_colors ,coin_rgb =hud_skin_colors (data .get ("hud_skin","default"),main_color )

    hud_surface =pygame .Surface ((WIDTH ,85 ),pygame .SRCALPHA )
    for i in range (85 ):
        alpha =int (220 *(1 -i /85 ))
        pygame .draw .line (hud_surface ,(*panel_rgb ,alpha ),(0 ,i ),(WIDTH ,i ))
    pygame .draw .line (hud_surface ,(*accent ,180 ),(0 ,84 ),(WIDTH ,84 ),3 )
    settings.screen .blit (hud_surface ,(0 ,0 ))

    hp_x ,hp_y =15 ,12 
    hp_w ,hp_h =200 ,22 
    pygame .draw .rect (settings.screen ,(20 ,20 ,40 ),(hp_x -2 ,hp_y -2 ,hp_w +4 ,hp_h +4 ),border_radius =12 )
    pygame .draw .rect (settings.screen ,(30 ,30 ,50 ),(hp_x ,hp_y ,hp_w ,hp_h ),border_radius =10 )
    if player .hp >0 :
        hp_ratio =player .hp /player .max_hp 
        if hp_ratio >0.5 :
            hp_color =(0 ,255 ,100 )
        elif hp_ratio >0.25 :
            hp_color =(255 ,200 ,0 )
        else :
            hp_color =(255 ,50 ,50 )
        for i in range (int ((hp_w -4 )*hp_ratio )):
            r =int (hp_color [0 ]*(0.7 +0.3 *(i /(hp_w -4 ))))
            g =int (hp_color [1 ]*(0.7 +0.3 *(i /(hp_w -4 ))))
            b =int (hp_color [2 ]*(0.7 +0.3 *(i /(hp_w -4 ))))
            pygame .draw .line (settings.screen ,(r ,g ,b ),(hp_x +2 +i ,hp_y +2 ),(hp_x +2 +i ,hp_y +hp_h -2 ),1 )
    if player .max_hp >0 :
        hp_ratio =player .hp /player .max_hp 
        if hp_ratio <0.25 and player .hp >0 :
            blink =(pygame .time .get_ticks ()//200 )%2 
            if blink :
                pygame .draw .rect (settings.screen ,(255 ,0 ,0 ),
                (hp_x -2 ,hp_y -2 ,hp_w +4 ,hp_h +4 ),3 ,border_radius =12 )
    pygame .draw .rect (settings.screen ,(*accent ,80 ),(hp_x ,hp_y ,hp_w ,hp_h ),2 ,border_radius =10 )
    hp_text =small_font .render (f"{get_text ('hp_text',lang )} {int (player .hp )}/{int (player .max_hp )}",True ,WHITE )
    settings.screen .blit (hp_text ,(hp_x +8 ,hp_y +3 ))

    xp_x ,xp_y =15 ,40 
    xp_w ,xp_h =200 ,16 
    pygame .draw .rect (settings.screen ,(20 ,20 ,40 ),(xp_x -2 ,xp_y -2 ,xp_w +4 ,xp_h +4 ),border_radius =9 )
    pygame .draw .rect (settings.screen ,(30 ,30 ,50 ),(xp_x ,xp_y ,xp_w ,xp_h ),border_radius =7 )
    if player .xp >0 :
        xp_ratio =max (0.0 ,min (1.0 ,player .xp /max (1 ,player .xp_to )))
        xp_span =max (1 ,xp_w -4 )
        for i in range (int ((xp_w -4 )*xp_ratio )):
            t =i /xp_span 
            r =int (xp_colors [0 ][0 ]+(xp_colors [1 ][0 ]-xp_colors [0 ][0 ])*t )
            g =int (xp_colors [0 ][1 ]+(xp_colors [1 ][1 ]-xp_colors [0 ][1 ])*t )
            b =int (xp_colors [0 ][2 ]+(xp_colors [1 ][2 ]-xp_colors [0 ][2 ])*t )
            pygame .draw .line (settings.screen ,(r ,g ,b ),(xp_x +2 +i ,xp_y +2 ),(xp_x +2 +i ,xp_y +xp_h -2 ),1 )
    pygame .draw .rect (settings.screen ,(*accent ,60 ),(xp_x ,xp_y ,xp_w ,xp_h ),1 ,border_radius =7 )
    xp_text =small_font .render (f"{get_text ('lvl_text',lang )} {player .level }  {int (player .xp )}/{player .xp_to }",True ,WHITE )
    settings.screen .blit (xp_text ,(xp_x +8 ,xp_y +1 ))

    if getattr (player ,"max_shield_hp",0 )>0 :
        sh_x ,sh_y =15 ,62 
        sh_w ,sh_h =200 ,14 
        pygame .draw .rect (settings.screen ,(20 ,20 ,40 ),(sh_x -2 ,sh_y -2 ,sh_w +4 ,sh_h +4 ),border_radius =8 )
        pygame .draw .rect (settings.screen ,(30 ,30 ,50 ),(sh_x ,sh_y ,sh_w ,sh_h ),border_radius =6 )
        sh_ratio =max (0.0 ,min (1.0 ,player .shield_hp /player .max_shield_hp ))
        if sh_ratio >0.5 :
            sh_color =(0 ,200 ,255 )
        elif sh_ratio >0.25 :
            sh_color =(100 ,180 ,255 )
        else :
            sh_color =(255 ,100 ,100 )
        fill_w =int ((sh_w -4 )*sh_ratio )
        if fill_w >0 :
            pygame .draw .rect (settings.screen ,sh_color ,(sh_x +2 ,sh_y +2 ,fill_w ,sh_h -4 ),border_radius =4 )
        pygame .draw .rect (settings.screen ,(*accent ,60 ),(sh_x ,sh_y ,sh_w ,sh_h ),1 ,border_radius =6 )
        sh_text =small_font .render (f"{get_text ('shield',lang )} {int (player .shield_hp )}/{int (player .max_shield_hp )}",True ,WHITE )
        settings.screen .blit (sh_text ,(sh_x +8 ,sh_y -1 ))

    if mode =="CAMPAIGN":
        mode_text =f"{get_text ('campaign_level',lang )} {campaign_level }/500"
        mode_color =NEON_GREEN 
    elif mode =="ARCADE":
        mode_text =f"{get_text ('arcade_wave',lang )} {wave }"
        mode_color =NEON_BLUE 
    elif mode =="SURVIVAL":
        mode_text =f"{get_text ('survival',lang )}  {int (survival_time )}s"
        mode_color =NEON_PURPLE 
    elif mode =="TRIAL":
        mode_text =f"{get_text ('trial',lang )}  {get_text ('level',lang )} {campaign_level }"
        mode_color =NEON_PINK 
    else :
        mode_text =f"{get_text ('boss_battle_lvl',lang )} {boss_level })"
        mode_color =NEON_RED 

    mode_surf =big_font .render (mode_text ,True ,mode_color )
    settings.screen .blit (mode_surf ,(WIDTH //2 -mode_surf .get_width ()//2 ,8 ))

    if data ["coins"]==-1 :
        coin_display =get_text ('unlimited',lang )
    else :
        coin_display =format_number (data ["coins"],lang )
    box_x =WIDTH -290 
    box_w =280 
    draw_scroll_text (f"{get_text ('coins',lang )}: {coin_display }",font ,coin_rgb ,box_x ,6 ,box_w )
    crystal_display =format_number (data .get ("crystals",0 ),lang )
    draw_scroll_text (f"{get_text ('crystals',lang )}: {crystal_display }",small_font ,(140 ,220 ,255 ),box_x ,32 ,box_w )

    score_text =small_font .render (f"{get_text ('score',lang )}: {score }",True ,WHITE )
    settings.screen .blit (score_text ,(WIDTH -score_text .get_width ()-15 ,50 ))

    if data .get ("show_fps",True ):
        fps_text =small_font .render (f"FPS: {int (clock .get_fps ())}",True ,(100 ,200 ,100 ))
        settings.screen .blit (fps_text ,(WIDTH -fps_text .get_width ()-15 ,66 ))

    chip_y =88 
    for key ,seconds in (effects or []):
        if seconds <=0 :
            continue 
        label =get_text ("shield",lang )if key =="shield"else "MAGNET"
        chip_color =(0 ,200 ,255 )if key =="shield"else (255 ,80 ,140 )
        chip_text =small_font .render (f"{label }: {int (seconds )+1 }s",True ,chip_color )
        chip_w =chip_text .get_width ()+34 
        chip_box =pygame .Rect (WIDTH -20 -chip_w ,chip_y ,chip_w ,26 )
        chip_bg =pygame .Surface (chip_box .size ,pygame.SRCALPHA )
        chip_bg .fill ((8 ,8 ,14 ,180 ))
        settings.screen .blit (chip_bg ,chip_box .topleft )
        pygame .draw .rect (settings.screen ,chip_color ,chip_box ,1 ,border_radius =6 )
        pygame .draw .rect (settings.screen ,chip_color ,(chip_box .x +7 ,chip_box .y +7 ,12 ,12 ),border_radius =3 )
        settings.screen .blit (chip_text ,(chip_box .x +26 ,chip_box .y +4 ))
        chip_y +=30 

    if mode =="CAMPAIGN":
        esc_hint =small_font .render (get_text ('esc_map',lang ),True ,(60 ,60 ,80 ))
    else :
        esc_hint =small_font .render (get_text ('esc_pause',lang ),True ,(60 ,60 ,80 ))
    settings.screen .blit (esc_hint ,(15 ,HEIGHT -25 ))

    slots =data .get ("weapon_slots",[0 ,-1 ,-1 ])
    active_slot =min (data .get ("active_slot",0 ),ship_slot_count (data )-1 )
    slot_total =ship_slot_count (data )

    slot_size =40 
    slot_gap =8 
    start_x =230 
    slot_y =12 

    for i in range (slot_total ):
        sx =start_x +i *(slot_size +slot_gap )
        rect =pygame .Rect (sx ,slot_y ,slot_size ,slot_size )

        pygame .draw .rect (settings.screen ,(20 ,20 ,30 ),rect ,border_radius =6 )
        border_col =accent if i ==active_slot else DARK_GRAY 
        pygame .draw .rect (settings.screen ,border_col ,rect ,2 ,border_radius =6 )

        num_surf =small_font .render (str (i +1 ),True ,GRAY )
        settings.screen .blit (num_surf ,(sx +3 ,slot_y +2 ))

        wid =slots [i ]
        if wid !=-1 :
            draw_weapon_icon (settings.screen ,wid ,sx +slot_size //2 ,slot_y +slot_size //2 +3 ,scale =1.2 ,max_size =slot_size -10 )

    draw_low_hp_pulse (settings.screen ,player )


def draw_end_overlay (target_screen ,title ,color ,timer_ms ):
    if timer_ms >900 :
        return True 

    if timer_ms <300 :
        flash_alpha =int (230 *(1 -timer_ms /300 ))
    else :
        flash_alpha =0 

    if timer_ms >=200 :
        if timer_ms <500 :
            dark_alpha =int (140 *((timer_ms -200 )/300 ))
        else :
            dark_alpha =140 
    else :
        dark_alpha =0 

    if dark_alpha >0 :
        dark =pygame .Surface ((WIDTH ,HEIGHT ),pygame .SRCALPHA )
        dark .fill ((0 ,0 ,0 ,dark_alpha ))
        target_screen .blit (dark ,(0 ,0 ))

    if flash_alpha >0 :
        flash =pygame .Surface ((WIDTH ,HEIGHT ),pygame .SRCALPHA )
        flash .fill ((*color ,flash_alpha ))
        target_screen .blit (flash ,(0 ,0 ))

    if timer_ms >=150 :
        t =min (1.0 ,(timer_ms -150 )/500.0 )
        if t <0.6 :
            scale =2.2 -(2.2 -0.95 )*(t /0.6 )
        else :
            scale =0.95 +0.05 *((t -0.6 )/0.4 )

        txt_surf =huge_font .render (title ,True ,WHITE )
        w =max (1 ,int (txt_surf .get_width ()*scale ))
        h =max (1 ,int (txt_surf .get_height ()*scale ))
        txt_surf =pygame .transform .smoothscale (txt_surf ,(w ,h ))

        shadow =huge_font .render (title ,True ,(0 ,0 ,0 ))
        shadow =pygame .transform .smoothscale (shadow ,(w ,h ))

        cx =WIDTH //2 -w //2 
        cy =HEIGHT //2 -h //2 
        target_screen .blit (shadow ,(cx +3 ,cy +3 ))
        target_screen .blit (txt_surf ,(cx ,cy ))

    return False 
