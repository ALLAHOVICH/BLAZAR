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
from effects.particles import spawn_engine_trail
from settings import BLAZAR_YELLOW, HEIGHT, NEON_BLUE, NEON_GREEN, WHITE, WIDTH, get_theme_color, screen


class Wingman :
    def __init__ (self ,side ,color_theme ="orange"):
        self .side =side 
        self .x =WIDTH //2 +side *40 
        self .y =HEIGHT -70 
        self .anim =0 
        self .radius =14 
        self .color =get_theme_color (color_theme ,"main")
        self .max_hp =5 
        self .hp =5 
        self .hit_flash =0 
        self .dead =False 
        self .respawn_timer =0 
        self .respawn_max =10 *60 
        self .shoot_cooldown =0 
        self .shoot_cooldown_max =5 
        self .rocket_reload_ms =2500 
        self .shotgun_reload_ms =1500 
        self .last_rocket_shot =pygame .time .get_ticks ()-self .rocket_reload_ms 
        self .last_shotgun_shot =pygame .time .get_ticks ()-self .shotgun_reload_ms 

    def update (self ,px ,py ,dt =1.0 ):
        if self .dead :
            self .respawn_timer -=dt 
            if self .respawn_timer <=0 :
                self .dead =False 
                self .hp =self .max_hp 
                self .respawn_timer =0 
            return 
        off_x ,off_y ,lerp =self .side *40 ,15 ,0.2 
        target_x =px +off_x 
        target_y =py +off_y 
        self .x +=(target_x -self .x )*lerp *dt 
        self .y +=(target_y -self .y )*lerp *dt 
        self .anim +=0.05 *dt 
        self .hit_flash =max (0 ,self .hit_flash -0.05 *dt )
        if self .shoot_cooldown >0 :
            self .shoot_cooldown -=dt 
        if random .random ()<0.15 *dt :
            spawn_engine_trail (self .x ,self .y +12 ,(50 ,180 ,255 ),count =1 )

    def can_shoot (self ):
        return (not self .dead )and self .shoot_cooldown <=0 

    def on_shoot (self ,cooldown =5 ):
        self .shoot_cooldown =cooldown 

    def fire (self ,weapon_type ,dmg ,spd ,color_theme ,fire_mult =1.0 ):
        from core .bullets import HomingRocket, PlasmaBullet, ShotgunPellet, WingmanBullet
        if not self .can_shoot ():
            return []
        if weapon_type ==4 :
            return []
        now =pygame .time .get_ticks ()
        if weapon_type in (2 ,5 )and now -self .last_rocket_shot <self .rocket_reload_ms :
            return []
        if weapon_type in (3 ,8 )and now -self .last_shotgun_shot <self .shotgun_reload_ms :
            return []
        out =[]
        if weapon_type ==0 :
            out .append (WingmanBullet (self .x ,self .y -12 ,dmg ,spd ,color_theme ))
        elif weapon_type ==1 :
            plasma =PlasmaBullet (self .x ,self .y -12 ,dmg *1.5 ,spd *0.8 ,color_theme )
            plasma .color =(255 ,100 ,255 )
            out .append (plasma )
        elif weapon_type ==2 :
            self .last_rocket_shot =now 
            out .append (HomingRocket (self .x ,self .y -12 ,dmg *2 ,spd *0.8 ,color_theme ))
        elif weapon_type ==3 :
            self .last_shotgun_shot =now 
            for i in range (3 ):
                angle =-math .pi /2 +(i -1 )*0.15 
                out .append (ShotgunPellet (self .x ,self .y -12 ,dmg *0.6 ,spd *1.2 ,angle ,color_theme ))
        elif weapon_type ==5 :
            self .last_rocket_shot =now 
            for i in range (3 ):
                out .append (HomingRocket (self .x +(i -1 )*10 ,self .y -12 ,dmg *1.1 ,spd *0.8 ,color_theme ))
        elif weapon_type ==6 :
            harpoon =WingmanBullet (self .x ,self .y -12 ,dmg *2.5 ,spd *1.6 ,color_theme )
            harpoon .piercing =True 
            harpoon .hits =set ()
            harpoon .ricochet_max =3 
            out .append (harpoon )
        elif weapon_type ==7 :
            for i in range (2 ):
                plasma =PlasmaBullet (self .x +(i -0.5 )*14 ,self .y -12 ,dmg *1.1 ,spd *0.9 ,color_theme )
                plasma .color =(190 ,130 ,255 )
                out .append (plasma )
        elif weapon_type ==8 :
            self .last_shotgun_shot =now 
            for i in range (6 ):
                angle =-math .pi /2 +(i -2.5 )*0.12 
                out .append (ShotgunPellet (self .x ,self .y -12 ,dmg *0.45 ,spd *1.25 ,angle ,color_theme ))
        self .on_shoot (max (1 ,int (5 /fire_mult )))
        return out 

    def draw (self ):
        if self .dead :
            ghost_alpha =int (80 *max (0.0 ,min (1.0 ,self .respawn_timer /self .respawn_max )))
            ghost =pygame .Surface ((30 ,30 ),pygame .SRCALPHA )
            pygame .draw .polygon (ghost ,(100 ,150 ,200 ,ghost_alpha ),[
            (15 ,3 ),(3 ,18 ),(6 ,27 ),(15 ,24 ),(24 ,27 ),(27 ,18 )
            ])
            settings.screen .blit (ghost ,(int (self .x )-15 ,int (self .y )-15 ))
            return 
        x ,y =self .x ,self .y 
        f =4 +math .sin (self .anim )*2 
        pygame .draw .polygon (settings.screen ,self .color ,[(x -4 ,y +10 ),(x ,y +10 +f ),(x +4 ,y +10 )])
        pygame .draw .polygon (settings.screen ,BLAZAR_YELLOW ,[(x -2 ,y +10 ),(x ,y +10 +f *0.6 ),(x +2 ,y +10 )])
        body_color =WHITE if self .hit_flash >0 else (50 ,180 ,255 )
        pts =[(x ,y -12 ),(x -8 ,y +4 ),(x -6 ,y +10 ),(x ,y +8 ),(x +6 ,y +10 ),(x +8 ,y +4 )]
        pygame .draw .polygon (settings.screen ,body_color ,pts )
        pygame .draw .polygon (settings.screen ,NEON_BLUE ,pts ,2 )
        pygame .draw .circle (settings.screen ,BLAZAR_YELLOW ,(x ,y -2 ),4 )
        pygame .draw .circle (settings.screen ,WHITE ,(x ,y -2 ),2 )
        if self .hp <self .max_hp :
            bw =24 
            ratio =max (0.0 ,self .hp /self .max_hp )
            pygame .draw .rect (settings.screen ,(30 ,30 ,50 ),(x -bw //2 ,y -22 ,bw ,3 ))
            pygame .draw .rect (settings.screen ,NEON_GREEN ,(x -bw //2 ,y -22 ,int (bw *ratio ),3 ))

    def take_damage (self ,n ):
        if self .dead :
            return False 
        self .hp -=n 
        self .hit_flash =1.0 
        if self .hp <=0 :
            self .hp =0 
            self .dead =True 
            self .respawn_timer =self .respawn_max 
            return True 
        return False 

    def get_rect (self ):
        return pygame .Rect (self .x -self .radius ,self .y -self .radius ,self .radius *2 ,self .radius *2 )
