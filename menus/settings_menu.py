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
from localization import get_text
from settings import BLACK, COLOR_THEMES, DARK_GRAY, GOLD, HEIGHT, NEON_GREEN, REFRESH_RATE, WHITE, WIDTH, big_font, font, frame_dt, get_theme_color, huge_font, music_manager, screen, set_theme, set_vsync, small_font, tick_fps, toggle_fullscreen
from ui.draw_utils import draw_achievement_popups, draw_centered
import extras.reset_dialog as reset_dialog
import extras.settings_rows as extra_settings


def settings_menu ():
    data =load_data ()
    LANGS =["en","ru"]
    THEMES =list (COLOR_THEMES )
    QUALITIES =["low","medium","high"]
    FPS_OPTIONS =[30 ,60 ,120 ,144 ,240 ,0 ]
    LANG_SHORT ={"en":"English","ru":"Русский"}

    editing_nick =False 
    nick_input =data .get ("nickname","You")
    scroll_y =0 
    max_scroll =0 

    pending ={
    "nickname":data .get ("nickname","You"),
    "language":data .get ("language","en"),
    "color_theme":data .get ("color_theme","orange"),
    "fps_limit":data .get ("fps_limit",60 ),
    "particle_quality":data .get ("particle_quality","medium"),
    "show_fps":data .get ("show_fps",True ),
    "sfx_volume":data .get ("sfx_volume",70 ),
    "music_volume":data .get ("music_volume",50 ),
    "vsync":data .get ("vsync",False ),
    }
    saved_flash =0 

    while True :
        data =load_data ()
        lang =pending ["language"]
        main_color =get_theme_color (pending ["color_theme"],"main")

        settings.screen .fill (BLACK )
        set_meteor_mode ("menu")
        star_field .update (frame_dt ())
        star_field .draw ()
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")
        draw_centered (get_text ('settings',lang ),huge_font ,main_color ,30 )

        click =False 
        mp =pygame .mouse .get_pos ()
        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return "exit"
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                click =True 
            if e .type ==pygame .MOUSEWHEEL :
                scroll_y -=e .y *30 
            if e .type ==pygame .KEYDOWN :
                if editing_nick :
                    if e .key ==pygame .K_RETURN :
                        pending ["nickname"]=nick_input .strip ()or "You"
                        editing_nick =False 
                    elif e .key ==pygame .K_ESCAPE :
                        editing_nick =False 
                        nick_input =pending ["nickname"]
                    elif e .key ==pygame .K_BACKSPACE :
                        nick_input =nick_input [:-1 ]
                    else :
                        if e .unicode and e .unicode .isprintable ()and len (nick_input )<16 :
                            nick_input +=e .unicode 
                    continue 
                if e .key ==pygame .K_ESCAPE :
                    return "menu"
                if e .key ==pygame .K_F11 :
                    toggle_fullscreen ()

        rows =[]
        rows .append (("nickname",get_text ('nickname',lang ),
        nick_input if editing_nick else pending ["nickname"]))
        rows .append (("lang",get_text ('language',lang ),
        LANG_SHORT .get (pending ["language"],"English")))
        rows .append (("theme",get_text ('color_theme',lang ),
        pending ["color_theme"].capitalize ()))
        rows .append (("fps",get_text ('fps_limit',lang ),
        get_text ('unlimited',lang )if pending ["fps_limit"]==0 else str (pending ["fps_limit"])))
        rows .append (("quality",get_text ('particle_quality',lang ),
        get_text (pending ["particle_quality"],lang )))
        rows .append (("showfps",get_text ('show_fps',lang ),
        get_text ('on',lang )if pending ["show_fps"]else get_text ('off',lang )))
        rows .append (("vsync",get_text ('vsync',lang ),
        f"{get_text ('on',lang )} ({settings.REFRESH_RATE } Hz)"if pending ["vsync"]
        else get_text ('off',lang )))
        rows .append (("music",get_text ('music',lang ),f"{pending ['music_volume']}%"))
        rows .append (("sfx",get_text ('sfx',lang ),f"{pending ['sfx_volume']}%"))
        rows .extend (extra_settings .rows (lang ))

        content_h =len (rows )*60 
        max_scroll =max (0 ,content_h -(HEIGHT -200 ))
        scroll_y =max (0 ,min (scroll_y ,max_scroll ))

        y =110 -scroll_y 
        action =None 

        for key ,label ,value in rows :
            if y >-70 and y <HEIGHT -80 :
                b =pygame .Rect (WIDTH //2 -300 ,y ,600 ,50 )
                pygame .draw .rect (settings.screen ,(25 ,25 ,40 ),b ,border_radius =8 )
                pygame .draw .rect (settings.screen ,main_color if editing_nick and key =="nickname"else DARK_GRAY ,
                b ,2 ,border_radius =8 )

                lbl =font .render (label ,True ,WHITE )
                settings.screen .blit (lbl ,(b .x +15 ,b .centery -lbl .get_height ()//2 ))

                if key in ("sfx","music"):
                    slider_w =220 
                    slider_x =b .right -slider_w -80 
                    slider_y =b .centery 
                    pygame .draw .rect (settings.screen ,DARK_GRAY ,(slider_x ,slider_y -4 ,slider_w ,8 ),border_radius =4 )
                    vol =pending [key +"_volume"]
                    fill_w =int (slider_w *vol /100 )
                    pygame .draw .rect (settings.screen ,main_color ,(slider_x ,slider_y -4 ,fill_w ,8 ),border_radius =4 )
                    pygame .draw .circle (settings.screen ,WHITE ,(slider_x +fill_w ,slider_y ),8 )

                    val_txt =small_font .render (value ,True ,WHITE )
                    settings.screen .blit (val_txt ,(b .right -70 ,b .centery -val_txt .get_height ()//2 ))

                    mouse_pressed =pygame .mouse .get_pressed ()[0 ]
                    if mouse_pressed and b .collidepoint (mp ):
                        rel_x =max (0 ,min (slider_w ,mp [0 ]-slider_x ))
                        new_vol =int (rel_x /slider_w *100 )
                        pending [key +"_volume"]=new_vol 
                        if key =="sfx":
                            snd =music_manager .sfx_sounds .get ("coin")
                            if snd :
                                try :
                                    snd .set_volume (new_vol /100.0 )
                                    snd .play ()
                                except Exception :
                                    pass 
                        else :
                            music_manager .set_music_volume (new_vol /100.0 )
                else :
                    btn =pygame .Rect (b .right -55 ,b .centery -15 ,40 ,30 )
                    val_area_x =b .x +260 
                    val_area_w =btn .left -val_area_x -15 

                    val_surf =font .render (str (value ),True ,GOLD )
                    if val_surf .get_width ()>val_area_w and val_area_w >0 :
                        clip =pygame .Surface ((val_area_w ,val_surf .get_height ()),pygame .SRCALPHA )
                        clip .blit (val_surf ,(0 ,0 ))
                        val_surf =clip 

                    val_x =btn .left -val_surf .get_width ()-15 
                    settings.screen .blit (val_surf ,(val_x ,b .centery -val_surf .get_height ()//2 ))

                    pygame .draw .rect (settings.screen ,main_color ,btn ,border_radius =6 )
                    arrow =small_font .render (">",True ,WHITE )
                    settings.screen .blit (arrow ,(btn .centerx -arrow .get_width ()//2 ,
                    btn .centery -arrow .get_height ()//2 ))

                    if click and btn .collidepoint (mp ):
                        action =(key ,"next")
                    if click and b .collidepoint (mp )and not btn .collidepoint (mp ):
                        action =(key ,"click")
            y +=60 

        if action :
            key ,kind =action 
            if key =="nickname":
                editing_nick =True 
                nick_input =pending ["nickname"]
            elif key =="lang":
                cur_idx =LANGS .index (pending ["language"])if pending ["language"]in LANGS else 0 
                pending ["language"]=LANGS [(cur_idx +1 )%len (LANGS )]
            elif key =="theme":
                cur_idx =THEMES .index (pending ["color_theme"])if pending ["color_theme"]in THEMES else 0 
                pending ["color_theme"]=THEMES [(cur_idx +1 )%len (THEMES )]
            elif key =="fps":
                cur =pending ["fps_limit"]
                try :
                    idx =FPS_OPTIONS .index (cur )
                except ValueError :
                    idx =1 
                pending ["fps_limit"]=FPS_OPTIONS [(idx +1 )%len (FPS_OPTIONS )]
            elif key =="quality":
                cur_idx =QUALITIES .index (pending ["particle_quality"])
                pending ["particle_quality"]=QUALITIES [(cur_idx +1 )%len (QUALITIES )]
            elif key =="showfps":
                pending ["show_fps"]=not pending ["show_fps"]
            elif key =="vsync":
                pending ["vsync"]=not pending ["vsync"]
            elif key .startswith ("extra_"):
                outcome =extra_settings .handle (key ,lang )
                if outcome =="reset"and reset_dialog .run (lang ):
                    return "menu"

        back =pygame .Rect (20 ,HEIGHT -55 ,140 ,40 )
        save =pygame .Rect (180 ,HEIGHT -55 ,220 ,40 )
        folder =pygame .Rect (420 ,HEIGHT -55 ,320 ,40 )

        pygame .draw .rect (settings.screen ,DARK_GRAY ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,
        back .centery -back_txt .get_height ()//2 ))

        pygame .draw .rect (settings.screen ,NEON_GREEN ,save ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,save ,2 ,border_radius =8 )
        save_txt =font .render (get_text ('save',lang ),True ,BLACK )
        settings.screen .blit (save_txt ,(save .centerx -save_txt .get_width ()//2 ,
        save .centery -save_txt .get_height ()//2 ))
        pygame .draw .rect (settings.screen ,(40 ,60 ,110 ),folder ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,folder ,2 ,border_radius =8 )
        folder_txt =font .render ("ОТКРЫТЬ ПАПКУ ИГРЫ"if lang =="ru"else "OPEN GAME FOLDER",True ,WHITE )
        settings.screen .blit (folder_txt ,(folder .centerx -folder_txt .get_width ()//2 ,
        folder .centery -folder_txt .get_height ()//2 ))

        if saved_flash >0 :
            saved_flash -=frame_dt ()
            msg =big_font .render ("СОХРАНЕНО!"if lang =="ru"else "SAVED!",
            True ,NEON_GREEN )
            settings.screen .blit (msg ,(WIDTH //2 -msg .get_width ()//2 ,HEIGHT -120 ))

        if click and back .collidepoint (mp ):
            return "menu"
        if click and save .collidepoint (mp ):
            data =load_data ()
            data ["nickname"]=pending ["nickname"]
            data ["language"]=pending ["language"]
            data ["color_theme"]=pending ["color_theme"]
            data ["fps_limit"]=pending ["fps_limit"]
            data ["particle_quality"]=pending ["particle_quality"]
            data ["show_fps"]=pending ["show_fps"]
            data ["sfx_volume"]=pending ["sfx_volume"]
            data ["music_volume"]=pending ["music_volume"]
            data ["vsync"]=pending ["vsync"]
            save_data (data )
            set_theme (data ["color_theme"])
            set_vsync (pending ["vsync"])
            music_manager .set_music_volume (pending ["music_volume"]/100.0 )
            saved_flash =90 
            music_manager .play_sfx ("ui_click")
        if click and folder .collidepoint (mp ):
            import os ,sys 
            if getattr (sys ,"frozen",False ):
                target =os .path .dirname (sys .executable )
            else :
                target =os .path .dirname (os .path .dirname (os .path .abspath (__file__ )))
            try :
                os .startfile (target )
            except Exception :
                pass 
            music_manager .play_sfx ("ui_click")

        if editing_nick :
            hint =small_font .render ("Enter - OK, ESC - cancel",True ,GOLD )
            settings.screen .blit (hint ,(WIDTH //2 -hint .get_width ()//2 ,HEIGHT -80 ))

        draw_achievement_popups (settings.screen )
        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()
