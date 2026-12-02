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
from localization import format_number, get_text
from menus.pause_menu import pause_menu
from settings import BLACK, DARK_GRAY, GOLD, GRAY, HEIGHT, NEON_BLUE, NEON_GREEN, NEON_RED, NEON_YELLOW, ORANGE_DIM, WHITE, WIDTH, big_font, font, frame_dt, get_theme_color, huge_font, info, music_manager, screen, small_font, tick_fps, toggle_fullscreen, update_discord
from ui.draw_utils import draw_achievement_popups, draw_centered
from ui.hud import draw_end_overlay, draw_hud


def campaign_menu ():
    lang =load_data ().get ("language","en")
    scroll_y =0 
    max_scroll =0 

    while True :
        data =load_data ()
        current_level =data .get ("campaign_level",1 )
        main_color =get_theme_color (data .get ("color_theme","orange"),"main")
        settings.screen .fill (BLACK )
        set_meteor_mode ("menu")
        star_field .update (frame_dt ())
        star_field .draw ()
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")
        draw_centered (get_text ('campaign',lang ),huge_font ,main_color ,30 )
        info =font .render (f"{get_text ('level',lang )} {current_level }/500",True ,WHITE )
        settings.screen .blit (info ,(WIDTH //2 -info .get_width ()//2 ,70 ))

        map_height =50 *50 
        max_scroll =max (0 ,map_height -(HEIGHT -120 ))
        start_y =100 -scroll_y 

        level_positions =[]
        mouse_pos =pygame .mouse .get_pos ()
        hovered_level =None 

        for i in range (1 ,501 ):
            row =(i -1 )//10 
            col =(i -1 )%10 
            x =60 +col *50 
            y =start_y +row *50 
            if y <80 or y >HEIGHT :
                continue 
            radius =18 
            dist =math .hypot (mouse_pos [0 ]-x ,mouse_pos [1 ]-y )
            is_hovered =dist <radius +5 and i <=current_level 
            if i <=current_level :
                if i ==current_level :
                    color =main_color 
                elif i <current_level :
                    color =NEON_GREEN 
                else :
                    color =NEON_BLUE 
            else :
                color =DARK_GRAY 
            if is_hovered :
                pygame .draw .circle (settings.screen ,WHITE ,(x ,y ),radius +6 ,2 )
                hovered_level =i 
            pygame .draw .circle (settings.screen ,color ,(x ,y ),radius )
            pygame .draw .circle (settings.screen ,WHITE ,(x ,y ),radius ,2 )
            num =small_font .render (str (i ),True ,WHITE if i <=current_level else GRAY )
            settings.screen .blit (num ,(x -num .get_width ()//2 ,y -num .get_height ()//2 ))
            level_positions .append ((i ,x ,y ,radius ))

        if hovered_level :
            hint =font .render (f"{get_text ('level',lang )} {hovered_level }",True ,GOLD )
            settings.screen .blit (hint ,(WIDTH //2 -hint .get_width ()//2 ,HEIGHT -100 ))

        if max_scroll >0 :
            bar_height =max (30 ,(HEIGHT -120 )*(HEIGHT -120 )/map_height )
            bar_y =100 +((HEIGHT -120 -bar_height )*scroll_y /max_scroll )
            pygame .draw .rect (settings.screen ,GRAY ,(WIDTH -15 ,100 ,8 ,HEIGHT -120 ))
            pygame .draw .rect (settings.screen ,main_color ,(WIDTH -15 ,bar_y ,8 ,bar_height ))

        back =pygame .Rect (20 ,HEIGHT -50 ,120 ,40 )
        pygame .draw .rect (settings.screen ,main_color ,back ,border_radius =8 )
        pygame .draw .rect (settings.screen ,WHITE ,back ,2 ,border_radius =8 )
        back_txt =font .render (get_text ('back',lang ),True ,WHITE )
        settings.screen .blit (back_txt ,(back .centerx -back_txt .get_width ()//2 ,back .centery -back_txt .get_height ()//2 ))

        draw_all_fx (settings.screen ,"front")
        flip ()
        tick_fps ()

        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                return "exit"
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                if back .collidepoint (e .pos ):
                    return "menu"
                for (lvl ,x ,y ,radius )in level_positions :
                    dist =math .hypot (e .pos [0 ]-x ,e .pos [1 ]-y )
                    if dist <=radius +5 :
                        if lvl <=current_level :
                            data ["campaign_level"]=lvl 
                            save_data (data )
                            return "play"
                        break 
            if e .type ==pygame .MOUSEWHEEL :
                scroll_y -=e .y *30 
                scroll_y =max (0 ,min (scroll_y ,max_scroll ))
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_ESCAPE :
                    return "menu"
                if e .key ==pygame .K_F11 :
                    toggle_fullscreen ()


def warp_transition (duration =2.6 ):
    theme =get_theme_color (load_data ().get ("color_theme","orange"),"light")
    planet_x =WIDTH *0.68 
    planet_y =HEIGHT *0.34 
    stars =[[random .uniform (0 ,WIDTH ),random .uniform (0 ,HEIGHT ),random .uniform (0.25 ,1.0 )]for _ in range (240 )]
    bg_cache ={}
    warp_clock =pygame .time .Clock ()
    start =pygame .time .get_ticks ()
    music_manager .play_sfx ("powerup")
    while True :
        dt_ms =warp_clock .tick (60 )
        for event in pygame .event .get ():
            if event .type ==pygame .QUIT :
                return False 
            if event .type ==pygame .KEYDOWN and event .key ==pygame .K_ESCAPE :
                return True 
        elapsed =(pygame .time .get_ticks ()-start )/1000.0 
        if elapsed >=duration :
            break 
        p =elapsed /duration 
        zoom =round (1.0 +0.18 *p ,2 )
        if zoom not in bg_cache :
            bg =load_image ("textures/nebula")
            bg_cache [zoom ]=None if bg is None else pygame .transform .smoothscale (bg ,(int (WIDTH *zoom ),int (HEIGHT *zoom )))
        bg =bg_cache [zoom ]
        if bg is not None :
            shake =int (30 *p *p )
            settings .screen .blit (bg ,(-(bg .get_width ()-WIDTH )//2 +random .randint (-shake ,shake ),
            -(bg .get_height ()-HEIGHT )//2 +random .randint (-shake ,shake )))
        else :
            settings .screen .fill ((4 ,4 ,10 ))
        radius =int (HEIGHT *0.05 +HEIGHT *0.55 *p **1.5 )
        planet_tex =load_image ("textures/planet")
        if planet_tex is not None :
            size =max (2 ,radius *2 )
            scaled =pygame .transform .smoothscale (planet_tex ,(size ,size ))
            settings .screen .blit (scaled ,(int (planet_x )-radius ,int (planet_y )-radius ))
            pygame .draw .circle (settings .screen ,theme ,(int (planet_x ),int (planet_y )),max (1 ,radius ),2 )
        else :
            pygame .draw .circle (settings .screen ,(18 ,32 ,58 ),(int (planet_x ),int (planet_y )),max (1 ,radius ))
            pygame .draw .circle (settings .screen ,(30 ,56 ,96 ),(int (planet_x ),int (planet_y )),max (1 ,int (radius *0.86 )))
            pygame .draw .circle (settings .screen ,theme ,(int (planet_x ),int (planet_y )),max (1 ,radius ),2 )
        speed =260 +4200 *p **2 
        for s in stars :
            s [1 ]+=speed *dt_ms /1000.0 *s [2 ]
            if s [1 ]>HEIGHT +40 :
                s [1 ]=-40 
                s [0 ]=random .uniform (0 ,WIDTH )
            streak =2 +speed *0.02 *s [2 ]
            pygame .draw .line (settings .screen ,(190 ,210 ,255 ),(int (s [0 ]),int (s [1 ])),(int (s [0 ]),int (s [1 ]-streak )),1 )
        if p >0.86 :
            alpha =int (220 *(p -0.86 )/0.14 )
            flash =pygame .Surface ((WIDTH ,HEIGHT ))
            flash .fill ((255 ,255 ,255 ))
            flash .set_alpha (min (220 ,alpha ))
            settings .screen .blit (flash ,(0 ,0 ))
        flip ()
    return True 


def campaign_level ():
    data =load_data ()
    lang =data .get ("language","en")
    current_level =data .get ("campaign_level",1 )
    color_theme =data .get ("color_theme","orange")
    main_color =get_theme_color (color_theme ,"main")
    update_discord (f"Кампания — уровень {current_level }")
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

    enemies_to_kill =10 +current_level //2 
    enemies_killed =0 
    enemies ,bullets ,coins ,explosions ,magnets ,powerups =[],[],[],[],[],[]
    magnet_active_time =0 
    shield_active_time =0 
    timer =0 
    diff =2 +current_level //5 
    game_over =False 
    level_complete =False 
    max_enemies =min (8 ,3 +current_level //4 )
    dt =1.0 
    win_timer =0 
    lose_timer =0 
    damage_taken_this_level =False 

    continue_btn =pygame .Rect (WIDTH //2 -130 ,HEIGHT //2 +60 ,260 ,55 )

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
                if event .key in (pygame .K_1 ,pygame .K_2 ,pygame .K_3 ):
                    slot_idx =event .key -pygame .K_1 
                    if data .get ("weapon_slots",[0 ,-1 ,-1 ])[slot_idx ]!=-1 :
                        data ["active_slot"]=slot_idx 
                        save_data (data )
                        player .weapon_type =data ["weapon_slots"][slot_idx ]
                        music_manager .play_sfx ("coin")
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and not game_over and not level_complete :
                fire_player_shots ()
            if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 and (game_over or level_complete ):
                if continue_btn .collidepoint (event .pos ):
                    return "menu"

        if not game_over and not level_complete :
            player .update (dt )
            for wm in wingmen :
                wm .update (player .x ,player .y ,dt )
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
                data ["campaign_level"]=min (500 ,current_level +1 )
                data ["total_levels_completed"]=data .get ("total_levels_completed",0 )+1 
                if not damage_taken_this_level :
                    data ["no_damage_levels"]=data .get ("no_damage_levels",0 )+1 
                bonus =50 +current_level *8 
                if data ["coins"]!=-1 :
                    data ["coins"]+=bonus 
                data ["total_coins_earned"]=data .get ("total_coins_earned",0 )+bonus 
                data ["coins_today"]=data .get ("coins_today",0 )+bonus 
                data ["levels_today"]=data .get ("levels_today",0 )+1 
                save_data (data )
                check_achievements ()
                if not warp_transition ():
                    return "exit"
                win_timer =pygame .time .get_ticks ()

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
                            damage_taken_this_level =True 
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
                    damage_taken_this_level =True 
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
                    damage_taken_this_level =True 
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
                            enemies_killed +=1 
                            register_kill (data )
                            check_achievements ()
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
                            enemies_killed +=1 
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
                            enemies_killed +=1 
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
                            enemies_killed +=1 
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
        draw_hud (player ,0 ,0 ,0 ,0 ,"CAMPAIGN",0 ,None ,current_level ,wingmen_count ,lang ,effects =effects )

        display_killed =min (enemies_killed ,enemies_to_kill )
        info =font .render (f"{get_text ('level',lang )} {current_level }/500  {get_text ('enemies',lang )}: {display_killed }/{enemies_to_kill }",True ,WHITE )
        settings.screen .blit (info ,(WIDTH //2 -info .get_width ()//2 ,92 ))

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
                settings.screen .blit (cont_txt ,(continue_btn .centerx -cont_txt .get_width ()//2 ,continue_btn .centery -cont_txt .get_height ()//2 ))

        if level_complete :
            elapsed =pygame .time .get_ticks ()-win_timer if win_timer else 0 
            if not draw_end_overlay (settings.screen ,get_text ('level_complete',lang ),(255 ,200 ,50 ),elapsed ):
                pass 
            else :
                reward_text =font .render (f"{get_text ('reward',lang )}: +{format_number (50 +current_level *8 ,lang )} {get_text ('coins',lang ).lower ()}",True ,NEON_YELLOW )
                settings.screen .blit (reward_text ,(WIDTH //2 -reward_text .get_width ()//2 ,HEIGHT //2 -30 ))
                mouse_pos =pygame .mouse .get_pos ()
                btn_color =main_color if continue_btn .collidepoint (mouse_pos )else ORANGE_DIM 
                pygame .draw .rect (settings.screen ,btn_color ,continue_btn ,border_radius =10 )
                pygame .draw .rect (settings.screen ,WHITE ,continue_btn ,3 ,border_radius =10 )
                cont_txt =big_font .render (get_text ('main_menu',lang ),True ,WHITE )
                settings.screen .blit (cont_txt ,(continue_btn .centerx -cont_txt .get_width ()//2 ,continue_btn .centery -cont_txt .get_height ()//2 ))

        draw_achievement_popups (settings.screen )
        flip ()
