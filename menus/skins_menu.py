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
from game_data.skins import SHIPS, SKINS, SKIN_CATEGORIES, category_name, clamp_weapon_slots, ship_desc, ship_name, skin_name, skins_in_category
from localization import format_number, get_text
from settings import BLACK, GOLD, GRAY, HEIGHT, NEON_BLUE, NEON_GREEN, NEON_RED, WHITE, WIDTH, font, frame_dt, get_theme_color, huge_font, music_manager, screen, small_font, tick_fps, toggle_fullscreen
from ui.draw_utils import draw_achievement_popups, draw_centered, draw_scroll_text


def skins_menu ():
    current_cat_idx =0 
    scroll_y =0 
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
        draw_centered (get_text ('skins',lang ),huge_font ,main_color ,28 )

        if data ["coins"]==-1 :
            coin_display =get_text ('unlimited',lang )
        else :
            coin_display =format_number (data ["coins"],lang )
        draw_scroll_text (f"{get_text ('coins',lang )}: {coin_display }",font ,GOLD ,WIDTH -300 ,25 ,290 )
        tab_w =180 
        tab_h =40 
        tab_gap =8 
        tabs_total_w =len (SKIN_CATEGORIES )*tab_w +(len (SKIN_CATEGORIES )-1 )*tab_gap 
        tabs_x =WIDTH //2 -tabs_total_w //2 
        tab_y =78 
        tab_rects =[]
        for i ,cat in enumerate (SKIN_CATEGORIES ):
            r =pygame .Rect (tabs_x +i *(tab_w +tab_gap ),tab_y ,tab_w ,tab_h )
            tab_rects .append (r )
            selected =(i ==current_cat_idx )
            cat_color =cat ["color"]
            if selected :
                bg =cat_color 
                border =WHITE 
                txt_color =BLACK 
            else :
                bg =(25 ,25 ,40 )
                border =cat_color 
                txt_color =cat_color 
            pygame .draw .rect (settings.screen ,bg ,r ,border_radius =8 )
            pygame .draw .rect (settings.screen ,border ,r ,2 ,border_radius =8 )
            txt =small_font .render (category_name (cat ["key"],lang ),True ,txt_color )
            settings.screen .blit (txt ,(r .centerx -txt .get_width ()//2 ,
            r .centery -txt .get_height ()//2 ))

        cat =SKIN_CATEGORIES [current_cat_idx ]
        cat_key =cat ["key"]
        cat_color =cat ["color"]
        skin_list =skins_in_category (cat_key )

        owned =data .get ("skins_owned",["default"])
        current =data .get ("ship_skin","default")

        click =False 
        mp =pygame .mouse .get_pos ()
        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return 
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                click =True 
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_ESCAPE :
                    return 
                if e .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                if e .key ==pygame .K_LEFT :
                    current_cat_idx =(current_cat_idx -1 )%len (SKIN_CATEGORIES )
                    scroll_y =0 
                if e .key ==pygame .K_RIGHT :
                    current_cat_idx =(current_cat_idx +1 )%len (SKIN_CATEGORIES )
                    scroll_y =0 
                if e .key ==pygame .K_TAB :
                    current_cat_idx =(current_cat_idx +1 )%len (SKIN_CATEGORIES )
                    scroll_y =0 
            if e .type ==pygame .MOUSEWHEEL :
                scroll_y -=e .y *30 

        if click :
            for i ,r in enumerate (tab_rects ):
                if r .collidepoint (mp ):
                    current_cat_idx =i 
                    scroll_y =0 
                    break 

        item_h =70 
        top_y =140 
        content_h =len (skin_list )*item_h 
        max_scroll =max (0 ,content_h -(HEIGHT -top_y -80 ))
        scroll_y =max (0 ,min (scroll_y ,max_scroll ))

        action =None 
        y =top_y -scroll_y 

        if not skin_list :
            empty_txt =font .render ("Пусто"if lang =="ru"else "Empty",True ,GRAY )
            settings.screen .blit (empty_txt ,(WIDTH //2 -empty_txt .get_width ()//2 ,top_y +40 ))

        for skin_id in skin_list :
            skin =SKINS [skin_id ]
            if y +item_h <top_y -10 or y >HEIGHT -70 :
                y +=item_h 
                continue 

            b =pygame .Rect (WIDTH //2 -260 ,y ,520 ,60 )
            is_owned =skin_id in owned 
            is_current =skin_id ==current 

            if data ["coins"]==-1 :
                can_buy =not is_owned 
            else :
                can_buy =data ["coins"]>=skin ["price"]and not is_owned 

            if is_current :
                bg =(30 ,80 ,30 )
                border =NEON_GREEN 
            elif is_owned :
                bg =(30 ,30 ,50 )
                border =cat_color 
            elif can_buy :
                bg =(40 ,35 ,25 )
                border =GOLD 
            else :
                bg =(20 ,20 ,28 )
                border =(70 ,70 ,90 )

            pygame .draw .rect (settings.screen ,bg ,b ,border_radius =8 )
            pygame .draw .rect (settings.screen ,border ,b ,3 ,border_radius =8 )

            preview =pygame .Rect (b .x +10 ,b .y +8 ,44 ,44 )
            pygame .draw .rect (settings.screen ,(15 ,15 ,25 ),preview ,border_radius =6 )
            skin_main =skin ["main"]if skin ["main"]else main_color 
            skin_light =skin ["light"]if skin ["light"]else WHITE 
            pygame .draw .polygon (settings.screen ,skin_main ,[
            (preview .centerx ,preview .y +6 ),
            (preview .x +6 ,preview .y +36 ),
            (preview .centerx ,preview .y +30 ),
            (preview .right -6 ,preview .y +36 )
            ])
            pygame .draw .polygon (settings.screen ,skin_light ,[
            (preview .centerx ,preview .y +6 ),
            (preview .x +6 ,preview .y +36 ),
            (preview .centerx ,preview .y +30 ),
            (preview .right -6 ,preview .y +36 )
            ],2 )

            name_color =GOLD if is_current else WHITE 
            name_surf =font .render (skin_name (skin_id ,lang ),True ,name_color )
            settings.screen .blit (name_surf ,(b .x +70 ,b .y +8 ))

            if is_current :
                status_surf =font .render (get_text ('active',lang ),True ,NEON_GREEN )
            elif is_owned :
                status_surf =font .render (get_text ('owned',lang ),True ,cat_color )
            else :
                price_color =GOLD if can_buy else NEON_RED 
                status_surf =font .render (f"{format_number (skin ['price'],lang )} {get_text ('coins',lang ).lower ()}",True ,price_color )
            settings.screen .blit (status_surf ,(b .x +70 ,b .y +32 ))

            btn =pygame .Rect (b .right -110 ,b .y +15 ,95 ,32 )

            if is_current :
                pygame .draw .rect (settings.screen ,(30 ,60 ,30 ),btn ,border_radius =5 )
                pygame .draw .rect (settings.screen ,NEON_GREEN ,btn ,2 ,border_radius =5 )
                btn_txt =small_font .render (get_text ('active',lang ),True ,NEON_GREEN )
                settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,
                btn .centery -btn_txt .get_height ()//2 ))
            elif is_owned :
                pygame .draw .rect (settings.screen ,cat_color ,btn ,border_radius =5 )
                btn_txt =small_font .render (get_text ('select',lang ),True ,WHITE if cat_color !=GOLD else BLACK )
                settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,
                btn .centery -btn_txt .get_height ()//2 ))
                if click and btn .collidepoint (mp ):
                    action =(skin_id ,"select")
            elif can_buy :
                pygame .draw .rect (settings.screen ,GOLD ,btn ,border_radius =5 )
                btn_txt =small_font .render (get_text ('purchase',lang ),True ,BLACK )
                settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,
                btn .centery -btn_txt .get_height ()//2 ))
                if click and btn .collidepoint (mp ):
                    action =(skin_id ,"buy")
            else :
                pygame .draw .rect (settings.screen ,(60 ,30 ,30 ),btn ,border_radius =5 )
                pygame .draw .rect (settings.screen ,NEON_RED ,btn ,2 ,border_radius =5 )
                btn_txt =small_font .render (get_text ('no',lang ),True ,WHITE )
                settings.screen .blit (btn_txt ,(btn .centerx -btn_txt .get_width ()//2 ,
                btn .centery -btn_txt .get_height ()//2 ))

            y +=item_h 

        if max_scroll >0 :
            bar_h_scroll =max (40 ,(HEIGHT -top_y -80 )*(HEIGHT -top_y -80 )/content_h )
            bar_y_scroll =top_y +((HEIGHT -top_y -80 -bar_h_scroll )*scroll_y /max_scroll )
            pygame .draw .rect (settings.screen ,GRAY ,(WIDTH -15 ,top_y ,8 ,HEIGHT -top_y -80 ),border_radius =4 )
            pygame .draw .rect (settings.screen ,cat_color ,(WIDTH -15 ,bar_y_scroll ,8 ,bar_h_scroll ),border_radius =4 )

        owned_in_cat =sum (1 for sid in skin_list if sid in owned )
        counter =small_font .render (f"{owned_in_cat }/{len (skin_list )}",True ,cat_color )
        settings.screen .blit (counter ,(WIDTH //2 -counter .get_width ()//2 ,top_y -22 ))

        back =pygame .Rect (20 ,HEIGHT -55 ,120 ,40 )
        pygame .draw .rect (settings.screen ,main_color ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,
        back .centery -back_txt .get_height ()//2 ))
        if click and back .collidepoint (mp ):
            return 

        if action :
            skin_id ,kind =action 
            data =load_data ()
            if kind =="select":
                data ["ship_skin"]=skin_id 
                save_data (data )
                music_manager .play_sfx ("ui_click")
            elif kind =="buy":
                skin =SKINS [skin_id ]
                if data ["coins"]!=-1 :
                    data ["coins"]-=skin ["price"]
                if "skins_owned"not in data :
                    data ["skins_owned"]=["default"]
                if skin_id not in data ["skins_owned"]:
                    data ["skins_owned"].append (skin_id )
                data ["ship_skin"]=skin_id 
                save_data (data )
                music_manager .play_sfx ("ui_click")
                check_achievements ()

        draw_achievement_popups (settings.screen )
        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()


def hangar_menu ():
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
        draw_centered ("АНГАР"if lang =="ru"else "HANGAR",huge_font ,main_color ,30 )

        if data ["coins"]==-1 :
            coin_display =get_text ('unlimited',lang )
        else :
            coin_display =format_number (data ["coins"],lang )
        draw_scroll_text (f"{get_text ('coins',lang )}: {coin_display }",font ,GOLD ,WIDTH -300 ,30 ,290 )

        current =data .get ("ship","fighter")
        owned =data .get ("ships_owned",["fighter"])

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

        action =None 
        y =110 
        for sid ,ship in SHIPS .items ():
            b =pygame .Rect (WIDTH //2 -350 ,y ,700 ,100 )
            is_cur =sid ==current 
            is_owned =sid in owned 
            pygame .draw .rect (settings.screen ,(25 ,40 ,30 )if is_cur else (25 ,25 ,35 ),b ,border_radius =8 )
            pygame .draw .rect (settings.screen ,(100 ,220 ,120 )if is_cur else GRAY ,b ,2 ,border_radius =8 )

            name_surf =font .render (ship_name (sid ,lang ),True ,WHITE )
            settings.screen .blit (name_surf ,(b .x +15 ,b .y +10 ))
            desc_surf =small_font .render (ship_desc (sid ,lang ),True ,(190 ,190 ,210 ))
            settings.screen .blit (desc_surf ,(b .x +15 ,b .y +38 ))
            stats =(f"HP x{ship ['hp']:.2f}   DMG x{ship ['damage']:.2f}   "
            f"FIRE x{ship ['fire']:.2f}   BULLET x{ship ['bullet']:.2f}   SLOTS {ship ['slots']}")
            stats_surf =small_font .render (stats ,True ,NEON_BLUE )
            settings.screen .blit (stats_surf ,(b .x +15 ,b .y +64 ))

            if is_cur :
                st =small_font .render ("ВЫБРАН"if lang =="ru"else "SELECTED",True ,NEON_GREEN )
                settings.screen .blit (st ,(b .right -140 ,b .y +42 ))
            elif is_owned :
                btn =pygame .Rect (b .right -150 ,b .y +32 ,135 ,36 )
                pygame .draw .rect (settings.screen ,main_color ,btn ,border_radius =6 )
                st =small_font .render ("ВЫБРАТЬ"if lang =="ru"else "SELECT",True ,WHITE )
                settings.screen .blit (st ,(btn .centerx -st .get_width ()//2 ,btn .centery -st .get_height ()//2 ))
                if click and btn .collidepoint (mp ):
                    action =("select",sid )
            else :
                price =ship ["price"]
                can_buy =data ["coins"]==-1 or data ["coins"]>=price 
                btn =pygame .Rect (b .right -150 ,b .y +32 ,135 ,36 )
                pygame .draw .rect (settings.screen ,GOLD if can_buy else NEON_RED ,btn ,border_radius =6 )
                pt =small_font .render (f"{format_number (price ,lang )} {get_text ('coins',lang ).lower ()}",
                True ,BLACK if can_buy else WHITE )
                settings.screen .blit (pt ,(btn .centerx -pt .get_width ()//2 ,btn .centery -pt .get_height ()//2 ))
                if click and btn .collidepoint (mp )and can_buy :
                    action =("buy",sid ,price )
            y +=115 

        if action :
            data =load_data ()
            if action [0 ]=="buy":
                _ ,sid ,price =action 
                if data ["coins"]!=-1 :
                    data ["coins"]-=price 
                if sid not in data ["ships_owned"]:
                    data ["ships_owned"].append (sid )
                data ["ship"]=sid 
                clamp_weapon_slots (data ,sid )
                save_data (data )
                music_manager .play_sfx ("ui_click")
                check_achievements ()
            else :
                _ ,sid =action 
                data ["ship"]=sid 
                clamp_weapon_slots (data ,sid )
                save_data (data )
                music_manager .play_sfx ("ui_click")

        back =pygame .Rect (20 ,HEIGHT -55 ,120 ,40 )
        pygame .draw .rect (settings.screen ,main_color ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,back .centery -back_txt .get_height ()//2 ))
        if click and back .collidepoint (mp ):
            return "menu"

        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()
