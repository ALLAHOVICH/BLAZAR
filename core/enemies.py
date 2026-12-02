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
from settings import BLACK, BLAZAR_ORANGE, BLAZAR_YELLOW, GRAY, HEIGHT, NEON_GREEN, NEON_PINK, NEON_PURPLE, NEON_RED, WHITE, WIDTH, screen


class Enemy :
    registry =[]

    def __init__ (self ,diff =1 ):
        s =random .randint (28 ,45 )
        self .x =random .randint (s ,WIDTH -s )
        self .y =-s 
        self .w =s 
        self .h =s 
        self .speed =random .randint (2 ,4 )+min (2 ,diff //10 )
        self .hp =2 +diff //5 
        self .max_hp =self .hp 
        self .coin =random .randint (1 ,10 )
        self .anim =random .random ()*5 
        self .angle =0 
        self .color =random .choice ([BLAZAR_ORANGE ,NEON_RED ,NEON_PURPLE ,NEON_PINK ])
        self .hit_flash =0 
        self .bullets =[]
        self .heal_glow =0.0 
        self .aura_speed =1.0 
        self .aura_time =0.0 
        Enemy .registry .append (self )

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        if player_x is not None and player_y is not None :
            dx =player_x -self .x 
            dy =player_y -self .y 
            dist =math .hypot (dx ,dy )
            if dist >1 :
                spd =self .speed *getattr (self ,"aura_speed",1.0 )
                self .x +=(dx /dist )*spd *dt 
                self .y +=(dy /dist )*spd *dt 
            else :
                self .y +=self .speed *dt 
        else :
            self .y +=self .speed *dt 
        half_w =self .w //2 
        self .x =max (half_w ,min (WIDTH -half_w ,self .x ))
        self .angle +=0.03 *dt 
        self .anim +=0.1 *dt 
        self .hit_flash =max (0 ,self .hit_flash -0.05 *dt )
        self .heal_glow =max (0.0 ,self .heal_glow -0.04 *dt )
        if self .aura_time >0 :
            self .aura_time -=dt 
            if self .aura_time <=0 :
                self .aura_speed =1.0 

    def take_damage_from_bullet (self ,dmg ):
        self .hp -=dmg 
        self .hit_flash =1.0 
        return self .hp <=0 

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        s =self .w //2 
        f =5 +math .sin (self .anim )*2 
        pygame .draw .polygon (settings.screen ,BLAZAR_ORANGE ,[(x -6 ,y +s ),(x ,y +s +f ),(x +6 ,y +s )])
        color =WHITE if self .hit_flash >0 else self .color 
        pts =[(x ,y +s ),(x -s ,y -s //3 ),(x -s //2 ,y -s ),
        (x ,y -s ),(x +s //2 ,y -s ),(x +s ,y -s //3 )]
        pygame .draw .polygon (settings.screen ,color ,pts )
        pygame .draw .polygon (settings.screen ,WHITE ,pts ,2 )
        pygame .draw .circle (settings.screen ,BLAZAR_YELLOW ,(x ,y -4 ),5 )
        pygame .draw .circle (settings.screen ,BLACK ,(x ,y -4 ),2 )
        if self .heal_glow >0 :
            pygame .draw .circle (settings.screen ,(120 ,255 ,150 ),(x ,y ),s +6 ,2 )
        if self .hp <self .max_hp :
            bw =self .w 
            pygame .draw .rect (settings.screen ,GRAY ,(x -bw //2 ,y -self .h //2 -10 ,bw ,4 ))
            pygame .draw .rect (settings.screen ,NEON_GREEN ,(x -bw //2 ,y -self .h //2 -10 ,
            int (bw *max (0.0 ,min (1.0 ,self .hp /max (1 ,self .max_hp )))),4 ))

    def get_rect (self ):
        return pygame .Rect (int (self .x -self .w //2 ),int (self .y -self .h //2 ),self .w ,self .h )


class EnemyShooter (Enemy ):
    def __init__ (self ,diff =1 ):
        super ().__init__ (diff )
        self .hp =4 +diff //3 
        self .max_hp =self .hp 
        self .coin =random .randint (4 ,15 )
        self .color =(255 ,100 ,200 )
        self .shoot_timer =0 
        self .shoot_delay =max (50 ,120 -diff *2 )
        self .bullets =[]

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        from core.bullets import BossBullet
        super ().update (player_x ,player_y ,dt )
        self .shoot_timer +=dt 
        if (self .shoot_timer >=self .shoot_delay and 
        player_x is not None and player_y is not None and self .y >0 ):
            self .shoot_timer =0 
            angle =math .atan2 (player_y -self .y ,player_x -self .x )
            self .bullets .append (BossBullet (self .x ,self .y ,angle ,4 ,(255 ,50 ,100 )))

    def draw (self ):
        super ().draw ()
        pygame .draw .circle (settings.screen ,(255 ,100 ,200 ),(int (self .x ),int (self .y -self .w //2 -6 )),3 )
        for b in self .bullets :
            b .draw ()

    def update_bullets (self ,dt =1.0 ):
        for b in self .bullets [:]:
            b .update (dt )
            if b .x <-50 or b .x >WIDTH +50 or b .y <-50 or b .y >HEIGHT +50 :
                self .bullets .remove (b )


class EnemyShield (Enemy ):
    def __init__ (self ,diff =1 ):
        super ().__init__ (diff )
        self .hp =6 +diff //2 
        self .max_hp =self .hp 
        self .shield_hp =3 +diff //4 
        self .max_shield =self .shield_hp 
        self .coin =random .randint (6 ,18 )
        self .color =(80 ,200 ,255 )
        self .shield_active =True 

    def take_damage_from_bullet (self ,dmg ):
        if self .shield_active and self .shield_hp >0 :
            self .shield_hp -=dmg 
            if self .shield_hp <=0 :
                self .shield_hp =0 
                self .shield_active =False 
            self .hit_flash =1.0 
            return False 
        self .hp -=dmg 
        self .hit_flash =1.0 
        return self .hp <=0 

    def draw (self ):
        if self .shield_active :
            r =self .w //2 +6 
            pygame .draw .circle (settings.screen ,(80 ,180 ,255 ),(int (self .x ),int (self .y )),r ,3 )
            pygame .draw .circle (settings.screen ,(150 ,220 ,255 ),(int (self .x ),int (self .y )),r ,1 )
        super ().draw ()
        if self .shield_active and self .shield_hp <self .max_shield :
            bw =self .w 
            ratio =self .shield_hp /self .max_shield 
            pygame .draw .rect (settings.screen ,(30 ,30 ,60 ),(int (self .x )-bw //2 ,int (self .y )-self .h //2 -16 ,bw ,3 ))
            pygame .draw .rect (settings.screen ,(80 ,180 ,255 ),(int (self .x )-bw //2 ,int (self .y )-self .h //2 -16 ,int (bw *ratio ),3 ))


class EnemyLaser (Enemy ):
    def __init__ (self ,diff =1 ):
        super ().__init__ (diff )
        self .hp =3 +diff //4 
        self .max_hp =self .hp 
        self .coin =random .randint (5 ,14 )
        self .color =(255 ,255 ,0 )
        self .laser_timer =0 
        self .laser_delay =max (80 ,150 -diff *2 )
        self .laser_phase =0 
        self .laser_angle =0 
        self .laser_active =False 

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        super ().update (player_x ,player_y ,dt )
        self .laser_timer +=dt 
        if self .laser_phase ==0 :
            if self .laser_timer >=self .laser_delay and player_x is not None :
                self .laser_phase =1 
                self .laser_timer =0 
                self .laser_angle =math .atan2 (player_y -self .y ,player_x -self .x )
        elif self .laser_phase ==1 :
            if self .laser_timer >=30 :
                self .laser_phase =2 
                self .laser_timer =0 
                self .laser_active =True 
        elif self .laser_phase ==2 :
            if self .laser_timer >=12 :
                self .laser_phase =0 
                self .laser_timer =0 
                self .laser_active =False 

    def draw (self ):
        super ().draw ()
        from core.bullets import _blit_glow 
        end_x =self .x +math .cos (self .laser_angle )*2000 
        end_y =self .y +math .sin (self .laser_angle )*2000 
        if self .laser_phase ==1 :
            pygame .draw .line (settings.screen ,(255 ,110 ,110 ),(self .x ,self .y ),(end_x ,end_y ),2 )
            pulse_r =int (20 +4 *math .sin (pygame .time .get_ticks ()*0.03 ))
            pygame .draw .circle (settings.screen ,(255 ,80 ,80 ),(int (self .x ),int (self .y )),pulse_r ,2 )
            _blit_glow (int (self .x ),int (self .y ),(255 ,80 ,80 ),pulse_r )
        elif self .laser_phase ==2 :
            pygame .draw .line (settings.screen ,(140 ,0 ,0 ),(self .x ,self .y ),(end_x ,end_y ),18 )
            pygame .draw .line (settings.screen ,(255 ,40 ,20 ),(self .x ,self .y ),(end_x ,end_y ),11 )
            pygame .draw .line (settings.screen ,(255 ,150 ,70 ),(self .x ,self .y ),(end_x ,end_y ),6 )
            pygame .draw .line (settings.screen ,(255 ,255 ,240 ),(self .x ,self .y ),(end_x ,end_y ),2 )
            _blit_glow (int (self .x ),int (self .y ),(255 ,90 ,50 ),26 )

    def laser_hits_player (self ,player ):
        if not self .laser_active :
            return False 
        px ,py =player .x ,player .y 
        x1 ,y1 =self .x ,self .y 
        x2 =x1 +math .cos (self .laser_angle )*2000 
        y2 =y1 +math .sin (self .laser_angle )*2000 
        dx =x2 -x1 
        dy =y2 -y1 
        denom =dx *dx +dy *dy 
        if denom ==0 :
            return False 
        t =((px -x1 )*dx +(py -y1 )*dy )/denom 
        t =max (0 ,min (1 ,t ))
        cx =x1 +t *dx 
        cy =y1 +t *dy 
        return math .hypot (px -cx ,py -cy )<25 


class EnemyHealer (Enemy ):
    def __init__ (self ,diff =1 ):
        super ().__init__ (diff )
        self .hp =5 +diff //3 
        self .max_hp =self .hp 
        self .coin =random .randint (6 ,16 )
        self .color =(120 ,255 ,150 )
        self .heal_timer =0 
        self .heal_delay =100 

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        super ().update (player_x ,player_y ,dt )
        self .heal_timer +=dt 
        if self .heal_timer <self .heal_delay or self .y <0 :
            return 
        self .heal_timer =0 
        healed =False 
        for ally in Enemy .registry :
            if ally is self or ally .hp <=0 :
                continue 
            if math .hypot (ally .x -self .x ,ally .y -self .y )>170 :
                continue 
            if ally .hp <ally .max_hp :
                ally .hp =min (ally .max_hp ,ally .hp +1 )
                ally .heal_glow =1.0 
                healed =True 
        if healed :
            self .heal_glow =1.0 
        if len (Enemy .registry )>120 :
            Enemy .registry [:]=[e for e in Enemy .registry if e .hp >0 and e .y <HEIGHT +300 ]

    def draw (self ):
        super ().draw ()
        pygame .draw .circle (settings.screen ,(120 ,255 ,150 ),(int (self .x ),int (self .y -4 )),2 )


class EnemyElite (Enemy ):
    def __init__ (self ,diff =1 ):
        super ().__init__ (diff )
        self .w +=12 
        self .h +=12 
        self .hp =12 +diff //2 
        self .max_hp =self .hp 
        self .coin =random .randint (15 ,30 )
        self .color =(255 ,200 ,60 )
        self .speed =max (1 ,self .speed -1 )

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        super ().update (player_x ,player_y ,dt )
        for ally in Enemy .registry :
            if ally is self or ally .hp <=0 :
                continue 
            if math .hypot (ally .x -self .x ,ally .y -self .y )>180 :
                continue 
            ally .aura_speed =1.45 
            ally .aura_time =20 

    def draw (self ):
        r =self .w //2 +10 
        pulse =3 +math .sin (self .anim )*2 
        pygame .draw .circle (settings.screen ,(255 ,200 ,60 ),(int (self .x ),int (self .y )),int (r +pulse ),2 )
        super ().draw ()


class EnemySplitter (Enemy ):
    def __init__ (self ,diff =1 ):
        super ().__init__ (diff )
        self .hp =5 +diff //3 
        self .max_hp =self .hp 
        self .coin =random .randint (8 ,18 )
        self .color =(180 ,120 ,255 )
        self .split_into =None 

    def take_damage_from_bullet (self ,dmg ):
        was_alive =self .hp >0 
        dead =super ().take_damage_from_bullet (dmg )
        if dead and was_alive and self .split_into is None :
            self .split_into =[]
            for side in (-1 ,1 ):
                child =Enemy (1 )
                child .w =max (18 ,self .w //2 )
                child .h =max (18 ,self .h //2 )
                child .x =max (20 ,min (WIDTH -20 ,self .x +side *self .w *0.35 ))
                child .y =self .y 
                child .hp =1 +self .max_hp //6 
                child .max_hp =child .hp 
                child .coin =max (1 ,self .coin //4 )
                child .color =self .color 
                child .speed =self .speed +1 
                self .split_into .append (child )
        return dead 

    def draw (self ):
        r =self .w //2 +6 
        pygame .draw .line (settings.screen ,(180 ,120 ,255 ),(self .x -r ,self .y ),(self .x +r ,self .y ),2 )
        super ().draw ()


def nearest_enemy_to (x ,y ):
    best =None 
    best_d =1e9 
    for e in Enemy .registry :
        if e .hp <=0 or e .y <-50 :
            continue 
        d =math .hypot (e .x -x ,e .y -y )
        if d <best_d :
            best_d =d 
            best =e 
    return best 


def spawn_random_enemy (diff ):
    if diff <4 :
        return Enemy (diff )
    if diff >=16 :
        r0 =random .random ()
        if r0 <0.12 :
            return EnemySplitter (diff )
    r =random .random ()
    if diff >=10 :
        if r <0.42 :
            return Enemy (diff )
        elif r <0.58 :
            return EnemyShooter (diff )
        elif r <0.72 :
            return EnemyShield (diff )
        elif r <0.84 :
            return EnemyLaser (diff )
        elif r <0.94 :
            return EnemyHealer (diff )
        else :
            return EnemyElite (diff )
    if r <0.55 :
        return Enemy (diff )
    elif r <0.75 :
        return EnemyShooter (diff )
    elif r <0.90 :
        return EnemyShield (diff )
    else :
        return EnemyLaser (diff )
