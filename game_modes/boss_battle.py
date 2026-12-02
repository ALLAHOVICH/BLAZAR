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
from core.bosses import BossLaser, BossSplitter, BossSummoner, spawn_random_boss
from core.bullets import HomingRocket, LaserBeam, PlasmaBullet, ShotgunPellet, WingmanBullet, acquire_rocket_target
from core.items import Coin, Explosion
from core.player import Player
from core.wingman import Wingman
from data_manager import load_data, roll_crystal_drop, save_data
from effects.meteors import set_meteor_mode
from effects.particles import draw_all_fx, spawn_dust, spawn_shards, update_all_fx
from effects.weather import star_field
from game_data.achievements import check_achievements
from localization import format_number, get_text
from menus.pause_menu import pause_menu
from settings import BLACK, HEIGHT, NEON_RED, NEON_YELLOW, ORANGE_DIM, WHITE, WIDTH, big_font, font, get_theme_color, music_manager, screen, small_font, tick_fps, toggle_fullscreen, update_discord
from ui.draw_utils import draw_achievement_popups
from ui.hud import draw_end_overlay, draw_hud


def boss_battle ():
    data =load_data ()
    lang =data .get ("language","en")
    color_theme =data .get ("color_theme","orange")
    main_color =get_theme_color (color_theme ,"main")
    update_discord ("Бой с боссом")
    music_manager .play_music ("boss")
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

    boss_level =data .get ("boss_wins",0 )+1 
    boss =spawn_random_boss (boss_level ,color_theme )
    bullets ,coins ,explosions ,magnets ,powerups =[],[],[],[],[]
    magnet_active_time =0 
    shield_active_time =0 
    game_over =False 
    win =False 
    dt =1.0 
    win_timer =0 
    lose_timer =0 
    crystals_awarded =0 

    continue_btn =pygame .Rect (WIDTH //2 -130 ,HEIGHT //2 +60 ,260 ,55 )

    def fire_player_shots ():
        nonlocal wingman_bullets 
        shots =player .shoot ()
        if shots :
            bullets .extend (shots )
            music_manager .play_sfx ("shoot")
            for s in shots :
                if isinstance (s ,HomingRocket ):
                    acquire_rocket_target (s ,[boss ])
        ww_type =data .get ("wingman_weapon_type",0 )
        for wm in wingmen :
            wingman_bullets .extend (wm .fire (ww_type ,player .damage *0.4 *wm_dmg_mult ,
            player .bullet_speed *1.2 ,color_theme ,wm_fire_mult ))

    while True :
        for event in pygame .event .get ():
            if event .type ==pygame .QUIT :
                return 
            if event .type ==pygame .KEYDOWN :
                if event .key ==pygame .K_ESCAPE and not game_over and not win :
                    result =pause_menu (lang )
                    if result =="menu":
                        return 
                    elif result =="exit":
                        pygame .quit ()
                        sys .exit ()
                if event .key ==pygame .K_F11 :
                    toggle_fullscreen ()
                if event .key ==pygame .K_RETURN and (game_over or win ):
                    return "menu"
                if event .key in (pygame .K_1 ,pygame .K_2 ,pygame .K_3 ):
                    slot_idx =event .key -pygame .K_1 
                    if data .get ("weapon_slots",[0 ,-1 ,-1 ])[slot_idx ]!=-1 :
                        data ["active_slot"]=slot_idx 
                        save_data (data )
                        player .weapon_type =data ["weapon_slots"][slot_idx ]
                        music_manager .play_sfx ("coin")
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and not game_over and not win :
                fire_player_shots ()
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and (game_over or win ):
                if continue_btn .collidepoint (event .pos ):
                    return "menu"

        if not game_over and not win :
            player .update (dt )
            for wm in wingmen :
                wm .update (player .x ,player .y ,dt )
            if pygame .mouse .get_pressed ()[0 ]or (getattr (player ,"control_mode","mouse")=="wasd" and pygame .key .get_pressed ()[pygame .K_SPACE ]):
                fire_player_shots ()

            boss .update (player .x ,player .y ,dt )

            if isinstance (boss ,BossLaser )and boss .laser_hits_player (player ):
                player .take_damage (2 )
                music_manager .play_sfx ("hit")
                if player .hp <=0 :
                    game_over =True 

            if isinstance (boss ,BossLaser )and boss .laser_active :
                for wm in wingmen :
                    if wm .dead :
                        continue 
                    px ,py =wm .x ,wm .y 
                    x1 ,y1 =boss .x ,boss .y 
                    x2 =x1 +math .cos (boss .laser_angle )*2000 
                    y2 =y1 +math .sin (boss .laser_angle )*2000 
                    dx ,dy =x2 -x1 ,y2 -y1 
                    denom =dx *dx +dy *dy 
                    if denom ==0 :
                        continue 
                    t =((px -x1 )*dx +(py -y1 )*dy )/denom 
                    t =max (0 ,min (1 ,t ))
                    cx =x1 +t *dx 
                    cy =y1 +t *dy 
                    if math .hypot (px -cx ,py -cy )<30 :
                        wm .take_damage (2 )
                        music_manager .play_sfx ("hit")

            if isinstance (boss ,BossSummoner ):
                boss .update_summoned (player .x ,player .y ,dt )
                for e in boss .summoned_enemies [:]:
                    if e .get_rect ().colliderect (player .get_rect ()):
                        player .take_damage (1 )
                        if e in boss .summoned_enemies :
                            boss .summoned_enemies .remove (e )
                        music_manager .play_sfx ("hit")
                        if player .hp <=0 :
                            game_over =True 
                        continue 
                    wm_hit =False 
                    for wm in wingmen :
                        if wm .dead :
                            continue 
                        if e .get_rect ().colliderect (wm .get_rect ()):
                            wm .take_damage (2 )
                            if e in boss .summoned_enemies :
                                boss .summoned_enemies .remove (e )
                            music_manager .play_sfx ("hit")
                            wm_hit =True 
                            break 
                    if wm_hit :
                        continue 

            if isinstance (boss ,BossSplitter ):
                boss .update_clones (player .x ,player .y ,dt )
                for cl in boss .clones [:]:
                    if cl .get_rect ().colliderect (player .get_rect ()):
                        player .take_damage (getattr (bb ,"dmg" ,2 ))
                        music_manager .play_sfx ("hit")
                        if player .hp <=0 :
                            game_over =True 
                        continue 
                    wm_hit =False 
                    for wm in wingmen :
                        if wm .dead :
                            continue 
                        if cl .get_rect ().colliderect (wm .get_rect ()):
                            wm .take_damage (2 )
                            music_manager .play_sfx ("hit")
                            wm_hit =True 
                            break 
                    if wm_hit :
                        continue 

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

            if boss .get_rect ().colliderect (player .get_rect ()):
                player .shield_hp =0 
                player .take_damage (player .max_hp +999 )
                music_manager .play_sfx ("hit")
                game_over =True 

            for wm in wingmen :
                if wm .dead :
                    continue 
                if boss .get_rect ().colliderect (wm .get_rect ()):
                    wm .take_damage (2 )
                    boss .take_damage_from_bullet (2 )
                    music_manager .play_sfx ("hit")
                    break 

            for bb in boss .bullets [:]:
                if bb .get_rect ().colliderect (player .get_rect ()):
                    player .take_damage (2 )
                    if bb in boss .bullets :
                        boss .bullets .remove (bb )
                    music_manager .play_sfx ("hit")
                    if player .hp <=0 :
                        game_over =True 
                    continue 
                hit_wm =False 
                for wm in wingmen :
                    if wm .dead :
                        continue 
                    if bb .get_rect ().colliderect (wm .get_rect ()):
                        wm .take_damage (getattr (bb ,"dmg" ,2 ))
                        if bb in boss .bullets :
                            boss .bullets .remove (bb )
                        music_manager .play_sfx ("hit")
                        hit_wm =True 
                        break 
                if hit_wm :
                    continue 

            for b in bullets [:]:
                if b .get_rect ().colliderect (boss .get_rect ()):
                    boss .take_damage_from_bullet (b .dmg )
                    if b in bullets :
                        bullets .remove (b )
                    explosions .append (Explosion (b .x ,b .y ,8 ,color_theme ))
                    spawn_dust (b .x ,b .y ,(255 ,200 ,100 ),3 )

            for b in wingman_bullets [:]:
                if b .get_rect ().colliderect (boss .get_rect ()):
                    boss .take_damage_from_bullet (b .dmg )
                    if b in wingman_bullets :
                        wingman_bullets .remove (b )
                    explosions .append (Explosion (b .x ,b .y ,8 ,color_theme ))
                    spawn_dust (b .x ,b .y ,(255 ,200 ,100 ),3 )

            if boss .hp <=0 and not win :
                explosions .append (Explosion (boss .x ,boss .y ,60 ,color_theme ))
                spawn_dust (boss .x ,boss .y ,boss .light_color ,20 )
                spawn_shards (boss .x ,boss .y ,boss .light_color ,30 ,8 )
                if isinstance (boss ,BossSummoner ):
                    boss .summoned_enemies .clear ()
                if isinstance (boss ,BossSplitter ):
                    boss .clones .clear ()
                for i in range (10 ):
                    coins .append (Coin (boss .x +random .randint (-60 ,60 ),
                    boss .y +random .randint (-40 ,40 ),
                    boss .coin //10 +5 ))
                if data ["coins"]!=-1 :
                    data ["coins"]+=boss .coin 
                data ["total_coins_earned"]=data .get ("total_coins_earned",0 )+boss .coin 
                data ["coins_today"]=data .get ("coins_today",0 )+boss .coin 
                data ["boss_wins"]=data .get ("boss_wins",0 )+1 
                data ["total_boss_kills"]=data .get ("total_boss_kills",0 )+1 
                crystals_awarded =roll_crystal_drop ()
                data ["crystals"]=data .get ("crystals",0 )+crystals_awarded 
                save_data (data )
                check_achievements ()
                win =True 
                win_timer =pygame .time .get_ticks ()
                music_manager .play_sfx ("bomb")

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

            for m in magnets [:]:
                m .update (dt )
                if m .get_rect ().colliderect (player .get_rect ()):
                    magnet_active_time =300 
                    if m in magnets :
                        magnets .remove (m )
                    music_manager .play_sfx ("powerup")
                    continue 
                if m .y >HEIGHT +30 or m .life <=0 :
                    if m in magnets :
                        magnets .remove (m )

            for p in powerups [:]:
                p .update (dt )
                if p .get_rect ().colliderect (player .get_rect ()):
                    if p .kind =="shield":
                        shield_active_time =480 
                        player .invulnerable =1.0 
                        music_manager .play_sfx ("shield")
                    if p in powerups :
                        powerups .remove (p )
                    continue 
                if p .y >HEIGHT +30 or p .life <=0 :
                    if p in powerups :
                        powerups .remove (p )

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

        boss .draw ()
        for b in bullets :
            b .draw ()
        for b in wingman_bullets :
            b .draw ()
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
        _beam =getattr (player ,"_laser" ,None )
        if _beam is not None :
            _beam .draw ()
        draw_all_fx (settings.screen ,"front")

        effects =[]
        if magnet_active_time >0 :
            effects .append (("magnet",magnet_active_time /60.0 ))
        if shield_active_time >0 :
            effects .append (("shield",shield_active_time /60.0 ))
        draw_hud (player ,0 ,0 ,0 ,0 ,"BOSS",boss_level -1 ,boss ,0 ,wingmen_count ,lang ,effects =effects )

        if game_over :
            elapsed =pygame .time .get_ticks ()-lose_timer if lose_timer else 0 
            if not draw_end_overlay (settings.screen ,get_text ('game_over',lang ),(180 ,0 ,30 ),elapsed ):
                pass 
            else :
                mouse_pos =pygame .mouse .get_pos ()
                btn_color =main_color if continue_btn .collidepoint (mouse_pos )else ORANGE_DIM 
                pygame .draw .rect (settings.screen ,btn_color ,continue_btn ,border_radius =10 )
                pygame .draw .rect (settings.screen ,WHITE ,continue_btn ,3 ,border_radius =10 )
                cont_txt =big_font .render (get_text ('main_menu',lang ),True ,WHITE )
                settings.screen .blit (cont_txt ,(continue_btn .centerx -cont_txt .get_width ()//2 ,
                continue_btn .centery -cont_txt .get_height ()//2 ))

        if win :
            elapsed =pygame .time .get_ticks ()-win_timer if win_timer else 0 
            if not draw_end_overlay (settings.screen ,f"{get_text ('boss_defeated',lang )} {boss_level })",
            (255 ,200 ,50 ),elapsed ):
                pass 
            else :
                reward_text =font .render (f"{get_text ('reward',lang )}: +{format_number (boss .coin ,lang )} {get_text ('coins',lang ).lower ()}",True ,NEON_YELLOW )
                settings.screen .blit (reward_text ,(WIDTH //2 -reward_text .get_width ()//2 ,HEIGHT //2 -30 ))
                crystal_text =font .render (f"+{crystals_awarded } {get_text ('crystals',lang ).lower ()}",True ,(140 ,220 ,255 ))
                settings.screen .blit (crystal_text ,(WIDTH //2 -crystal_text .get_width ()//2 ,HEIGHT //2 +2 ))
                mouse_pos =pygame .mouse .get_pos ()
                btn_color =main_color if continue_btn .collidepoint (mouse_pos )else ORANGE_DIM 
                pygame .draw .rect (settings.screen ,btn_color ,continue_btn ,border_radius =10 )
                pygame .draw .rect (settings.screen ,WHITE ,continue_btn ,3 ,border_radius =10 )
                cont_txt =big_font .render (get_text ('main_menu',lang ),True ,WHITE )
                settings.screen .blit (cont_txt ,(continue_btn .centerx -cont_txt .get_width ()//2 ,
                continue_btn .centery -cont_txt .get_height ()//2 ))

        draw_achievement_popups (settings.screen )
        flip ()
