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
from settings import BLAZAR_YELLOW, WHITE, get_theme_color, screen


_glow_cache ={}


def _glow_surface (color ,radius ):
    key =(tuple (color ),radius )
    surf =_glow_cache .get (key )
    if surf is None :
        surf =pygame .Surface ((radius *2 ,radius *2 ))
        surf .fill ((0 ,0 ,0 ))
        for i in range (8 ,0 ,-1 ):
            rr =max (1 ,int (radius *i /8 ))
            k =((1 -i /8 )**2 )*0.6 
            col =(int (color [0 ]*k ),int (color [1 ]*k ),int (color [2 ]*k ))
            pygame .draw .circle (surf ,col ,(radius ,radius ),rr )
        _glow_cache [key ]=surf 
    return surf 


def _blit_glow (x ,y ,color ,radius ):
    if radius <=0 :
        return 
    surf =_glow_surface (color ,radius )
    settings.screen .blit (surf ,(int (x )-radius ,int (y )-radius ),special_flags =pygame .BLEND_ADD )


def _streak (x ,y ,dx ,dy ,color ,length ,width =2 ):
    pygame .draw .line (settings.screen ,color ,(int (x ),int (y )),
    (int (x -dx *length ),int (y -dy *length )),width )
    pygame .draw .line (settings.screen ,(255 ,255 ,255 ),(int (x ),int (y )),
    (int (x -dx *length *0.45 ),int (y -dy *length *0.45 )),max (1 ,width -1 ))


class Bullet :
    wid =0 
    piercing =False 

    def __init__ (self ,x ,y ,dmg ,spd ,color_theme ="orange",crit =False ):
        self .x ,self .y =x ,y 
        self .dmg ,self .spd =dmg ,spd 
        self .crit =crit 
        self .hits =set ()
        self .color =(255 ,255 ,100 )if crit else get_theme_color (color_theme ,"main")

    def update (self ,dt =1.0 ):
        self .y -=self .spd *dt 

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        glow =(255 ,170 ,60 )if self .crit else self .color 
        _blit_glow (x ,y ,glow ,14 if self .crit else 10 )
        _streak (x ,y ,0 ,-1 ,glow ,28 if self .crit else 20 ,3 if self .crit else 2 )
        pygame .draw .circle (settings.screen ,(255 ,255 ,255 ),(x ,y ),3 if self .crit else 2 )

    def get_rect (self ):
        return pygame .Rect (self .x -2 ,self .y -6 ,4 ,12 )


class WingmanBullet :
    def __init__ (self ,x ,y ,dmg ,spd ,color_theme ="orange"):
        self .x ,self .y =x ,y 
        self .dmg =dmg 
        self .spd =spd 
        self .color =get_theme_color (color_theme ,"light")

    def update (self ,dt =1.0 ):
        self .y -=self .spd *dt 

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        _blit_glow (x ,y ,self .color ,9 )
        _streak (x ,y ,0 ,-1 ,self .color ,14 ,2 )
        pygame .draw .circle (settings.screen ,WHITE ,(x ,y ),2 )

    def get_rect (self ):
        return pygame .Rect (self .x -4 ,self .y -4 ,8 ,8 )


class BossBullet :
    def __init__ (self ,x ,y ,angle ,speed ,color ):
        self .x ,self .y =x ,y 
        self .angle =angle 
        self .speed =speed 
        self .color =color 
        self .trail =[]

    def update (self ,dt =1.0 ):
        self .trail .append ((self .x ,self .y ))
        if len (self .trail )>8 :
            self .trail .pop (0 )
        self .x +=math .cos (self .angle )*self .speed *dt 
        self .y +=math .sin (self .angle )*self .speed *dt 

    def draw (self ):
        for i ,p in enumerate (self .trail ):
            t =i /max (1 ,len (self .trail ))
            _blit_glow (int (p [0 ]),int (p [1 ]),self .color ,max (3 ,int (10 *t )))
        x ,y =int (self .x ),int (self .y )
        _blit_glow (x ,y ,self .color ,15 )
        pygame .draw .circle (settings.screen ,self .color ,(x ,y ),5 )
        pygame .draw .circle (settings.screen ,(255 ,255 ,255 ),(x ,y ),2 )

    def get_rect (self ):
        return pygame .Rect (self .x -6 ,self .y -6 ,12 ,12 )


class PlasmaBullet (Bullet ):
    piercing =True 

    def __init__ (self ,x ,y ,dmg ,spd ,color_theme ="orange"):
        super ().__init__ (x ,y ,dmg ,spd ,color_theme )
        self .color =(255 ,100 ,255 )

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        pulse =1 +0.12 *math .sin (pygame .time .get_ticks ()*0.02 )
        _blit_glow (x ,y ,(255 ,90 ,255 ),int (22 *pulse ))
        for i in range (3 ):
            pygame .draw .circle (settings.screen ,(255 ,120 ,255 ),(x ,y ),int ((10 -i *2 )*pulse ),1 )
        pygame .draw .circle (settings.screen ,(255 ,255 ,255 ),(x ,y ),4 )

    def get_rect (self ):
        return pygame .Rect (self .x -6 ,self .y -6 ,12 ,12 )


class HomingRocket (Bullet ):
    def __init__ (self ,x ,y ,dmg ,spd ,color_theme ="orange"):
        super ().__init__ (x ,y ,dmg ,spd ,color_theme )
        self .color =(255 ,180 ,0 )
        self .target =None 
        self .angle =-math .pi /2 
        self .trail =[]
        self .life =180 

    def update (self ,dt =1.0 ):
        self .life -=1 *dt 
        self .trail .append ((self .x ,self .y ))
        if len (self .trail )>10 :
            self .trail .pop (0 )
        if self .target is not None :
            if getattr (self .target ,"hp",1 )<=0 :
                self .target =None 
            else :
                dx =self .target .x -self .x 
                dy =self .target .y -self .y 
                target_angle =math .atan2 (dy ,dx )
                diff =target_angle -self .angle 
                while diff >math .pi :
                    diff -=2 *math .pi 
                while diff <-math .pi :
                    diff +=2 *math .pi 
                self .angle +=diff *0.15 *dt 
        self .x +=math .cos (self .angle )*self .spd *dt 
        self .y +=math .sin (self .angle )*self .spd *dt 

    def draw (self ):
        for i ,p in enumerate (self .trail ):
            t =i /max (1 ,len (self .trail ))
            _blit_glow (int (p [0 ]),int (p [1 ]),(255 ,int (80 +110 *t ),0 ),max (2 ,int (11 *t )))
        x ,y =int (self .x ),int (self .y )
        _blit_glow (x ,y ,(255 ,150 ,0 ),14 )
        pygame .draw .circle (settings.screen ,(255 ,210 ,80 ),(x ,y ),4 )
        pygame .draw .circle (settings.screen ,(255 ,255 ,255 ),(x ,y ),2 )

    def get_rect (self ):
        return pygame .Rect (self .x -5 ,self .y -5 ,10 ,10 )


def acquire_rocket_target (rocket ,enemies_list ):
    if rocket is None or not enemies_list :
        return 
    best =None 
    best_dist =float ("inf")
    for e in enemies_list :
        if e is None :
            continue 
        if getattr (e ,"hp",1 )<=0 :
            continue 
        d =math .hypot (e .x -rocket .x ,e .y -rocket .y )
        if d <best_dist :
            best_dist =d 
            best =e 
    rocket .target =best 


class ShotgunPellet (Bullet ):
    def __init__ (self ,x ,y ,dmg ,spd ,angle ,color_theme ="orange"):
        super ().__init__ (x ,y ,dmg ,spd ,color_theme )
        self .color =(255 ,200 ,100 )
        self .angle =angle 
        self .life =40 

    def update (self ,dt =1.0 ):
        self .life -=1 *dt 
        self .x +=math .cos (self .angle )*self .spd *dt 
        self .y +=math .sin (self .angle )*self .spd *dt 

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        _blit_glow (x ,y ,self .color ,8 )
        _streak (x ,y ,math .cos (self .angle ),math .sin (self .angle ),self .color ,12 ,2 )
        pygame .draw .circle (settings.screen ,(255 ,255 ,255 ),(x ,y ),2 )

    def get_rect (self ):
        return pygame .Rect (self .x -3 ,self .y -3 ,6 ,6 )


class LaserBeam :
    wid =0 
    piercing =True 

    def __init__ (self ,x ,y ,dmg ,color_theme ="orange"):
        self .x =x 
        self .y =y 
        self .dmg =dmg 
        self .hits =set ()
        self .color =(255 ,50 ,50 )
        self .life =8 
        self .width =6 
        self .owner =None 
        self .tick =0 

    def update (self ,dt =1.0 ):
        self .life -=1 *dt 
        self .tick +=dt 
        if self .tick >=5 :
            self .hits .clear ()
            self .tick =0 
        if self .owner is not None and self .life >0 :
            self .x =self .owner .x 
            self .y =self .owner .y -self .owner .h //2 

    def draw (self ):
        if self .life <=0 :
            return 
        x =self .x 
        pygame .draw .line (settings.screen ,(140 ,0 ,0 ),(x ,self .y ),(x ,0 ),self .width +10 )
        pygame .draw .line (settings.screen ,(255 ,50 ,30 ),(x ,self .y ),(x ,0 ),self .width +4 )
        pygame .draw .line (settings.screen ,(255 ,160 ,80 ),(x ,self .y ),(x ,0 ),self .width )
        pygame .draw .line (settings.screen ,(255 ,240 ,200 ),(x ,self .y ),(x ,0 ),max (2 ,self .width -3 ))
        _blit_glow (int (x ),int (self .y ),(255 ,80 ,40 ),18 )

    def get_rect (self ):
        return pygame .Rect (self .x -self .width //2 ,0 ,self .width ,self .y )


def bullet_hits (bullet ,enemy ):
    if not bullet .get_rect ().colliderect (enemy .get_rect ()):
        return False 
    if getattr (bullet ,"piercing",False ):
        if enemy in bullet .hits :
            return False 
        bullet .hits .add (enemy )
    return True 
