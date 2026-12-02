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
from core.bullets import HomingRocket, LaserBeam, PlasmaBullet, ShotgunPellet, WingmanBullet, acquire_rocket_target, bullet_hits
from core.enemies import EnemyLaser, EnemyShooter, spawn_random_enemy
from core.items import Coin, Explosion, Magnet, Powerup
from core.player import Player
from core.wingman import Wingman
from data_manager import load_data, register_kill, save_data
from effects.meteors import set_meteor_mode
from effects.particles import draw_all_fx, spawn_dust, spawn_shards, update_all_fx
from effects.weather import star_field
from game_data.achievements import check_achievements
from localization import get_text
from menus.pause_menu import pause_menu
from settings import BLACK, GOLD, HEIGHT, WHITE, WIDTH, font, info, music_manager, screen, tick_fps, toggle_fullscreen, update_discord
from ui.draw_utils import draw_achievement_popups
from ui.hud import draw_end_overlay, draw_hud


def survival_game ():
    data =load_data ()
    lang =data .get ("language","en")
    color_theme =data .get ("color_theme","orange")
    update_discord ("Выживание")
    music_manager .play_music ("battle")
    player =Player (data )

    wingmen_count =data .get ("wingmen",0 )
    wingmen =[]
    if wingmen_count >=1 :
        wingmen .append (Wingman (-1 ,color_theme ))
    if wingmen_count >=2 :
        wingmen .append (Wingman (1 ,color_theme ))
    wingman_bullets =[]
    wm_dmg_mult =1.0 +(data .get ("wingman_damage_lvl",1 )-1 )*0.25 
    wm_fire_mult =1.0 +(data .get ("wingman_speed_lvl",1 )-1 )*0.15 

    bullets ,enemies ,coins ,explosions ,magnets ,powerups =[],[],[],[],[],[]
    magnet_active_time =0 
    shield_active_time =0 
    score =0 
    elapsed_time =0.0 
    spawn_timer =0 
    game_over =False 
    dt =1.0 
    lose_timer =0 

    def fire_player_shots ():
        nonlocal wingman_bullets 
        shots =player .shoot ()
        if shots :
            bullets .extend (shots )
            music_manager .play_sfx ("shoot")
            for s in shots :
                if isinstance (s ,HomingRocket ):
                    acquire_rocket_target (s ,enemies )
        ww_type =data .get ("wingman_weapon_type",0 )
        for wm in wingmen :
            wingman_bullets .extend (wm .fire (ww_type ,player .damage *0.4 *wm_dmg_mult ,
            player .bullet_speed *1.2 ,color_theme ,wm_fire_mult ))

    while True :
        for event in pygame .event .get ():
            if event .type ==pygame .QUIT :
                return 
            if event .type ==pygame .KEYDOWN :
                if event .key ==pygame .K_ESCAPE and not game_over :
                    result =pause_menu (lang )
                    if result =="menu":
                        return 
                    elif result =="exit":
                        pygame .quit ()
                        sys .exit ()
                if event .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                if event .key ==pygame .K_RETURN and game_over :
                    return 
                if event .key in (pygame .K_1 ,pygame .K_2 ,pygame .K_3 ):
                    slot_idx =event .key -pygame .K_1 
                    if data .get ("weapon_slots",[0 ,-1 ,-1 ])[slot_idx ]!=-1 :
                        data ["active_slot"]=slot_idx 
                        save_data (data )
                        player .weapon_type =data ["weapon_slots"][slot_idx ]
                        music_manager .play_sfx ("coin")
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and not game_over :
                fire_player_shots ()

        if not game_over :
            player .update (dt )
            for wm in wingmen :
                wm .update (player .x ,player .y ,dt )
            if pygame .mouse .get_pressed ()[0 ]or (getattr (player ,"control_mode","mouse")=="wasd" and pygame .key .get_pressed ()[pygame .K_SPACE ]):
                fire_player_shots ()

            elapsed_time +=dt /60.0 
            diff =int (elapsed_time /10 )+1 
            spawn_rate =max (15 ,50 -diff *2 )
            spawn_timer +=dt 
            if spawn_timer >spawn_rate :
                spawn_timer =0 
                enemies .append (spawn_random_enemy (diff ))

            if magnet_active_time >0 :
                magnet_active_time -=dt 
                for c in coins :
                    c .attracting =True 
                if magnet_active_time <=0 :
                    for c in coins :
                        c .attracting =False 

            if shield_active_time >0 :
                shield_active_time -=dt 
                player .invulnerable =max (player .invulnerable ,1.0 )

            for b in bullets [:]:
                b .update (dt )
                if b .y <-30 or getattr (b ,"life",1 )<=0 :
                    if b in bullets :
                        bullets .remove (b )
            for b in wingman_bullets [:]:
                b .update (dt )
                if b .y <-30 :
                    if b in wingman_bullets :
                        wingman_bullets .remove (b )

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
                            continue 
                        hit_wm =False 
                        for wm in wingmen :
                            if wm .dead :
                                continue 
                            if eb .get_rect ().colliderect (wm .get_rect ()):
                                wm .take_damage (1 )
                                if eb in e .bullets :
                                    e .bullets .remove (eb )
                                music_manager .play_sfx ("hit")
                                hit_wm =True 
                                break 
                        if hit_wm :
                            continue 

                if isinstance (e ,EnemyLaser )and e .laser_hits_player (player ):
                    player .take_damage (1 )
                    music_manager .play_sfx ("hit")
                    if player .hp <=0 :
                        game_over =True 

                if isinstance (e ,EnemyLaser )and e .laser_active :
                    for wm in wingmen :
                        if wm .dead :
                            continue 
                        px ,py =wm .x ,wm .y 
                        x1 ,y1 =e .x ,e .y 
                        x2 =x1 +math .cos (e .laser_angle )*2000 
                        y2 =y1 +math .sin (e .laser_angle )*2000 
                        dx ,dy =x2 -x1 ,y2 -y1 
                        denom =dx *dx +dy *dy 
                        if denom ==0 :
                            continue 
                        t =((px -x1 )*dx +(py -y1 )*dy )/denom 
                        t =max (0 ,min (1 ,t ))
                        cx =x1 +t *dx 
                        cy =y1 +t *dy 
                        if math .hypot (px -cx ,py -cy )<25 :
                            wm .take_damage (1 )
                            music_manager .play_sfx ("hit")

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

                wm_collision =False 
                for wm in wingmen :
                    if wm .dead :
                        continue 
                    if e .get_rect ().colliderect (wm .get_rect ()):
                        wm .take_damage (2 )
                        explosions .append (Explosion (e .x ,e .y ,15 ,color_theme ))
                        spawn_dust (e .x ,e .y ,e .color ,6 )
                        spawn_shards (e .x ,e .y ,e .color ,10 ,5 )
                        music_manager .play_sfx ("hit")
                        if e in enemies :
                            enemies .remove (e )
                            score +=10 +diff 
                            register_kill (data )
                        wm_collision =True 
                        break 
                if wm_collision :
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
                            coins .append (Coin (e .x ,e .y ,e .coin ))
                            music_manager .play_sfx ("explosion")
                            if random .random ()<0.07 :
                                magnets .append (Magnet (e .x ,e .y ))
                            if random .random ()<0.03 :
                                kind =random .choice (["bomb","shield"])
                                powerups .append (Powerup (e .x ,e .y ,kind ))
                            e .bullets .clear ()
                            if e in enemies :
                                enemies .remove (e )
                            score +=10 +diff 
                            player .add_xp (10 )
                            register_kill (data ,getattr (b ,"wid",0 ))
                            check_achievements ()
                        if getattr (b ,"piercing",False ):
                            continue 
                        if b in bullets :
                            bullets .remove (b )
                        break 

            for b in wingman_bullets [:]:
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
                            coins .append (Coin (e .x ,e .y ,e .coin ))
                            music_manager .play_sfx ("explosion")
                            e .bullets .clear ()
                            if e in enemies :
                                enemies .remove (e )
                            score +=10 +diff 
                            player .add_xp (10 )
                            register_kill (data ,getattr (b ,"wid",0 ))
                            check_achievements ()
                        if getattr (b ,"piercing",False ):
                            continue 
                        if b in wingman_bullets :
                            wingman_bullets .remove (b )
                        break 

            for m in magnets [:]:
                m .update (dt )
                if m .get_rect ().colliderect (player .get_rect ()):
                    magnet_active_time =300 
                    if m in magnets :
                        magnets .remove (m )
                    data ["total_magnets_used"]=data .get ("total_magnets_used",0 )+1 
                    save_data (data )
                    music_manager .play_sfx ("powerup")
                    check_achievements ()
                    continue 
                if m .y >HEIGHT +30 or m .life <=0 :
                    if m in magnets :
                        magnets .remove (m )

            for p in powerups [:]:
                p .update (dt )
                if p .get_rect ().colliderect (player .get_rect ()):
                    if p .kind =="bomb":
                        for e in enemies [:]:
                            explosions .append (Explosion (e .x ,e .y ,20 ,color_theme ))
                            spawn_dust (e .x ,e .y ,e .color ,10 )
                            spawn_shards (e .x ,e .y ,e .color ,16 ,6 )
                            coins .append (Coin (e .x ,e .y ,e .coin ))
                            register_kill (data ,persist =False )
                        enemies .clear ()
                        music_manager .play_sfx ("bomb")
                    elif p .kind =="shield":
                        shield_active_time =480 
                        player .invulnerable =1.0 
                        music_manager .play_sfx ("shield")
                    if p in powerups :
                        powerups .remove (p )
                    continue 
                if p .y >HEIGHT +30 or p .life <=0 :
                    if p in powerups :
                        powerups .remove (p )

            for c in coins [:]:
                c .update (dt ,player .x ,player .y )
                if c .get_rect ().colliderect (player .get_rect ()):
                    data =load_data ()
                    if data ["coins"]!=-1 :
                        data ["coins"]+=c .v 
                    data ["total_coins_earned"]=data .get ("total_coins_earned",0 )+c .v 
                    data ["coins_today"]=data .get ("coins_today",0 )+c .v 
                    save_data (data )
                    music_manager .play_sfx ("coin")
                    if c in coins :
                        coins .remove (c )
                    continue 
                if not c .attracting and c .y >HEIGHT +20 :
                    if c in coins :
                        coins .remove (c )

            for ex in explosions [:]:
                ex .update (dt )
                if ex .life <=0 :
                    if ex in explosions :
                        explosions .remove (ex )

            if int (elapsed_time )>data .get ("survival_best_time",0 ):
                data ["survival_best_time"]=int (elapsed_time )
                save_data (data )
                check_achievements ()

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
        for b in wingman_bullets :
            b .draw ()
        for e in enemies :
            e .draw ()
        for m in magnets :
            m .draw ()
        for p in powerups :
            p .draw ()
        for c in coins :
            c .draw ()
        for ex in explosions :
            ex .draw ()
        for wm in wingmen :
            wm .draw ()
        player .draw ()
        draw_all_fx (settings.screen ,"front")

        effects =[]
        if magnet_active_time >0 :
            effects .append (("magnet",magnet_active_time /60.0 ))
        if shield_active_time >0 :
            effects .append (("shield",shield_active_time /60.0 ))
        draw_hud (player ,0 ,0 ,0 ,score ,"SURVIVAL",0 ,None ,0 ,wingmen_count ,lang ,elapsed_time ,effects =effects )

        best =data .get ("survival_best_time",0 )
        info =font .render (f"{get_text ('survival_time',lang )}: {int (elapsed_time )}s   {get_text ('survival_best',lang )}: {best }s",True ,GOLD )
        settings.screen .blit (info ,(WIDTH //2 -info .get_width ()//2 ,92 ))

        if game_over :
            elapsed =pygame .time .get_ticks ()-lose_timer if lose_timer else 0 
            if draw_end_overlay (settings.screen ,get_text ('game_over',lang ),(180 ,0 ,30 ),elapsed ):
                final =font .render (f"{get_text ('survival_time',lang )}: {int (elapsed_time )}s",True ,GOLD )
                settings.screen .blit (final ,(WIDTH //2 -final .get_width ()//2 ,HEIGHT //2 -10 ))
                t2 =font .render (get_text ('restart',lang ),True ,WHITE )
                settings.screen .blit (t2 ,(WIDTH //2 -t2 .get_width ()//2 ,HEIGHT //2 +40 ))
                keys =pygame .key .get_pressed ()
                if keys [pygame .K_r ]:
                    return "retry"

        draw_achievement_popups (settings.screen )
        flip ()
