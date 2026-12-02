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
from game_data.weapons import MODIFIERS, modifier_desc, modifier_name
from localization import get_text
from menus.pause_menu import pause_menu
from settings import BLACK, HEIGHT, NEON_BLUE, NEON_RED, WHITE, WIDTH, font, music_manager, screen, small_font, tick_fps, toggle_fullscreen, update_discord
from ui.draw_utils import draw_achievement_popups
from ui.hud import draw_end_overlay, draw_hud


def arcade_game (pre_buff =None ,pre_penalty =None ):
    data =load_data ()
    lang =data .get ("language","en")
    color_theme =data .get ("color_theme","orange")
    update_discord ("Аркада")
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
    wave =0 
    spawned =0 
    max_wave =0 
    wave_done =False 
    game_over =False 
    timer =0 
    diff =1 
    dt =1.0 
    lose_timer =0 
    mods =set ()
    choice_cards =None 
    choice_rects =[]
    wave_rewarded =True 

    def init_wave ():
        nonlocal wave ,spawned ,max_wave ,diff ,wave_done ,wave_rewarded 
        wave +=1 
        spawned =0 
        wave_done =False 
        wave_rewarded =False 
        diff =2 +wave *2 
        max_wave =5 +wave *2 
        data ["arcade_best_wave"]=max (data .get ("arcade_best_wave",0 ),wave )
        save_data (data )
        check_achievements ()

    def apply_modifier (mid ):
        nonlocal choice_cards 
        mods .add (mid )
        if mid =="extra_wingman":
            if len (wingmen )<4 :
                wingmen .append (Wingman (0 ,color_theme ))
        elif mid =="more_damage":
            player .damage =int (round (player .damage *1.25 ))
        elif mid =="rapid_fire":
            player .shoot_delay =max (2 ,int (round (player .shoot_delay *0.85 )))
        elif mid =="repair":
            player .hp =min (player .max_hp ,player .hp +3 )
            player .restore_shield ()
        music_manager .play_sfx ("powerup")
        choice_cards =None 
        init_wave ()

    def apply_start_buff ():
        if pre_buff =="more_damage":
            player .damage =int (round (player .damage *1.25 ))
        elif pre_buff =="rapid_fire":
            player .shoot_delay =max (2 ,int (round (player .shoot_delay *0.85 )))
        elif pre_buff =="repair":
            player .hp =min (player .max_hp ,player .hp +3 )
            player .restore_shield ()
        if pre_penalty =="rocket":
            player ._rocket_penalty =0.5 
        elif pre_penalty =="damage":
            player .damage =int (round (player .damage *0.85 ))
        elif pre_penalty =="hp":
            player .max_hp =max (1 ,int (round (player .max_hp *0.9 )))
            player .hp =min (player .hp ,player .max_hp )

    if pre_buff or pre_penalty :
        apply_start_buff ()

    def fire_player_shots ():
        nonlocal wingman_bullets 
        shots =player .shoot ()
        if shots :
            bullets .extend (shots )
            music_manager .play_sfx ("shoot")
            for s in shots :
                if isinstance (s ,HomingRocket ):
                    acquire_rocket_target (s ,enemies )
            if "ricochet"in mods :
                for s in shots :
                    s .piercing =True 
                    s .hits =set ()
                    s .ricochet_max =2 

        ww_type =data .get ("wingman_weapon_type",0 )
        for wm in wingmen :
            wingman_bullets .extend (wm .fire (ww_type ,player .damage *0.4 *wm_dmg_mult ,
            player .bullet_speed *1.2 ,color_theme ,wm_fire_mult ))

    init_wave ()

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
                if event .key in (pygame .K_1 ,pygame .K_2 ,pygame .K_3 ):
                    slot_idx =event .key -pygame .K_1 
                    if choice_cards is not None and slot_idx <len (choice_cards ):
                        apply_modifier (choice_cards [slot_idx ])
                    elif data .get ("weapon_slots",[0 ,-1 ,-1 ])[slot_idx ]!=-1 :
                        data ["active_slot"]=slot_idx 
                        save_data (data )
                        player .weapon_type =data ["weapon_slots"][slot_idx ]
                        music_manager .play_sfx ("coin")
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and not game_over :
                if choice_cards is not None :
                    for mid ,rect in choice_rects :
                        if rect .collidepoint (event .pos ):
                            apply_modifier (mid )
                            break 
                else :
                    fire_player_shots ()

        if not game_over :
            player .update (dt )
            for wm in wingmen :
                wm .update (player .x ,player .y ,dt )
            if (pygame .mouse .get_pressed ()[0 ]or (getattr (player ,"control_mode","mouse")=="wasd" and pygame .key .get_pressed ()[pygame .K_SPACE ]))and choice_cards is None :
                fire_player_shots ()

            if not wave_done :
                spawn_rate =max (8 ,40 -diff //3 )
                timer +=dt 
                if spawned <max_wave and timer >spawn_rate :
                    timer =0 
                    enemies .append (spawn_random_enemy (diff ))
                    spawned +=1 
                if spawned >=max_wave and not enemies :
                    wave_done =True 

            if wave_done and not wave_rewarded :
                wave_rewarded =True 
                bonus =10 +wave *3 
                if data ["coins"]!=-1 :
                    data ["coins"]+=bonus 
                data ["total_coins_earned"]=data .get ("total_coins_earned",0 )+bonus 
                data ["coins_today"]=data .get ("coins_today",0 )+bonus 
                save_data (data )
                if wave %5 ==0 :
                    for i in range (5 ):
                        coins .append (Coin (random .randint (100 ,WIDTH -100 ),random .randint (50 ,200 ),15 +wave ))
                init_wave ()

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
                            score +=10 +wave 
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
                            score +=10 +wave 
                            player .add_xp (10 )
                            register_kill (data ,getattr (b ,"wid",0 ))
                            check_achievements ()
                            if "explosive"in mods :
                                for other in enemies [:]:
                                    if math .hypot (other .x -e .x ,other .y -e .y )>110 :
                                        continue 
                                    if other .take_damage_from_bullet (2 ):
                                        explosions .append (Explosion (other .x ,other .y ,12 ,color_theme ))
                                        spawn_dust (other .x ,other .y ,other .color ,6 )
                                        coins .append (Coin (other .x ,other .y ,other .coin ))
                                        if other in enemies :
                                            enemies .remove (other )
                                        score +=5 +wave 
                        if getattr (b ,"ricochet_max",0 )and len (b .hits )<b .ricochet_max :
                            continue 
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
                            score +=10 +wave 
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
                            score +=10 +wave 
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

            if score >data .get ("arcade_best_score",0 ):
                data ["arcade_best_score"]=score 
                save_data (data )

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
        draw_hud (player ,wave ,spawned ,max_wave ,score ,"ARCADE",0 ,None ,0 ,wingmen_count ,lang ,effects =effects )

        if not wave_done :
            killed_on_wave =spawned -len (enemies )
            wave_info =font .render (f"ВОЛНА {wave } | УБИТО: {killed_on_wave } / {max_wave }",True ,NEON_BLUE )
            settings.screen .blit (wave_info ,(WIDTH //2 -wave_info .get_width ()//2 ,92 ))

        if choice_cards is not None :
            dim =pygame .Surface ((WIDTH ,HEIGHT ),pygame .SRCALPHA )
            dim .fill ((0 ,0 ,0 ,175 ))
            settings.screen .blit (dim ,(0 ,0 ))
            title ="ВЫБЕРИ МОДИФИКАТОР"if lang =="ru"else "CHOOSE A MODIFIER"
            t =font .render (title ,True ,WHITE )
            settings.screen .blit (t ,(WIDTH //2 -t .get_width ()//2 ,HEIGHT //2 -200 ))
            cw ,ch ,gap =230 ,160 ,26 
            total =len (choice_cards )*cw +(len (choice_cards )-1 )*gap 
            x0 =WIDTH //2 -total //2 
            y0 =HEIGHT //2 -80 
            mouse_pos =pygame .mouse .get_pos ()
            del choice_rects [:]
            for idx ,mid in enumerate (choice_cards ):
                rect =pygame .Rect (x0 +idx *(cw +gap ),y0 ,cw ,ch )
                choice_rects .append ((mid ,rect ))
                card_color =MODIFIERS [mid ]["color"]
                hover =rect .collidepoint (mouse_pos )
                pygame .draw .rect (settings.screen ,(56 ,56 ,78 )if hover else (34 ,34 ,50 ),rect ,border_radius =14 )
                pygame .draw .rect (settings.screen ,card_color ,rect ,3 if hover else 2 ,border_radius =14 )
                nm =small_font .render (modifier_name (mid ,lang ),True ,card_color )
                settings.screen .blit (nm ,(rect .centerx -nm .get_width ()//2 ,rect .y +20 ))
                keyb =small_font .render (str (idx +1 ),True ,WHITE )
                settings.screen .blit (keyb ,(rect .x +12 ,rect .y +10 ))
                words =modifier_desc (mid ,lang ).split ()
                lines ,cur =[],""
                for w in words :
                    test =(cur +" "+w ).strip ()
                    if small_font .size (test )[0 ]>cw -34 and cur :
                        lines .append (cur )
                        cur =w 
                    else :
                        cur =test 
                if cur :
                    lines .append (cur )
                for li ,line in enumerate (lines [:4 ]):
                    tt =small_font .render (line ,True ,(230 ,230 ,245 ))
                    settings.screen .blit (tt ,(rect .centerx -tt .get_width ()//2 ,rect .y +72 +li *24 ))

        if game_over :
            elapsed =pygame .time .get_ticks ()-lose_timer if lose_timer else 0 
            if draw_end_overlay (settings.screen ,get_text ('game_over',lang ),(180 ,0 ,30 ),elapsed ):
                t2 =font .render (get_text ('restart',lang ),True ,WHITE )
                settings.screen .blit (t2 ,(WIDTH //2 -t2 .get_width ()//2 ,HEIGHT //2 +20 ))
                keys =pygame .key .get_pressed ()
                if keys [pygame .K_r ]:
                    return "retry"

        draw_achievement_popups (settings.screen )
        flip ()
