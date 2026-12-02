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
from core.bullets import HomingRocket, acquire_rocket_target, bullet_hits
from core.enemies import EnemyLaser, EnemyShooter, spawn_random_enemy
from core.items import Explosion
from core.player import Player
from data_manager import load_data, register_kill, save_data
from effects.meteors import set_meteor_mode
from effects.particles import draw_all_fx, spawn_dust, spawn_shards, update_all_fx
from effects.weather import star_field
from game_data.achievements import check_achievements
from localization import format_number, get_text
from menus.pause_menu import pause_menu
from settings import BLACK, HEIGHT, NEON_YELLOW, ORANGE_DIM, WHITE, WIDTH, big_font, font, get_theme_color, info, music_manager, screen, tick_fps, toggle_fullscreen, update_discord
from ui.draw_utils import draw_achievement_popups
from ui.hud import draw_end_overlay, draw_hud


def trial_game ():
    data =load_data ()
    lang =data .get ("language","en")
    color_theme =data .get ("color_theme","orange")
    current_level =data .get ("campaign_level",1 )
    update_discord ("Испытание")
    music_manager .play_music ("battle")
    player =Player (data ,trial_mode =True )

    enemies_to_kill =15 +current_level //2 
    enemies_killed =0 
    enemies ,bullets ,coins ,explosions ,magnets ,powerups =[],[],[],[],[],[]
    magnet_active_time =0 
    timer =0 
    diff =3 +current_level //4 
    game_over =False 
    level_complete =False 
    max_enemies =min (6 ,3 +current_level //6 )
    dt =1.0 
    win_timer =0 
    lose_timer =0 

    continue_btn =pygame .Rect (WIDTH //2 -130 ,HEIGHT //2 +60 ,260 ,55 )

    def fire_player_shots ():
        shots =player .shoot ()
        if shots :
            bullets .extend (shots )
            music_manager .play_sfx ("shoot")
            for s in shots :
                if isinstance (s ,HomingRocket ):
                    acquire_rocket_target (s ,enemies )

    while True :
        for event in pygame .event .get ():
            if event .type ==pygame .QUIT :
                return "exit"
            if event .type ==pygame .KEYDOWN :
                if event .key ==pygame .K_ESCAPE and not game_over and not level_complete :
                    result =pause_menu (lang )
                    if result =="menu":
                        return "menu"
                    elif result =="exit":
                        return "exit"
                if event .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                if event .key ==pygame .K_RETURN and (game_over or level_complete ):
                    return "menu"
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and not game_over and not level_complete :
                fire_player_shots ()
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and (game_over or level_complete ):
                if continue_btn .collidepoint (event .pos ):
                    return "menu"

        if not game_over and not level_complete :
            player .update (dt )
            if pygame .mouse .get_pressed ()[0 ]or (getattr (player ,"control_mode","mouse")=="wasd" and pygame .key .get_pressed ()[pygame .K_SPACE ]):
                fire_player_shots ()

            timer +=dt 
            spawn_rate =max (20 ,50 -diff )
            if enemies_killed +len (enemies )<enemies_to_kill :
                if timer >spawn_rate and len (enemies )<max_enemies :
                    timer =0 
                    enemies .append (spawn_random_enemy (diff ))

            if enemies_killed >=enemies_to_kill and len (enemies )==0 and not level_complete :
                level_complete =True 
                win_timer =pygame .time .get_ticks ()
                bonus =100 +current_level *15 
                if data ["coins"]!=-1 :
                    data ["coins"]+=bonus 
                data ["total_coins_earned"]=data .get ("total_coins_earned",0 )+bonus 
                data ["coins_today"]=data .get ("coins_today",0 )+bonus 
                save_data (data )
                check_achievements ()

            for b in bullets [:]:
                b .update (dt )
                if b .y <-30 or getattr (b ,"life",1 )<=0 :
                    if b in bullets :
                        bullets .remove (b )

            for e in enemies [:]:
                e .update (player .x ,player .y ,dt )

                if isinstance (e ,EnemyShooter ):
                    e .update_bullets (dt )
                    for eb in e .bullets [:]:
                        if eb .get_rect ().colliderect (player .get_rect ()):
                            player .take_damage (1 )
                            if eb in e .bullets :
                                e .bullets .remove (eb )
                            music_manager .play_sfx ("hit")
                            if player .hp <=0 :
                                game_over =True 

                if isinstance (e ,EnemyLaser )and e .laser_hits_player (player ):
                    player .take_damage (1 )
                    music_manager .play_sfx ("hit")
                    if player .hp <=0 :
                        game_over =True 

                if e .get_rect ().colliderect (player .get_rect ()):
                    player .take_damage (1 )
                    explosions .append (Explosion (e .x ,e .y ,15 ,color_theme ))
                    spawn_dust (e .x ,e .y ,e .color ,6 )
                    spawn_shards (e .x ,e .y ,e .color ,10 ,5 )
                    music_manager .play_sfx ("hit")
                    if e in enemies :
                        enemies .remove (e )
                    if player .hp <=0 :
                        game_over =True 
                    continue 

                if e .y >HEIGHT +50 :
                    if e in enemies :
                        enemies .remove (e )

            for b in bullets [:]:
                for e in enemies [:]:
                    if bullet_hits (b ,e ):
                        killed =e .take_damage_from_bullet (b .dmg )
                        if getattr (e ,"split_into",None ):
                            enemies .extend (e .split_into )
                            e .split_into =None 
                        if killed :
                            explosions .append (Explosion (e .x ,e .y ,15 ,color_theme ))
                            spawn_dust (e .x ,e .y ,e .color ,8 )
                            spawn_shards (e .x ,e .y ,e .color ,14 ,5 )
                            music_manager .play_sfx ("explosion")
                            if e in enemies :
                                enemies .remove (e )
                            enemies_killed +=1 
                            register_kill (data ,getattr (b ,"wid",0 ))
                        if getattr (b ,"piercing",False ):
                            continue 
                        if b in bullets :
                            bullets .remove (b )
                        break 

            for ex in explosions [:]:
                ex .update (dt )
                if ex .life <=0 :
                    if ex in explosions :
                        explosions .remove (ex )

            if game_over and lose_timer ==0 :
                lose_timer =pygame .time .get_ticks ()

        dt =tick_fps ()
        set_meteor_mode ("battle")
        settings.screen .fill (BLACK )
        star_field .update (dt )
        star_field .draw ()
        update_all_fx (dt )
        draw_all_fx (settings.screen ,"back")

        for b in bullets :
            b .draw ()
        for e in enemies :
            e .draw ()
        for ex in explosions :
            ex .draw ()
        player .draw ()
        draw_all_fx (settings.screen ,"front")

        draw_hud (player ,0 ,0 ,0 ,0 ,"TRIAL",0 ,None ,current_level ,0 ,lang )

        display_killed =min (enemies_killed ,enemies_to_kill )
        info =font .render (f"{get_text ('enemies',lang )}: {display_killed }/{enemies_to_kill }",True ,WHITE )
        settings.screen .blit (info ,(WIDTH //2 -info .get_width ()//2 ,92 ))

        if game_over :
            elapsed =pygame .time .get_ticks ()-lose_timer if lose_timer else 0 
            if not draw_end_overlay (settings.screen ,get_text ('game_over',lang ),(180 ,0 ,30 ),elapsed ):
                pass 
            else :
                mouse_pos =pygame .mouse .get_pos ()
                btn_color =get_theme_color (color_theme ,"main")if continue_btn .collidepoint (mouse_pos )else ORANGE_DIM 
                pygame .draw .rect (settings.screen ,btn_color ,continue_btn ,border_radius =10 )
                pygame .draw .rect (settings.screen ,WHITE ,continue_btn ,3 ,border_radius =10 )
                cont_txt =big_font .render (get_text ('main_menu',lang ),True ,WHITE )
                settings.screen .blit (cont_txt ,(continue_btn .centerx -cont_txt .get_width ()//2 ,
                continue_btn .centery -cont_txt .get_height ()//2 ))

        if level_complete :
            elapsed =pygame .time .get_ticks ()-win_timer if win_timer else 0 
            if not draw_end_overlay (settings.screen ,get_text ('level_complete',lang ),(255 ,200 ,50 ),elapsed ):
                pass 
            else :
                reward_text =font .render (f"{get_text ('reward',lang )}: +{format_number (100 +current_level *15 ,lang )} {get_text ('coins',lang ).lower ()}",True ,NEON_YELLOW )
                settings.screen .blit (reward_text ,(WIDTH //2 -reward_text .get_width ()//2 ,HEIGHT //2 -30 ))
                mouse_pos =pygame .mouse .get_pos ()
                btn_color =get_theme_color (color_theme ,"main")if continue_btn .collidepoint (mouse_pos )else ORANGE_DIM 
                pygame .draw .rect (settings.screen ,btn_color ,continue_btn ,border_radius =10 )
                pygame .draw .rect (settings.screen ,WHITE ,continue_btn ,3 ,border_radius =10 )
                cont_txt =big_font .render (get_text ('main_menu',lang ),True ,WHITE )
                settings.screen .blit (cont_txt ,(continue_btn .centerx -cont_txt .get_width ()//2 ,
                continue_btn .centery -cont_txt .get_height ()//2 ))

        draw_achievement_popups (settings.screen )
        flip ()
