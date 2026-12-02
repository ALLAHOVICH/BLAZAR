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
from effects.meteors import set_meteor_mode
from effects.particles import draw_all_fx, update_all_fx
from effects.weather import star_field
from game_data.achievements import ACHIEVEMENTS, ach_desc, ach_name, get_achievement_progress
from localization import get_text
from settings import BLACK, GOLD, GRAY, HEIGHT, WHITE, WIDTH, font, frame_dt, get_theme_color, huge_font, screen, small_font, tick_fps, toggle_fullscreen
from ui.draw_utils import achievement_icon_kind, draw_achievement_icon, draw_achievement_popups


def achievements_menu ():
    scroll_y =0 
    max_scroll =0 
    dragging_bar =False 
    drag_offset =0 
    thumb_rect =None 
    track_rect =None 
    thumb_span =0 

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

        earned_list =data .get ("achievements",[])
        total =len (ACHIEVEMENTS )
        got =len (earned_list )

        title =huge_font .render (get_text ('achievements',lang ),True ,main_color )
        settings.screen .blit (title ,(WIDTH //2 -title .get_width ()//2 ,25 ))

        progress_text =font .render (f"{got } / {total }",True ,GOLD )
        settings.screen .blit (progress_text ,(WIDTH //2 -progress_text .get_width ()//2 ,75 ))

        bar_w =400 
        bar_h =10 
        bar_x =WIDTH //2 -bar_w //2 
        bar_y =105 
        pygame .draw .rect (settings.screen ,(30 ,30 ,50 ),(bar_x ,bar_y ,bar_w ,bar_h ),border_radius =5 )
        if total >0 :
            fill =int (bar_w *got /total )
            pygame .draw .rect (settings.screen ,GOLD ,(bar_x ,bar_y ,fill ,bar_h ),border_radius =5 )
        pygame .draw .rect (settings.screen ,WHITE ,(bar_x ,bar_y ,bar_w ,bar_h ),2 ,border_radius =5 )

        item_h =78 
        top_y =140 
        content_h =len (ACHIEVEMENTS )*item_h 
        max_scroll =max (0 ,content_h -(HEIGHT -top_y -80 ))
        scroll_y =max (0 ,min (scroll_y ,max_scroll ))
        y_start =top_y -scroll_y 

        for i ,(ach_id ,ach )in enumerate (ACHIEVEMENTS .items ()):
            y =y_start +i *item_h 
            if y <top_y -20 or y >HEIGHT -70 :
                continue 
            unlocked =ach_id in earned_list 
            row_rect =pygame .Rect (60 ,y ,WIDTH -120 ,item_h -10 )
            if unlocked :
                pygame .draw .rect (settings.screen ,(25 ,35 ,25 ),row_rect ,border_radius =8 )
                pygame .draw .rect (settings.screen ,(100 ,200 ,100 ),row_rect ,2 ,border_radius =8 )
            else :
                pygame .draw .rect (settings.screen ,(25 ,25 ,35 ),row_rect ,border_radius =8 )
                pygame .draw .rect (settings.screen ,(70 ,70 ,90 ),row_rect ,2 ,border_radius =8 )
            icon_bg =pygame .Rect (row_rect .x +10 ,row_rect .y +8 ,50 ,50 )
            icon_kind =achievement_icon_kind (ach_id )
            badge =settings .load_image ("ui/badges/%s.png"%icon_kind ,(50 ,50 ))
            if badge is not None :
                if not unlocked :
                    badge =badge .copy ()
                    dim =pygame .Surface ((50 ,50 ),pygame .SRCALPHA )
                    dim .fill ((0 ,0 ,0 ,140 ))
                    badge .blit (dim ,(0 ,0 ))
                settings.screen .blit (badge ,icon_bg .topleft )
            else :
                if unlocked :
                    pygame .draw .rect (settings.screen ,(40 ,60 ,40 ),icon_bg ,border_radius =6 )
                    pygame .draw .rect (settings.screen ,GOLD ,icon_bg ,2 ,border_radius =6 )
                else :
                    pygame .draw .rect (settings.screen ,(35 ,35 ,50 ),icon_bg ,border_radius =6 )
                    pygame .draw .rect (settings.screen ,(70 ,70 ,90 ),icon_bg ,2 ,border_radius =6 )
            draw_achievement_icon (settings.screen ,icon_bg ,icon_kind ,GOLD if unlocked else (80 ,80 ,100 ))
            name_color =GOLD if unlocked else (200 ,200 ,220 )
            name_surf =font .render (ach_name (ach_id ,lang ),True ,name_color )
            settings.screen .blit (name_surf ,(row_rect .x +75 ,row_rect .y +8 ))
            desc_color =(200 ,200 ,220 )if unlocked else (150 ,150 ,170 )
            desc_surf =small_font .render (ach_desc (ach_id ,lang ),True ,desc_color )
            settings.screen .blit (desc_surf ,(row_rect .x +75 ,row_rect .y +34 ))
            if unlocked :
                status_text =get_text ('unlocked',lang )
                status_color =(100 ,255 ,100 )
                status_surf =font .render (status_text ,True ,status_color )
                settings.screen .blit (status_surf ,(row_rect .right -status_surf .get_width ()-15 ,
                row_rect .centery -status_surf .get_height ()//2 ))
            else :
                cur ,goal =get_achievement_progress (ach_id ,data )
                if goal >0 :
                    bar_w2 =200 
                    bar_h2 =8 
                    bar_x2 =row_rect .right -bar_w2 -15 
                    bar_y2 =row_rect .y +22 
                    pygame .draw .rect (settings.screen ,(30 ,30 ,50 ),(bar_x2 ,bar_y2 ,bar_w2 ,bar_h2 ),border_radius =4 )
                    ratio =min (1.0 ,cur /goal )
                    fill_w =int (bar_w2 *ratio )
                    if fill_w >0 :
                        if ratio >=1.0 :
                            c =(100 ,255 ,100 )
                        elif ratio >=0.5 :
                            c =(255 ,200 ,50 )
                        else :
                            c =main_color 
                        pygame .draw .rect (settings.screen ,c ,(bar_x2 ,bar_y2 ,fill_w ,bar_h2 ),border_radius =4 )
                    pygame .draw .rect (settings.screen ,(100 ,100 ,130 ),(bar_x2 ,bar_y2 ,bar_w2 ,bar_h2 ),1 ,border_radius =4 )
                    prog_text =f"{min (cur ,goal )} / {goal }"
                    prog_color =(100 ,255 ,100 )if ratio >=1.0 else (220 ,220 ,240 )
                    prog_surf =small_font .render (prog_text ,True ,prog_color )
                    settings.screen .blit (prog_surf ,(bar_x2 +bar_w2 //2 -prog_surf .get_width ()//2 ,
                    bar_y2 +bar_h2 +2 ))
                else :
                    status_text =get_text ('locked',lang )
                    status_surf =font .render (status_text ,True ,(150 ,100 ,100 ))
                    settings.screen .blit (status_surf ,(row_rect .right -status_surf .get_width ()-15 ,
                    row_rect .centery -status_surf .get_height ()//2 ))

        if max_scroll >0 :
            track_top =top_y 
            track_len =HEIGHT -top_y -80 
            bar_h_scroll =max (40 ,track_len *track_len /content_h )
            bar_y_scroll =track_top +((track_len -bar_h_scroll )*scroll_y /max_scroll )
            thumb_span =track_len -bar_h_scroll 
            track_rect =pygame .Rect (WIDTH -19 ,track_top ,16 ,track_len )
            thumb_rect =pygame .Rect (WIDTH -19 ,bar_y_scroll ,16 ,bar_h_scroll )
            pygame .draw .rect (settings.screen ,GRAY ,(WIDTH -15 ,track_top ,8 ,track_len ),border_radius =4 )
            pygame .draw .rect (settings.screen ,main_color ,(WIDTH -15 ,bar_y_scroll ,8 ,bar_h_scroll ),border_radius =4 )
        else :
            track_rect =None 
            thumb_rect =None 
            thumb_span =0 

        back =pygame .Rect (20 ,HEIGHT -55 ,120 ,40 )
        pygame .draw .rect (settings.screen ,main_color ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,
        back .centery -back_txt .get_height ()//2 ))

        draw_achievement_popups (settings.screen )
        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()

        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return "exit"
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                if back .collidepoint (e .pos ):
                    return "menu"
                if max_scroll >0 and thumb_rect is not None :
                    if thumb_rect .collidepoint (e .pos ):
                        dragging_bar =True 
                        drag_offset =e .pos [1 ]-thumb_rect .y 
                    elif track_rect .collidepoint (e .pos ):
                        dragging_bar =True 
                        drag_offset =thumb_rect .h //2 
                        rel =max (0 ,e .pos [1 ]-track_rect .y -drag_offset )
                        scroll_y =int (rel /thumb_span *max_scroll )if thumb_span >0 else 0 
                        scroll_y =max (0 ,min (scroll_y ,max_scroll ))
            if e .type ==pygame .MOUSEMOTION and dragging_bar :
                if thumb_span >0 :
                    rel =max (0 ,min (thumb_span ,e .pos [1 ]-track_rect .y -drag_offset ))
                    scroll_y =int (rel /thumb_span *max_scroll )
            if e .type ==pygame .MOUSEBUTTONUP and e .button ==1 :
                dragging_bar =False 
            if e .type ==pygame .MOUSEWHEEL :
                scroll_y -=e .y *30 
                scroll_y =max (0 ,min (scroll_y ,max_scroll ))
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_ESCAPE :
                    return "menu"
                if e .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                if e .key ==pygame .K_PAGEUP :
                    scroll_y =max (0 ,scroll_y -200 )
                if e .key ==pygame .K_PAGEDOWN :
                    scroll_y =min (max_scroll ,scroll_y +200 )
