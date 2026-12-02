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
from localization import get_text
from settings import BLACK, BLAZAR_YELLOW, DARK_GRAY, GOLD, GRAY, HEIGHT, NEON_GREEN, NEON_PURPLE, NEON_YELLOW, ORANGE_DIM, WHITE, WIDTH, big_font, font, frame_dt, get_theme_color, music_manager, screen, small_font, tick_fps, toggle_fullscreen
from ui.draw_utils import draw_centered


def daily_reward_menu ():
    base_rewards =[50 ,75 ,100 ,125 ,150 ,175 ,200 ,225 ,250 ]
    big_day_reward =500 
    COOLDOWN_SEC =24 *60 *60 

    claimed_flash =0 
    pulse =0 

    while True :
        data =load_data ()
        lang =data .get ("language","en")
        main_color =get_theme_color (data .get ("color_theme","orange"),"main")

        last_time =data .get ("last_reward_time",0 )
        streak =data .get ("daily_streak",0 )
        now_ts =time .time ()

        elapsed =now_ts -last_time if last_time >0 else COOLDOWN_SEC +1 
        can_claim =elapsed >=COOLDOWN_SEC 

        if last_time >0 and elapsed >COOLDOWN_SEC *2 and streak >0 :
            streak =0 
            data ["daily_streak"]=0 
            save_data (data )

        if can_claim :
            current_day =streak +1 
        else :
            current_day =streak 

        cycle_index =(current_day -1 )%10 
        cycle_start =current_day -cycle_index 

        settings.screen .fill (BLACK )
        set_meteor_mode ("menu")
        star_field .update (frame_dt ())
        star_field .draw ()
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")

        draw_centered (get_text ('daily_reward',lang ),big_font ,GOLD ,30 )

        sub_text =f"День {current_day }"if lang =="ru"else f"Day {current_day }"
        sub_color =WHITE 
        if not can_claim :
            sub_text +=" — приходи завтра"if lang =="ru"else " — come back tomorrow"
            sub_color =(180 ,180 ,200 )
        sub_surf =small_font .render (sub_text ,True ,sub_color )
        settings.screen .blit (sub_surf ,(WIDTH //2 -sub_surf .get_width ()//2 ,65 ))

        cell_size =120 
        cell_gap =10 
        grid_w =3 *cell_size +2 *cell_gap 
        grid_h =3 *cell_size +2 *cell_gap 
        big_h =85 
        timer_h =70 
        gap_between =14 
        padding =16 

        total_w =grid_w +padding *2 
        total_h =grid_h +gap_between +big_h +gap_between +timer_h +padding *2 

        block_x =WIDTH //2 -total_w //2 
        block_y =95 

        outer_rect =pygame .Rect (block_x ,block_y ,total_w ,total_h )
        pygame .draw .rect (settings.screen ,(18 ,18 ,30 ),outer_rect ,border_radius =14 )
        pygame .draw .rect (settings.screen ,main_color ,outer_rect ,3 ,border_radius =14 )

        grid_x =block_x +padding 
        grid_y =block_y +padding 

        for i in range (9 ):
            row =i //3 
            col =i %3 
            cell_x =grid_x +col *(cell_size +cell_gap )
            cell_y =grid_y +row *(cell_size +cell_gap )

            day_num =cycle_start +i 
            cell_rect =pygame .Rect (cell_x ,cell_y ,cell_size ,cell_size )

            if day_num <current_day :
                bg =(30 ,70 ,30 )
                border =NEON_GREEN 
                coin_color =GOLD 
                txt_color =WHITE 
                got =True 
            elif day_num ==current_day and can_claim :
                pulse_val =0.5 +0.5 *math .sin (pulse *0.1 )
                bg =(int (60 +40 *pulse_val ),int (50 +30 *pulse_val ),30 )
                border =GOLD 
                coin_color =GOLD 
                txt_color =WHITE 
                got =False 
            else :
                bg =(30 ,30 ,45 )
                border =GRAY 
                coin_color =(90 ,90 ,110 )
                txt_color =(130 ,130 ,150 )
                got =False 

            pygame .draw .rect (settings.screen ,bg ,cell_rect ,border_radius =8 )
            pygame .draw .rect (settings.screen ,border ,cell_rect ,2 ,border_radius =8 )

            day_text =f"День {day_num }"if lang =="ru"else f"Day {day_num }"
            day_surf =small_font .render (day_text ,True ,txt_color )
            settings.screen .blit (day_surf ,(cell_rect .centerx -day_surf .get_width ()//2 ,cell_rect .y +8 ))

            icon_cy =cell_rect .centery +16 
            if got :
                check =font .render ("OK",True ,NEON_GREEN )
                settings.screen .blit (check ,(cell_rect .centerx -check .get_width ()//2 ,
                icon_cy -check .get_height ()//2 ))
            else :
                coin_r =24 
                pygame .draw .circle (settings.screen ,coin_color ,(cell_rect .centerx ,icon_cy ),coin_r )
                pygame .draw .circle (settings.screen ,BLAZAR_YELLOW if coin_color ==GOLD else (60 ,60 ,80 ),
                (cell_rect .centerx ,icon_cy ),coin_r ,2 )
                reward_val =base_rewards [i ]+(day_num //10 )*25 
                val_text =small_font .render (str (reward_val ),True ,
                BLACK if coin_color ==GOLD else (60 ,60 ,80 ))
                settings.screen .blit (val_text ,(cell_rect .centerx -val_text .get_width ()//2 ,
                icon_cy -val_text .get_height ()//2 ))

        big_day_num =cycle_start +9 
        big_x =grid_x 
        big_w =grid_w 
        big_y =grid_y +grid_h +gap_between 
        day10_rect =pygame .Rect (big_x ,big_y ,big_w ,big_h )

        if big_day_num <current_day :
            big_bg =(30 ,90 ,30 )
            big_border =NEON_GREEN 
            big_got =True 
        elif big_day_num ==current_day and can_claim :
            pulse_val =0.5 +0.5 *math .sin (pulse *0.1 )
            big_bg =(int (70 +40 *pulse_val ),int (40 +30 *pulse_val ),20 )
            big_border =GOLD 
            big_got =False 
        else :
            big_bg =(35 ,30 ,45 )
            big_border =NEON_PURPLE 
            big_got =False 

        pygame .draw .rect (settings.screen ,big_bg ,day10_rect ,border_radius =10 )
        pygame .draw .rect (settings.screen ,big_border ,day10_rect ,3 ,border_radius =10 )

        big_text =f"ДЕНЬ {big_day_num }"if lang =="ru"else f"DAY {big_day_num }"
        big_surf =font .render (big_text ,True ,GOLD if big_day_num >=current_day else NEON_GREEN )
        settings.screen .blit (big_surf ,(day10_rect .x +20 ,day10_rect .centery -big_surf .get_height ()//2 ))

        big_reward =big_day_reward +(big_day_num //10 -1 )*200 
        reward_big_text =f"+{big_reward } монет"if lang =="ru"else f"+{big_reward } coins"
        reward_big_surf =small_font .render (reward_big_text ,True ,NEON_YELLOW )
        settings.screen .blit (reward_big_surf ,(day10_rect .centerx -reward_big_surf .get_width ()//2 +20 ,
        day10_rect .centery -reward_big_surf .get_height ()//2 ))

        coin_cx =day10_rect .right -55 
        coin_cy =day10_rect .centery 
        if big_got :
            check =font .render ("OK",True ,NEON_GREEN )
            settings.screen .blit (check ,(coin_cx -check .get_width ()//2 ,coin_cy -check .get_height ()//2 ))
        else :
            pygame .draw .circle (settings.screen ,GOLD ,(coin_cx ,coin_cy ),24 )
            pygame .draw .circle (settings.screen ,BLAZAR_YELLOW ,(coin_cx ,coin_cy ),24 ,2 )
            star =small_font .render (str (big_day_num ),True ,BLACK )
            settings.screen .blit (star ,(coin_cx -star .get_width ()//2 ,coin_cy -star .get_height ()//2 ))

        timer_y =big_y +big_h +gap_between 
        timer_rect =pygame .Rect (grid_x ,timer_y ,grid_w ,timer_h )
        pygame .draw .rect (settings.screen ,(20 ,20 ,35 ),timer_rect ,border_radius =10 )

        if can_claim :
            timer_text ="НАГРАДА ДОСТУПНА!"if lang =="ru"else "REWARD AVAILABLE!"
            timer_surf =font .render (timer_text ,True ,NEON_GREEN )
            settings.screen .blit (timer_surf ,(timer_rect .centerx -timer_surf .get_width ()//2 ,
            timer_rect .centery -timer_surf .get_height ()//2 ))
        else :
            remaining =(last_time +COOLDOWN_SEC )-now_ts 
            total_secs =max (0 ,int (remaining ))
            hours =total_secs //3600 
            mins =(total_secs %3600 )//60 
            secs_show =total_secs %60 

            label ="Следующая награда через:"if lang =="ru"else "Next reward in:"
            label_surf =small_font .render (label ,True ,(180 ,180 ,200 ))
            settings.screen .blit (label_surf ,(timer_rect .centerx -label_surf .get_width ()//2 ,timer_rect .y +10 ))

            time_str =f"{hours :02d} : {mins :02d} : {secs_show :02d}"
            time_surf =big_font .render (time_str ,True ,GOLD )
            settings.screen .blit (time_surf ,(timer_rect .centerx -time_surf .get_width ()//2 ,timer_rect .y +30 ))

        btn =None 
        btn_y =block_y +total_h +25 
        if can_claim :
            btn_w =280 
            btn_h =50 
            btn_x =WIDTH //2 -btn_w //2 
            btn =pygame .Rect (btn_x ,btn_y ,btn_w ,btn_h )

            mp =pygame .mouse .get_pos ()
            hovered =btn .collidepoint (mp )
            pulse_val =0.7 +0.3 *math .sin (pulse *0.1 )
            btn_bg =(int (60 +80 *pulse_val ),int (140 +40 *pulse_val ),60 )if hovered else (40 ,140 ,50 )

            pygame .draw .rect (settings.screen ,btn_bg ,btn ,border_radius =12 )
            pygame .draw .rect (settings.screen ,GOLD if hovered else WHITE ,btn ,3 ,border_radius =12 )

            btn_surf =big_font .render (get_text ('claim',lang ),True ,WHITE )
            settings.screen .blit (btn_surf ,(btn .centerx -btn_surf .get_width ()//2 ,
            btn .centery -btn_surf .get_height ()//2 ))

        if claimed_flash >0 :
            claimed_flash -=frame_dt ()
            cycle_idx =(current_day -1 )%10 
            if cycle_idx <9 :
                reward_val =base_rewards [cycle_idx ]+(current_day //10 )*25 
            else :
                reward_val =big_day_reward +(current_day //10 -1 )*200 
            flash_text =f"+{reward_val }!"
            flash_surf =big_font .render (flash_text ,True ,GOLD )
            settings.screen .blit (flash_surf ,(WIDTH //2 -flash_surf .get_width ()//2 ,btn_y +5 ))

        back =pygame .Rect (20 ,HEIGHT -55 ,140 ,40 )
        mp =pygame .mouse .get_pos ()
        back_hover =back .collidepoint (mp )
        pygame .draw .rect (settings.screen ,ORANGE_DIM if back_hover else DARK_GRAY ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,
        back .centery -back_txt .get_height ()//2 ))

        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()
        pulse +=frame_dt ()

        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return 
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_ESCAPE or e .key ==pygame .K_RETURN :
                    return 
                if e .key ==pygame .K_F11 :
                    toggle_fullscreen ()
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                if back .collidepoint (e .pos ):
                    return 
                if can_claim and btn and btn .collidepoint (e .pos ):
                    data =load_data ()
                    cycle_idx =(current_day -1 )%10 
                    if cycle_idx <9 :
                        reward =base_rewards [cycle_idx ]+(current_day //10 )*25 
                    else :
                        reward =big_day_reward +(current_day //10 -1 )*200 
                    if data ["coins"]!=-1 :
                        data ["coins"]+=reward 
                    data ["total_coins_earned"]=data .get ("total_coins_earned",0 )+reward 
                    data ["last_reward_time"]=time .time ()
                    data ["last_daily_reward"]=datetime .date .today ().toordinal ()
                    data ["daily_streak"]=streak +1 
                    data ["daily_claims"]=data .get ("daily_claims",0 )+1 
                    save_data (data )
                    music_manager .play_sfx ("achievement")
                    check_achievements ()
                    claimed_flash =90 
