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
from data_manager import load_data, reset_kill_combo, save_data
from effects.particles import spawn_engine_trail
from game_data.skins import SHIPS, SKINS
from settings import BLAZAR_YELLOW, HEIGHT, NEON_GREEN, NEON_RED, WHITE, WIDTH, get_theme_color, screen, small_font


class Player :
    def __init__ (self ,data ,trial_mode =False ):
        self .trial_mode =trial_mode 
        reset_kill_combo ()
        self .x =WIDTH //2 
        self .y =HEIGHT -80 
        self .w =36 
        self .h =40 
        if trial_mode :
            self .hp =1 
            self .max_hp =1 
            self .damage =1 
            self .shoot_delay =8 
            self .bullet_speed =10 
            self .bullet_count =1 
            self .crit_chance =0.0 
            self .weapon_type =0 
            self .ship_slots =3 
        else :
            hull =SHIPS .get (data .get ("ship","fighter"),SHIPS ["fighter"])
            self .hull_id =data .get ("ship","fighter")
            self .ship_slots =int (hull .get ("slots",3 ))
            self .max_hp =max (1 ,int (data ["max_hp"]*hull .get ("hp",1.0 )))
            self .hp =self .max_hp 
            self .damage =max (1 ,int (round (data ["damage"]*hull .get ("damage",1.0 ))))
            self .shoot_delay =max (2 ,int (round (data ["shoot_delay"]/hull .get ("fire",1.0 ))))
            self .bullet_speed =data ["bullet_speed"]*hull .get ("bullet",1.0 )
            self .bullet_count =data ["bullet_count"]
            self .crit_chance =data .get ("crit_chance",0.0 )
            self .weapon_type =data .get ("weapon_type",0 )
        self .control_mode =data .get ("control_mode","mouse")
        self .last_shot =0 
        self .level =int (data .get ("player_level",1 ))
        self .xp =int (data .get ("player_xp",0 ))
        self .xp_to =int (data .get ("player_xp_to",50 ))
        self .anim =0 
        self .dt =1.0 
        self .temp_damage =0 
        self .temp_speed =0 
        self .temp_fire =0 
        self .invulnerable =0 

        from game_data.weapons import weapon_reload_mult 
        self .rocket_cooldown_ms =int (2500 /weapon_reload_mult (data ,2 ))
        self .last_rocket_shot =pygame .time .get_ticks ()-self .rocket_cooldown_ms 
        self .shotgun_reload_ms =int (1500 /weapon_reload_mult (data ,3 ))
        self .last_shotgun_shot =pygame .time .get_ticks ()-self .shotgun_reload_ms 
        self .volley_cooldown_ms =int (4000 /weapon_reload_mult (data ,5 ))
        self .last_volley_shot =pygame .time .get_ticks ()-self .volley_cooldown_ms 
        self .harpoon_cooldown_ms =int (700 /weapon_reload_mult (data ,6 ))
        self .last_harpoon_shot =pygame .time .get_ticks ()-self .harpoon_cooldown_ms 
        self .triple_cooldown_ms =int (1600 /weapon_reload_mult (data ,7 ))
        self .last_triple_shot =pygame .time .get_ticks ()-self .triple_cooldown_ms 
        self .storm_reload_ms =int (2000 /weapon_reload_mult (data ,8 ))
        self .last_storm_shot =pygame .time .get_ticks ()-self .storm_reload_ms 

        shield_lvl =data .get ("shield_lvl",1 )
        self .max_shield_hp =(shield_lvl -1 )*5 
        self .shield_hp =self .max_shield_hp 
        self .shield_regen_timer =0.0 
        self .shield_regen_delay =3.0 
        self .shield_regen_rate =0.5 

        self .color_theme =data .get ("color_theme","orange")
        self .main_color =get_theme_color (self .color_theme ,"main")
        self .light_color =get_theme_color (self .color_theme ,"light")
        self .skin_id =data .get ("ship_skin","default")
        self .apply_skin ()

    def apply_skin (self ):
        skin =SKINS .get (self .skin_id ,SKINS ["default"])
        if skin ["main"]is not None :
            self .body_color =skin ["main"]
            self .body_light =skin ["light"]
        else :
            self .body_color =self .main_color 
            self .body_light =self .light_color 

    def update (self ,dt =1.0 ):
        self .dt =dt 
        if getattr (self ,"control_mode" ,"mouse")=="wasd":
            keys =pygame .key .get_pressed ()
            dx =(1 if (keys [pygame .K_d ]or keys [pygame .K_RIGHT ])else 0 )-(1 if (keys [pygame .K_a ]or keys [pygame .K_LEFT ])else 0 )
            dy =(1 if (keys [pygame .K_s ]or keys [pygame .K_DOWN ])else 0 )-(1 if (keys [pygame .K_w ]or keys [pygame .K_UP ])else 0 )
            if dx or dy :
                ln =math .hypot (dx ,dy )
                self .x +=dx /ln *10 *dt 
                self .y +=dy /ln *10 *dt 
            self .x =max (self .w //2 ,min (WIDTH -self .w //2 ,self .x ))
            self .y =max (self .h //2 ,min (HEIGHT -self .h //2 ,self .y ))
        else :
            mx ,my =pygame .mouse .get_pos ()
            self .x =max (self .w //2 ,min (WIDTH -self .w //2 ,mx ))
            self .y =max (self .h //2 ,min (HEIGHT -self .h //2 ,my ))
        self .anim +=0.1 *dt 
        self .invulnerable =max (0 ,self .invulnerable -0.02 *dt )
        if self .max_shield_hp >0 and self .shield_hp <self .max_shield_hp :
            self .shield_regen_timer +=dt /60.0 
            if self .shield_regen_timer >=self .shield_regen_delay :
                self .shield_hp =min (
                self .max_shield_hp ,
                self .shield_hp +self .shield_regen_rate *(dt /60.0 )
                )

    def rocket_ready (self ):
        now =pygame .time .get_ticks ()
        return (now -self .last_rocket_shot )>=self .rocket_cooldown_ms 

    def rocket_ready_ratio (self ):
        now =pygame .time .get_ticks ()
        elapsed =now -self .last_rocket_shot 
        if elapsed >=self .rocket_cooldown_ms :
            return 1.0 
        return max (0.0 ,elapsed /self .rocket_cooldown_ms )

    def shotgun_ready (self ):
        now =pygame .time .get_ticks ()
        return (now -self .last_shotgun_shot )>=self .shotgun_reload_ms 

    def shotgun_ready_ratio (self ):
        now =pygame .time .get_ticks ()
        elapsed =now -self .last_shotgun_shot 
        if elapsed >=self .shotgun_reload_ms :
            return 1.0 
        return max (0.0 ,elapsed /self .shotgun_reload_ms )

    def _ready_ratio (self ,last ,cooldown ):
        now =pygame .time .get_ticks ()
        if now -last >=cooldown :
            return 1.0 
        return max (0.0 ,(now -last )/cooldown )

    def draw (self ):
        x ,y =self .x ,self .y 
        f =10 +math .sin (self .anim )*4 

        if random .random ()<0.6 *self .dt :
            spawn_engine_trail (x ,y +20 ,(255 ,150 ,50 ),count =1 )

        pygame .draw .polygon (settings.screen ,self .body_color ,[(x -14 ,y +18 ),(x ,y +18 +f ),(x +14 ,y +18 )])
        pygame .draw .polygon (settings.screen ,BLAZAR_YELLOW ,[(x -8 ,y +18 ),(x ,y +18 +f *0.6 ),(x +8 ,y +18 )])
        pts =[(x ,y -22 ),(x -18 ,y +6 ),(x -14 ,y +18 ),(x -8 ,y +14 ),(x ,y +10 ),
        (x +8 ,y +14 ),(x +14 ,y +18 ),(x +18 ,y +6 )]
        pygame .draw .polygon (settings.screen ,self .body_color ,pts )
        pygame .draw .polygon (settings.screen ,self .body_light ,pts ,2 )
        pygame .draw .circle (settings.screen ,BLAZAR_YELLOW ,(x ,y -4 ),8 )
        pygame .draw .circle (settings.screen ,WHITE ,(x ,y -4 ),4 )
        pygame .draw .circle (settings.screen ,NEON_RED ,(x -16 ,y +10 ),3 )
        pygame .draw .circle (settings.screen ,NEON_GREEN ,(x +16 ,y +10 ),3 )

        if self .shield_hp >0 :
            ratio =self .shield_hp /self .max_shield_hp 
            if ratio >0.5 :
                cs_color =(0 ,200 ,255 )
            elif ratio >0.25 :
                cs_color =(100 ,180 ,255 )
            else :
                cs_color =(255 ,100 ,100 )
            pulse =1 +0.05 *math .sin (pygame .time .get_ticks ()*0.015 )
            r =int (42 *pulse )
            alpha =int (60 +140 *ratio )
            cs_surf =pygame .Surface ((r *2 +10 ,r *2 +10 ),pygame .SRCALPHA )
            pygame .draw .circle (cs_surf ,(*cs_color ,alpha ),(r +5 ,r +5 ),r ,3 )
            pygame .draw .circle (cs_surf ,(*cs_color ,alpha //2 ),(r +5 ,r +5 ),r -6 ,1 )
            settings.screen .blit (cs_surf ,(x -r -5 ,y -r -5 ))

        ratio =None 
        fill_color =None 
        reload_map ={
        2 :(self .last_rocket_shot ,self .rocket_cooldown_ms ,(255 ,180 ,0 )),
        3 :(self .last_shotgun_shot ,self .shotgun_reload_ms ,(255 ,120 ,60 )),
        5 :(self .last_volley_shot ,self .volley_cooldown_ms ,(255 ,140 ,80 )),
        6 :(self .last_harpoon_shot ,self .harpoon_cooldown_ms ,(120 ,220 ,255 )),
        7 :(self .last_triple_shot ,self .triple_cooldown_ms ,(200 ,140 ,255 )),
        8 :(self .last_storm_shot ,self .storm_reload_ms ,(255 ,200 ,120 )),
        }
        if self .weapon_type in reload_map :
            last ,cd ,fill_color =reload_map [self .weapon_type ]
            ratio =self ._ready_ratio (last ,cd )
            if ratio >=1.0 :
                fill_color =(100 ,255 ,100 )

        if ratio is not None :
            bar_w =44 
            bar_h =5 
            bar_x =x -bar_w //2 
            bar_y =y +30 
            pygame .draw .rect (settings.screen ,(30 ,30 ,45 ),(bar_x ,bar_y ,bar_w ,bar_h ),border_radius =3 )
            pygame .draw .rect (settings.screen ,fill_color ,
            (bar_x ,bar_y ,int (bar_w *ratio ),bar_h ),border_radius =3 )
            pygame .draw .rect (settings.screen ,WHITE ,(bar_x ,bar_y ,bar_w ,bar_h ),1 ,border_radius =3 )
            if ratio <1.0 :
                reload_txt =small_font .render ("RELOAD",True ,(255 ,180 ,100 ))
                settings.screen .blit (reload_txt ,(x -reload_txt .get_width ()//2 ,bar_y +bar_h +2 ))

    def get_rect (self ):
        return pygame .Rect (self .x -self .w //2 ,self .y -self .h //2 ,self .w ,self .h )

    def add_xp (self ,amount ):
        self .xp +=amount 
        leveled =False 
        while self .xp >=self .xp_to :
            self .xp -=self .xp_to 
            self .level +=1 
            self .xp_to =int (self .xp_to *1.4 )
            self .max_hp +=2 
            self .hp =min (self .max_hp ,self .hp +2 )
            leveled =True 
        if leveled :
            try :
                d =load_data ()
                d ["player_level"]=self .level 
                d ["player_xp"]=self .xp 
                d ["player_xp_to"]=self .xp_to 
                save_data (d )
            except Exception :
                pass 
        return leveled 

    def take_damage (self ,amount ):
        if self .hp >0 :
            self ._death_fx_played =False 
        if self .invulnerable >0 :
            return False 
        reset_kill_combo ()
        if self .shield_hp >0 :
            absorbed =min (self .shield_hp ,amount )
            self .shield_hp -=amount 
            if self .shield_hp <0 :
                remainder =-self .shield_hp 
                self .shield_hp =0 
                self .hp -=remainder 
            self .invulnerable =0.4 
            self .shield_regen_timer =0.0 
            try :
                d =load_data ()
                d ["total_shield_absorbed"]=d .get ("total_shield_absorbed",0 )+int (absorbed )
                save_data (d )
            except Exception :
                pass 
            return self ._finish_damage ()
        self .hp -=amount 
        self .invulnerable =0.6 
        self .shield_regen_timer =0.0 
        return self ._finish_damage ()

    def _finish_damage (self ):
        if self .hp <=0 and not getattr (self ,"_death_fx_played" ,False ):
            self ._death_fx_played =True 
            try :
                from extras .death_fx import play as _death_play 
                _death_play (self .x ,self .y )
            except Exception :
                pass 
        return self .hp <=0 

    def heal (self ,amount ):
        self .hp =min (self .max_hp ,self .hp +amount )

    def restore_shield (self ,amount =None ):
        if amount is None :
            self .shield_hp =self .max_shield_hp 
        else :
            self .shield_hp =min (self .max_shield_hp ,self .shield_hp +amount )

    def shoot (self ):
        from game_data .weapons import HYBRID_PARENTS as _hp 
        _wt =_hp .get (self .weapon_type ,self .weapon_type )
        from core.bullets import Bullet
        from core.bullets import HomingRocket
        from core.bullets import LaserBeam
        from core.bullets import PlasmaBullet
        from core.bullets import ShotgunPellet
        data =load_data ()
        active_slot =min (data .get ("active_slot",0 ),self .ship_slots -1 )
        slots =data .get ("weapon_slots",[0 ,-1 ,-1 ])
        if slots [active_slot ]==-1 :
            return []
        self .weapon_type =slots [active_slot ]

        from game_data.weapons import weapon_damage_mult 
        wmult =weapon_damage_mult (data ,self .weapon_type )
        now =pygame .time .get_ticks ()
        bullets =[]
        base_angle =-math .pi /2 

        if now -self .last_shot <self .shoot_delay *16 :
            return bullets 
        self .last_shot =now 

        if _wt ==0 :
            for i in range (self .bullet_count ):
                offset =(i -(self .bullet_count -1 )/2 )*15 
                crit =random .random ()<self .crit_chance 
                bullets .append (Bullet (self .x +offset ,self .y -self .h //2 ,self .damage *wmult ,self .bullet_speed ,data .get ("color_theme","orange"),crit ))
        elif _wt ==1 :
            bullets .append (PlasmaBullet (self .x ,self .y -self .h //2 ,self .damage *1.5 *wmult ,self .bullet_speed *0.8 ,data .get ("color_theme","orange")))
        elif _wt ==2 :
            if now -self .last_rocket_shot >=self .rocket_cooldown_ms :
                self .last_rocket_shot =now 
                bullets .append (HomingRocket (self .x ,self .y -self .h //2 ,self .damage *2 *wmult *getattr (self ,"_rocket_penalty" ,1.0 ) ,self .bullet_speed *0.8 ,data .get ("color_theme","orange")))
        elif _wt ==3 :
            if now -self .last_shotgun_shot >=self .shotgun_reload_ms :
                self .last_shotgun_shot =now 
                for i in range (5 ):
                    angle =base_angle +(i -2 )*0.15 
                    bullets .append (ShotgunPellet (self .x ,self .y -self .h //2 ,self .damage *0.6 *wmult ,self .bullet_speed *1.2 ,angle ,data .get ("color_theme","orange")))
        elif _wt ==4 :
            if getattr (self ,"_laser",None )is not None and self ._laser .life >0 :
                self ._laser .life =0 
            beam =LaserBeam (self .x ,self .y -self .h //2 ,self .damage *1.2 *wmult ,data .get ("color_theme","orange"))
            beam .owner =self 
            self ._laser =beam 
            bullets .append (beam )
            if now -getattr (self ,"_laser_snd" ,0 )>350 :
                music_manager .play_sfx ("laser")
                self ._laser_snd =now 
        elif _wt ==5 :
            if now -self .last_volley_shot >=self .volley_cooldown_ms :
                self .last_volley_shot =now 
                for i in range (5 ):
                    bullets .append (HomingRocket (self .x +(i -2 )*12 ,self .y -self .h //2 ,self .damage *0.9 *wmult ,self .bullet_speed *0.8 ,data .get ("color_theme","orange")))
        elif _wt ==6 :
            if now -self .last_harpoon_shot >=self .harpoon_cooldown_ms :
                self .last_harpoon_shot =now 
                harpoon =Bullet (self .x ,self .y -self .h //2 ,self .damage *2.5 *wmult ,self .bullet_speed *1.6 ,data .get ("color_theme","orange"))
                harpoon .piercing =True 
                harpoon .hits =set ()
                harpoon .ricochet_max =3 
                bullets .append (harpoon )
        elif _wt ==7 :
            if now -self .last_triple_shot >=self .triple_cooldown_ms :
                self .last_triple_shot =now 
                for i in range (3 ):
                    bullets .append (PlasmaBullet (self .x +(i -1 )*16 ,self .y -self .h //2 ,self .damage *1.1 *wmult ,self .bullet_speed *0.9 ,data .get ("color_theme","orange")))
        elif _wt ==8 :
            if now -self .last_storm_shot >=self .storm_reload_ms :
                self .last_storm_shot =now 
                for i in range (8 ):
                    angle =base_angle +(i -3.5 )*0.12 
                    bullets .append (ShotgunPellet (self .x ,self .y -self .h //2 ,self .damage *0.45 *wmult ,self .bullet_speed *1.25 ,angle ,data .get ("color_theme","orange")))

        for b in bullets :
            b .wid =self .weapon_type 
        return bullets 
