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
from effects.meteors import draw_comets, set_meteor_mode, spawn_comet, update_comets
from effects.particles import draw_all_fx, update_all_fx
from effects.weather import star_field
from localization import get_text
from settings import BLACK, GOLD, GRAY, HEIGHT, WHITE, WIDTH, font, frame_dt, get_theme_color, huge_font, music_manager, screen, small_font, tick_fps, toggle_fullscreen, update_discord
from ui.draw_utils import draw_achievement_popups
from ui.terminal import terminal


def main_menu ():
    update_discord ("В главном меню")
    music_manager .play_music ("menu")
    data =load_data ()
    lang =data .get ("language","en")
    nickname =data .get ("nickname","You")

    def has_reward ():
        d =load_data ()
        last_time =d .get ("last_reward_time",0 )
        if last_time <=0 :
            return True 
        return (time .time ()-last_time )>=24 *60 *60 

    menu_items =[
    "ИГРАТЬ"if lang =="ru"else "PLAY",
    get_text ('shop',lang ),
    get_text ('achievements',lang ),get_text ('skins',lang ),
    "АНГАР"if lang =="ru"else "HANGAR",
    get_text ('daily_reward',lang ),get_text ('settings',lang ),
    get_text ('exit',lang )
    ]
    menu_keys =["play_menu","shop","achievements","skins","hangar",
    "rewards","settings","exit"]
    selected =0 
    prev_selected =-1 
    pulse =0 

    while True :
        data =load_data ()
        lang =data .get ("language","en")
        nickname =data .get ("nickname","You")
        main_color =get_theme_color (data .get ("color_theme","orange"),"main")
        dark_color =get_theme_color (data .get ("color_theme","orange"),"dark")

        if selected !=prev_selected :
            prev_selected =selected 
            music_manager .play_sfx ("ui_hover")

        settings.screen .fill (BLACK )
        set_meteor_mode ("menu")
        star_field .update (frame_dt ())
        star_field .draw ()
        nebula =load_image ("textures/nebula.png",(WIDTH ,HEIGHT ))
        if nebula is not None :
            nebula .set_alpha (45 )
            settings.screen .blit (nebula ,(0 ,0 ))
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")

        if not hasattr (main_menu ,"_comet_timer"):
            main_menu ._comet_timer =random .randint (120 ,300 )
        main_menu ._comet_timer -=frame_dt ()
        if main_menu ._comet_timer <=0 :
            spawn_comet ()
            main_menu ._comet_timer =random .randint (180 ,500 )
        update_comets (frame_dt ())
        draw_comets ()

        if not hasattr (main_menu ,"_motes"):
            main_menu ._motes =[]
            for _ in range (40 ):
                main_menu ._motes .append ({
                "x":random .randint (0 ,WIDTH ),
                "y":random .randint (0 ,HEIGHT ),
                "size":random .randint (1 ,3 ),
                "speed":random .uniform (0.3 ,1.2 ),
                "phase":random .uniform (0 ,6.28 )
                })
        for m in main_menu ._motes :
            m ["y"]-=m ["speed"]*frame_dt ()
            if m ["y"]<-5 :
                m ["y"]=HEIGHT +5 
                m ["x"]=random .randint (0 ,WIDTH )
            offset_x =math .sin (m ["phase"]+m ["y"]*0.02 )*15 
            m ["phase"]+=0.01 *frame_dt ()
            alpha =int (100 +100 *math .sin (m ["phase"]*2 ))
            color =(*main_color ,alpha )
            dot =pygame .Surface ((m ["size"]*4 ,m ["size"]*4 ),pygame .SRCALPHA )
            pygame .draw .circle (dot ,color ,(m ["size"]*2 ,m ["size"]*2 ),m ["size"])
            settings.screen .blit (dot ,(int (m ["x"]+offset_x ),int (m ["y"])))

        logo =load_image ("ui/logo.png")
        if logo is not None :
            logo_w =340 
            logo_h =max (1 ,int (logo .get_height ()*logo_w /logo .get_width ()))
            logo_img =load_image ("ui/logo.png",(logo_w ,logo_h ))
            settings.screen .blit (logo_img ,(WIDTH //2 -logo_w //2 ,8 ))
        else :
            title =huge_font .render ("BLAZAR",True ,main_color )
            title_shadow =huge_font .render ("BLAZAR",True ,dark_color )
            settings.screen .blit (title_shadow ,(WIDTH //2 -title .get_width ()//2 +3 ,33 ))
            settings.screen .blit (title ,(WIDTH //2 -title .get_width ()//2 ,30 ))

        subtitle =font .render (f"{get_text ('welcome',lang )}, {nickname }!",True ,WHITE )
        settings.screen .blit (subtitle ,(WIDTH //2 -subtitle .get_width ()//2 ,140 ))

        line_w =subtitle .get_width ()+40 
        line_x =WIDTH //2 -line_w //2 
        line_y =164 
        for i in range (line_w ):
            t =i /line_w 
            a =int (200 *(1 -abs (2 *t -1 )))
            line_color =(*main_color ,a )
            line_surf =pygame .Surface ((1 ,2 ),pygame .SRCALPHA )
            line_surf .fill (line_color )
            settings.screen .blit (line_surf ,(line_x +i ,line_y ))

        last_time =data .get ("last_reward_time",0 )
        now_ts =time .time ()
        COOLDOWN =24 *60 *60 
        if last_time <=0 or (now_ts -last_time )>=COOLDOWN :
            timer_text ="Награда доступна!"if lang =="ru"else "Reward available!"
            timer_color =GOLD 
        else :
            remaining =(last_time +COOLDOWN )-now_ts 
            secs =max (0 ,int (remaining ))
            hours =secs //3600 
            mins =(secs %3600 )//60 
            secs_show =secs %60 
            if lang =="ru":
                timer_text =f"Следующая награда через: {hours :02d}:{mins :02d}:{secs_show :02d}"
            else :
                timer_text =f"Next reward in: {hours :02d}:{mins :02d}:{secs_show :02d}"
            timer_color =(180 ,180 ,200 )
        timer_surf =small_font .render (timer_text ,True ,timer_color )
        settings.screen .blit (timer_surf ,(WIDTH //2 -timer_surf .get_width ()//2 ,178 ))

        reward_available =has_reward ()
        pulse =(pulse +frame_dt ())%120 

        y =230 
        for i ,item in enumerate (menu_items ):
            color =main_color if i ==selected else dark_color 
            text =font .render (item ,True ,color )
            rect =text .get_rect (center =(WIDTH //2 ,y ))
            if i ==selected :
                glow_w =rect .width +60 
                glow_h =rect .height +20 
                glow_surf2 =pygame .Surface ((glow_w ,glow_h ),pygame .SRCALPHA )
                pulse_alpha =int (60 +40 *math .sin (pulse *0.1 ))
                pygame .draw .rect (glow_surf2 ,(*main_color ,pulse_alpha ),
                (0 ,0 ,glow_w ,glow_h ),border_radius =10 )
                settings.screen .blit (glow_surf2 ,(rect .centerx -glow_w //2 ,
                rect .centery -glow_h //2 ))
            settings.screen .blit (text ,rect )
            if menu_keys [i ]=="rewards"and reward_available :
                ex_x =rect .right +20 
                ex_y =rect .centery 
                scale =1.0 +0.15 *math .sin (pulse *0.15 )
                r =int (14 *scale )
                pygame .draw .circle (settings.screen ,(220 ,20 ,40 ),(ex_x ,ex_y ),r )
                pygame .draw .circle (settings.screen ,(255 ,80 ,100 ),(ex_x ,ex_y ),r ,2 )
                ex_surf =font .render ("!",True ,WHITE )
                settings.screen .blit (ex_surf ,(ex_x -ex_surf .get_width ()//2 ,
                ex_y -ex_surf .get_height ()//2 ))
            y +=45 

        ver =small_font .render (get_text ('version',lang ),True ,GRAY )
        settings.screen .blit (ver ,(WIDTH -60 ,HEIGHT -30 ))
        term_hint =small_font .render ("F1 - Terminal",True ,GRAY )
        settings.screen .blit (term_hint ,(WIDTH //2 -term_hint .get_width ()//2 ,HEIGHT -25 ))

        terminal .draw (settings.screen )
        draw_achievement_popups (settings.screen )
        draw_all_fx (settings.screen ,"front")

        if terminal .active :
            title_rect =pygame .Rect (terminal .x ,terminal .y ,terminal .width ,30 )
            if title_rect .collidepoint (pygame .mouse .get_pos ()):
                pygame .mouse .set_cursor (pygame .SYSTEM_CURSOR_SIZEALL )
            else :
                pygame .mouse .set_cursor (pygame .SYSTEM_CURSOR_ARROW )

        flip ()
        tick_fps ()

        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return "exit"
            if terminal .active :
                if e .type ==pygame .KEYDOWN :
                    if e .key ==pygame .K_ESCAPE :
                        terminal .toggle ()
                        music_manager .play_sfx ("ui_click")
                    else :
                        terminal .handle_key (e )
                    continue 
                if terminal .handle_mouse (e ):
                    continue 
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_F1 :
                    terminal .toggle ()
                    music_manager .play_sfx ("ui_click")
                elif e .key ==pygame .K_TAB or e .key ==pygame .K_DOWN :
                    selected =(selected +1 )%len (menu_items )
                elif e .key ==pygame .K_UP :
                    selected =(selected -1 )%len (menu_items )
                elif e .key ==pygame .K_RETURN :
                    if menu_keys [selected ]=="boss"and data .get ("campaign_level",1 )<30 :
                        music_manager .play_sfx ("hit")
                        continue 
                    music_manager .play_sfx ("ui_click")
                    return menu_keys [selected ]
                elif e .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                elif e .key ==pygame .K_ESCAPE :
                    music_manager .play_sfx ("ui_click")
                    return "exit"
            if e .type ==pygame .MOUSEWHEEL :
                if e .y >0 :
                    selected =(selected -1 )%len (menu_items )
                elif e .y <0 :
                    selected =(selected +1 )%len (menu_items )
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                y =230 
                for i ,item in enumerate (menu_items ):
                    text =font .render (item ,True ,WHITE )
                    rect =text .get_rect (center =(WIDTH //2 ,y ))
                    if rect .collidepoint (e .pos ):
                        selected =i 
                        music_manager .play_sfx ("ui_click")
                        if menu_keys [i ]=="boss"and data .get ("campaign_level",1 )<30 :
                            music_manager .play_sfx ("hit")
                            continue 
                        return menu_keys [i ]
                    y +=45 


def play_menu ():
    data =load_data ()
    music_manager .play_music ("menu")
    lang =data .get ("language","en")
    main_color =get_theme_color (data .get ("color_theme","orange"),"main")

    items =[
    ("campaign",get_text ('campaign',lang )),
    ("arcade",get_text ('arcade',lang )),
    ("buffrun","ЗАБЕГ" if lang =="ru" else "BUFF RUN"),
    ("boss",get_text ('boss_battle',lang )),
    ("survival",get_text ('survival',lang )),
    ("trial",get_text ('trial',lang )),
    ("back",get_text ('back',lang )),
    ]

    selected =0 
    prev_selected =-1 
    pulse =0 

    while True :
        data =load_data ()
        lang =data .get ("language","en")
        main_color =get_theme_color (data .get ("color_theme","orange"),"main")
        dark_color =get_theme_color (data .get ("color_theme","orange"),"dark")

        if selected !=prev_selected :
            prev_selected =selected 
            music_manager .play_sfx ("ui_hover")

        settings.screen .fill (BLACK )
        set_meteor_mode ("menu")
        star_field .update (frame_dt ())
        star_field .draw ()
        nebula =load_image ("textures/nebula.png",(WIDTH ,HEIGHT ))
        if nebula is not None :
            nebula .set_alpha (45 )
            settings.screen .blit (nebula ,(0 ,0 ))
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")

        title =huge_font .render ("ИГРАТЬ"if lang =="ru"else "PLAY",True ,main_color )
        title_shadow =huge_font .render ("ИГРАТЬ"if lang =="ru"else "PLAY",True ,dark_color )
        settings.screen .blit (title_shadow ,(WIDTH //2 -title .get_width ()//2 +3 ,63 ))
        settings.screen .blit (title ,(WIDTH //2 -title .get_width ()//2 ,60 ))

        pulse =(pulse +frame_dt ())%120 

        y =180 
        for i ,(key ,item )in enumerate (items ):
            color =main_color if i ==selected else dark_color 
            text =font .render (item ,True ,color )
            rect =text .get_rect (center =(WIDTH //2 ,y ))
            if i ==selected :
                glow_w =rect .width +60 
                glow_h =rect .height +20 
                glow_surf2 =pygame .Surface ((glow_w ,glow_h ),pygame .SRCALPHA )
                pulse_alpha =int (60 +40 *math .sin (pulse *0.1 ))
                pygame .draw .rect (glow_surf2 ,(*main_color ,pulse_alpha ),
                (0 ,0 ,glow_w ,glow_h ),border_radius =10 )
                settings.screen .blit (glow_surf2 ,(rect .centerx -glow_w //2 ,
                rect .centery -glow_h //2 ))
            settings.screen .blit (text ,rect )
            y +=55 

        hint =small_font .render (
        "Стрелки / Tab — выбор, Enter — ОК, ESC — назад"if lang =="ru"
        else "Arrows / Tab — select, Enter — OK, ESC — back",
        True ,GRAY )
        settings.screen .blit (hint ,(WIDTH //2 -hint .get_width ()//2 ,HEIGHT -40 ))

        draw_achievement_popups (settings.screen )
        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()

        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return "exit"
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_ESCAPE :
                    music_manager .play_sfx ("ui_click")
                    return "menu"
                if e .key ==pygame .K_TAB or e .key ==pygame .K_DOWN :
                    selected =(selected +1 )%len (items )
                elif e .key ==pygame .K_UP :
                    selected =(selected -1 )%len (items )
                elif e .key ==pygame .K_RETURN :
                    music_manager .play_sfx ("ui_click")
                    if items [selected ][0 ]=="boss"and data .get ("campaign_level",1 )<30 :
                        music_manager .play_sfx ("hit")
                        continue 
                    return items [selected ][0 ]
                elif e .key ==pygame .K_F11 :
                    toggle_fullscreen ()
            if e .type ==pygame .MOUSEWHEEL :
                if e .y >0 :
                    selected =(selected -1 )%len (items )
                elif e .y <0 :
                    selected =(selected +1 )%len (items )
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                y =180 
                for i ,(key ,item )in enumerate (items ):
                    rect =font .render (item ,True ,WHITE ).get_rect (center =(WIDTH //2 ,y ))
                    if rect .collidepoint (e .pos ):
                        if key =="boss"and data .get ("campaign_level",1 )<30 :
                            music_manager .play_sfx ("hit")
                            break 
                        selected =i 
                        music_manager .play_sfx ("ui_click")
                        return key 
                    y +=55 
