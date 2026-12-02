import math
import random
import os
import sys
import copy
import json
import time
import datetime

import pygame
import extras.prefs as prefs

import settings
from settings import *
from localization import *
from data_manager import *
from settings import BLACK, GRAY, HEIGHT, NEON_GREEN, NEON_RED, WHITE, WIDTH, font, get_theme_color, screen


class Boss :
    def __init__ (self ,diff =1 ,boss_level =1 ,color_theme ="orange"):
        self .x =WIDTH //2 
        self .y =-120 
        self .w =140 
        self .h =120 
        self .boss_level =boss_level 
        self .max_hp =min (1000000 ,80 +boss_level *40 ) 
        self .hp =self .max_hp 
        self .speed =1.8 

        self .has_laser =boss_level >=10 
        self .has_shield =boss_level >=15 
        self .max_shield_hp =min (1000000 ,90 +boss_level *45 )if self .has_shield else 0 
        self .shield_hp =self .max_shield_hp 

        self .laser_timer =0 
        self .laser_delay =180 
        self .laser_phase =0 
        self .laser_angle =0 
        self .laser_active =False 

        self .shoot_delay =max (16 ,34 -boss_level )
        self .shoot_timer =0 
        self .max_bullets =70 
        self .bullets =[]
        self .coin =80 +boss_level *40 
        self .anim =0 
        self .direction =1 
        self .entered =False 
        self .hit_flash =0 
        self .bullet_count =min (8 ,4 +boss_level //3 )
        self .phase =0 
        self .phase_timer =0 
        self .mech_timer =0 
        self .dash_timer =0 
        self .phase =1 
        self .overheat =0 
        self .rocket_timer =0 
        self .bullet_dmg =min (200 ,2 +boss_level //2 )
        self .rocket_dmg =20 
        self .heat =0 
        self .attack_n =0 
        self .warn_timer =0 
        self .vuln_timer =0 
        self .color =get_theme_color (color_theme ,"main")
        self .light_color =get_theme_color (color_theme ,"light")

    def take_damage_from_bullet (self ,dmg ):
        if getattr (self ,"vuln_timer" ,0 )>0 :
            dmg *=2 
        if self .has_shield and self .shield_hp >0 :
            self .shield_hp -=dmg 
            if self .shield_hp <=0 :
                self .shield_hp =0 
                self .has_shield =False 
            self .hit_flash =1.0 
            return False 
        self .hp -=dmg 
        self .hit_flash =1.0 
        return self .hp <=0 

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        from core .bullets import BossBullet 
        if not self .entered :
            self .y +=self .speed *dt 
            if self .y >=110 :
                self .entered =True 
                self .y =110 
        else :
            self .anim +=0.05 *dt 
            self .x =WIDTH /2 
            self .y =110 
            self .overheat =max (0 ,self .overheat -dt )
            if self .overheat >0 :
                self .shoot_timer =0 
            else :
                self .shoot_timer +=dt 
                if (self .shoot_timer >=self .shoot_delay and player_x is not None
                and len (self .bullets )<self .max_bullets ):
                    self .shoot_timer =0 
                    base_angle =math .atan2 (player_y -self .y ,player_x -self .x )
                    shots =min (5 ,self .max_bullets -len (self .bullets ))
                    for i in range (shots ):
                        angle =base_angle +(i -shots /2 )*0.13 
                        self .bullets .append (BossBullet (self .x ,self .y ,angle ,5 ,self .light_color ))
                    self .heat +=shots 
                    if self .heat >=30 :
                        self .heat =0 
                        self .overheat =60 

        if self .boss_level >=30 and self .entered and player_x is not None :
            self .rocket_timer +=dt 
            if self .rocket_timer >=300 and len (self .bullets )<self .max_bullets -5 :
                self .rocket_timer =0 
                base =math .atan2 (player_y -self .y ,player_x -self .x )
                for k in range (5 ):
                    b =BossBullet (self .x ,self .y ,base +(k -2 )*0.12 ,3 ,self .light_color )
                    b .homing =True 
                    b .dmg =self .rocket_dmg 
                    self .bullets .append (b )

        for b in self .bullets [:]:
            if getattr (b ,"homing" ,False )and player_x is not None :
                tgt =math .atan2 (player_y -b .y ,player_x -b .x )
                diff =(tgt -b .angle +math .pi )%math .tau -math .pi 
                b .angle +=max (-0.12 ,min (0.12 ,diff ))
            b .update (dt )
            if b .x <-50 or b .x >WIDTH +50 or b .y <-50 or b .y >HEIGHT +50 :
                self .bullets .remove (b )

        self .hit_flash =max (0 ,self .hit_flash -0.05 *dt )

    def draw (self ):
        x ,y =self .x ,self .y 
        size_mult =1.0 
        fx =False

        if self .laser_phase ==1 :
            ex =x +math .cos (self .laser_angle )*2000 
            ey =y +math .sin (self .laser_angle )*2000 
            pygame .draw .line (settings.screen ,(255 ,100 ,100 ),(x ,y ),(ex ,ey ),2 )
        elif self .laser_phase ==2 :
            ex =x +math .cos (self .laser_angle )*2000 
            ey =y +math .sin (self .laser_angle )*2000 
            pygame .draw .line (settings.screen ,(255 ,0 ,0 ),(x ,y ),(ex ,ey ),12 )
            pygame .draw .line (settings.screen ,(255 ,200 ,100 ),(x ,y ),(ex ,ey ),6 )
            pygame .draw .line (settings.screen ,(255 ,255 ,255 ),(x ,y ),(ex ,ey ),2 )

        f =(30 +math .sin (self .anim )*10 )if fx else 0 
        pygame .draw .polygon (settings.screen ,self .color ,[(x -int (35 *size_mult ),y +int (55 *size_mult )),
        (x ,y +int (55 *size_mult )+f ),
        (x +int (35 *size_mult ),y +int (55 *size_mult ))])
        color =WHITE if self .hit_flash >0 else self .color 
        pts =[(x ,y -int (55 *size_mult )),(x -int (65 *size_mult ),y -int (20 *size_mult )),
        (x -int (55 *size_mult ),y +int (30 *size_mult )),(x ,y +int (55 *size_mult )),
        (x +int (55 *size_mult ),y +int (30 *size_mult )),(x +int (65 *size_mult ),y -int (20 *size_mult ))]
        pygame .draw .polygon (settings.screen ,color ,pts )
        pygame .draw .polygon (settings.screen ,self .light_color ,pts ,4 )

        if self .has_shield and self .shield_hp >0 and fx :
            pygame .draw .circle (settings.screen ,(0 ,200 ,255 ),(int (x ),int (y )),int (80 *size_mult ),3 )
            pygame .draw .circle (settings.screen ,(150 ,220 ,255 ),(int (x ),int (y )),int (80 *size_mult ),1 )

        eye_size =int (18 *size_mult )
        for dx in [-int (28 *size_mult ),int (28 *size_mult )]:
            pygame .draw .circle (settings.screen ,WHITE ,(x +dx ,y -int (15 *size_mult )),eye_size )
            pygame .draw .circle (settings.screen ,NEON_RED ,(x +dx ,y -int (15 *size_mult )),int (eye_size *0.6 ))
            pygame .draw .circle (settings.screen ,BLACK ,(x +dx ,y -int (15 *size_mult )),int (eye_size *0.3 ))

        bw =min (350 ,WIDTH -60 )
        bx =WIDTH //2 -bw //2 
        by =50 
        pygame .draw .rect (settings.screen ,GRAY ,(bx -2 ,by -2 ,bw +4 ,28 ))

        hp_ratio =self .hp /self .max_hp 
        if self .has_shield and self .shield_hp >0 :
            sh_ratio =self .shield_hp /self .max_shield_hp 
            pygame .draw .rect (settings.screen ,(30 ,30 ,80 ),(bx ,by ,bw ,24 ))
            pygame .draw .rect (settings.screen ,(0 ,200 ,255 ),(bx ,by ,bw *sh_ratio ,24 ))
        else :
            pygame .draw .rect (settings.screen ,NEON_RED ,(bx ,by ,bw ,24 ))
            pygame .draw .rect (settings.screen ,NEON_GREEN ,(bx ,by ,bw *hp_ratio ,24 ))

        pygame .draw .rect (settings.screen ,WHITE ,(bx ,by ,bw ,24 ),2 )

        if self .has_shield and self .shield_hp >0 :
            hp_text =font .render (f"BOSS LVL {self .boss_level }  SHIELD: {int (self .shield_hp )} / {int (self .max_shield_hp )}",True ,WHITE )
        else :
            hp_text =font .render (f"BOSS LVL {self .boss_level }  {int (self .hp )} / {int (self .max_hp )}",True ,WHITE )
        settings.screen .blit (hp_text ,(WIDTH //2 -hp_text .get_width ()//2 ,by +3 ))

        for b in self .bullets :
            b .draw ()

    def laser_hits_player (self ,player ):
        if not self .laser_active :
            return False 
        px ,py =player .x ,player .y 
        x1 ,y1 =self .x ,self .y 
        x2 =x1 +math .cos (self .laser_angle )*2000 
        y2 =y1 +math .sin (self .laser_angle )*2000 
        dx ,dy =x2 -x1 ,y2 -y1 
        denom =dx *dx +dy *dy 
        if denom ==0 :
            return False 
        t =((px -x1 )*dx +(py -y1 )*dy )/denom 
        t =max (0 ,min (1 ,t ))
        return math .hypot (px -(x1 +t *dx ),py -(y1 +t *dy ))<30 

    def get_rect (self ):
        size_mult =1.0 
        fx =False
        return pygame .Rect (self .x -int (65 *size_mult ),self .y -int (55 *size_mult ),
        int (130 *size_mult ),int (110 *size_mult ))


class BossLaser (Boss ):
    def __init__ (self ,diff =1 ,boss_level =1 ,color_theme ="orange"):
        super ().__init__ (diff ,boss_level ,color_theme )
        self .color =(255 ,100 ,0 )
        self .light_color =(255 ,200 ,50 )
        self .laser_phase =0 
        self .laser_timer =0 
        self .laser_angle =0 
        self .laser_active =False 

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        super ().update (player_x ,player_y ,dt )
        self .laser_timer +=dt 
        if self .laser_phase ==0 and self .laser_timer >180 and player_x is not None :
            self .laser_phase =1 
            self .laser_timer =0 
            self .laser_angle =math .atan2 (player_y -self .y ,player_x -self .x )
        elif self .laser_phase ==1 :
            if self .laser_timer >40 :
                self .laser_phase =2 
                self .laser_timer =0 
                self .laser_active =True 
        elif self .laser_phase ==2 :
            if self .laser_timer >20 :
                self .laser_phase =0 
                self .laser_timer =0 
                self .laser_active =False 

    def draw (self ):
        super ().draw ()
        if self .laser_phase ==1 :
            ex =self .x +math .cos (self .laser_angle )*2000 
            ey =self .y +math .sin (self .laser_angle )*2000 
            pygame .draw .line (settings.screen ,(255 ,100 ,100 ),(self .x ,self .y ),(ex ,ey ),2 )
        elif self .laser_phase ==2 :
            ex =self .x +math .cos (self .laser_angle )*2000 
            ey =self .y +math .sin (self .laser_angle )*2000 
            pygame .draw .line (settings.screen ,(255 ,0 ,0 ),(self .x ,self .y ),(ex ,ey ),12 )
            pygame .draw .line (settings.screen ,(255 ,200 ,100 ),(self .x ,self .y ),(ex ,ey ),6 )
            pygame .draw .line (settings.screen ,(255 ,255 ,255 ),(self .x ,self .y ),(ex ,ey ),2 )

    def laser_hits_player (self ,player ):
        if not self .laser_active :
            return False 
        px ,py =player .x ,player .y 
        x1 ,y1 =self .x ,self .y 
        x2 =x1 +math .cos (self .laser_angle )*2000 
        y2 =y1 +math .sin (self .laser_angle )*2000 
        dx ,dy =x2 -x1 ,y2 -y1 
        denom =dx *dx +dy *dy 
        if denom ==0 :
            return False 
        t =((px -x1 )*dx +(py -y1 )*dy )/denom 
        t =max (0 ,min (1 ,t ))
        return math .hypot (px -(x1 +t *dx ),py -(y1 +t *dy ))<30 


class BossSummoner (Boss ):
    def __init__ (self ,diff =1 ,boss_level =1 ,color_theme ="orange"):
        super ().__init__ (diff ,boss_level ,color_theme )
        self .color =(180 ,0 ,255 )
        self .light_color =(220 ,100 ,255 )
        self .summon_timer =0 
        self .summon_delay =max (180 ,300 -boss_level *5 )
        self .summoned_enemies =[]

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        from core.enemies import Enemy
        super ().update (player_x ,player_y ,dt )
        self .summon_timer +=dt 
        if self .summon_timer >=self .summon_delay and self .entered :
            self .summon_timer =0 
            for i in range (2 +self .boss_level //3 ):
                if len (self .summoned_enemies )>=4 :
                    break 
                e =Enemy (self .boss_level )
                e .x =random .randint (80 ,WIDTH -80 )
                e .y =self .y +40 
                e .life =120 
                self .summoned_enemies .append (e )

    def draw (self ):
        super ().draw ()
        r =int (90 +15 *math .sin (self .anim *2 ))
        pygame .draw .circle (settings.screen ,(180 ,0 ,255 ),(int (self .x ),int (self .y )),r ,2 )
        for e in self .summoned_enemies :
            e .draw ()

    def update_summoned (self ,player_x ,player_y ,dt ):
        for e in self .summoned_enemies [:]:
            e .life =getattr (e ,"life" ,120 )-dt 
            e .update (player_x ,player_y ,dt )
            if e .hp <=0 or e .y >HEIGHT +50 or e .life <=0 :
                self .summoned_enemies .remove (e )


class BossSplitter (Boss ):
    def __init__ (self ,diff =1 ,boss_level =1 ,color_theme ="orange"):
        super ().__init__ (diff ,boss_level ,color_theme )
        self .color =(0 ,255 ,150 )
        self .light_color =(100 ,255 ,200 )
        self .has_split =False 
        self .clones =[]

    def update (self ,player_x =None ,player_y =None ,dt =1.0 ):
        super ().update (player_x ,player_y ,dt )
        if not self .has_split and self .hp <=self .max_hp *0.5 :
            self .has_split =True 
            for _ in range (2 ):
                clone =Boss (self .boss_level ,max (1 ,self .boss_level //2 ),"orange")
                clone .x =self .x +random .randint (-100 ,100 )
                clone .y =self .y +random .randint (-50 ,50 )
                clone .max_hp =self .max_hp //4 
                clone .hp =clone .max_hp 
                clone .entered =True 
                clone .coin =self .coin //4 
                self .clones .append (clone )

    def update_clones (self ,player_x ,player_y ,dt ):
        for c in self .clones [:]:
            c .update (player_x ,player_y ,dt )
            if c .hp <=0 :
                self .clones .remove (c )

    def draw (self ):
        super ().draw ()
        for c in self .clones :
            c .draw ()


def spawn_random_boss (boss_level ,color_theme ):
    boss_type =(boss_level -1 )%4 
    if boss_type ==0 :
        return Boss (1 ,boss_level ,color_theme )
    elif boss_type ==1 :
        return BossLaser (1 ,boss_level ,color_theme )
    elif boss_type ==2 :
        return BossSummoner (1 ,boss_level ,color_theme )
    else :
        return BossSplitter (1 ,boss_level ,color_theme )
