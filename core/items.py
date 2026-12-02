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
from data_manager import load_data
from settings import BLACK, BLAZAR_YELLOW, GOLD, NEON_BLUE, NEON_PINK, NEON_RED, WHITE, get_theme_color, screen, small_font


class Coin :
    def __init__ (self ,x ,y ,v ):
        self .x ,self .y =x ,y 
        self .v =v 
        self .anim =0 
        self .attracting =False 

    def update (self ,dt =1.0 ,player_x =None ,player_y =None ):
        if self .attracting and player_x is not None and player_y is not None :
            dx =player_x -self .x 
            dy =player_y -self .y 
            dist =math .hypot (dx ,dy )
            if dist >1 :
                pull_speed =8.0 
                self .x +=(dx /dist )*pull_speed *dt 
                self .y +=(dy /dist )*pull_speed *dt 
            else :
                self .x =player_x 
                self .y =player_y 
        else :
            self .y +=2 *dt 
        self .anim +=0.05 *dt 

    def draw (self ):
        r =8 +math .sin (self .anim )*1 
        size =int (r *2 +8 )
        icon =load_image ("sprites/pickups/coin",(size ,size ))
        if icon is not None :
            settings.screen .blit (icon ,(int (self .x )-size //2 ,int (self .y )-size //2 ))
        else :
            pygame .draw .circle (settings.screen ,GOLD ,(int (self .x ),int (self .y )),int (r ))
            pygame .draw .circle (settings.screen ,BLAZAR_YELLOW ,(int (self .x ),int (self .y )),int (r ),2 )
        t =small_font .render (str (self .v ),True ,BLACK )
        settings.screen .blit (t ,(self .x -4 ,self .y -8 ))

    def get_rect (self ):
        return pygame .Rect (self .x -8 ,self .y -8 ,16 ,16 )


class Magnet :
    def __init__ (self ,x ,y ):
        self .x ,self .y =x ,y 
        self .anim =0 
        self .life =600 

    def update (self ,dt =1.0 ):
        self .y +=1.5 *dt 
        self .anim +=0.1 *dt 
        self .life -=1 *dt 

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        pulse =1 +math .sin (self .anim )*0.15 
        r =int (12 *pulse )
        icon =load_image ("sprites/pickups/magnet",(r *2 +6 ,r *2 +6 ))
        if icon is not None :
            settings.screen .blit (icon ,(x -r -3 ,y -r -3 ))
            return 
        pygame .draw .circle (settings.screen ,(200 ,0 ,0 ),(x ,y ),r )
        pygame .draw .circle (settings.screen ,(255 ,50 ,50 ),(x ,y ),r ,2 )
        pygame .draw .arc (settings.screen ,WHITE ,(x -r +3 ,y -r +3 ,(r -3 )*2 ,(r -3 )*2 ),0.3 ,3.0 ,2 )
        pygame .draw .arc (settings.screen ,WHITE ,(x -r +3 ,y -r +3 ,(r -3 )*2 ,(r -3 )*2 ),3.5 ,6.0 ,2 )

    def get_rect (self ):
        return pygame .Rect (self .x -12 ,self .y -12 ,24 ,24 )


class Powerup :
    def __init__ (self ,x ,y ,kind ):
        self .x ,self .y =x ,y 
        self .kind =kind 
        self .anim =0 
        self .life =600 
        self .radius =16 

    def update (self ,dt =1.0 ):
        self .y +=1.5 *dt 
        self .anim +=0.1 *dt 
        self .life -=1 *dt 

    def draw (self ):
        x ,y =int (self .x ),int (self .y )
        pulse =1 +math .sin (self .anim )*0.15 
        r =int (self .radius *pulse )
        sprite ="sprites/pickups/shield"if self .kind =="shield"else "sprites/pickups/powerup"
        icon =load_image (sprite ,(r *2 +4 ,r *2 +4 ))
        if icon is not None :
            settings.screen .blit (icon ,(x -r -2 ,y -r -2 ))
            return 
        if self .kind =="bomb":
            pygame .draw .circle (settings.screen ,(30 ,30 ,30 ),(x ,y ),r )
            pygame .draw .circle (settings.screen ,NEON_RED ,(x ,y ),r ,3 )
            pygame .draw .circle (settings.screen ,BLAZAR_YELLOW ,(x ,y ),r //2 )
            pygame .draw .circle (settings.screen ,NEON_RED ,(x ,y ),3 )
        elif self .kind =="shield":
            pygame .draw .circle (settings.screen ,(30 ,30 ,80 ),(x ,y ),r )
            pygame .draw .circle (settings.screen ,NEON_BLUE ,(x ,y ),r ,3 )
            pygame .draw .circle (settings.screen ,WHITE ,(x ,y ),r //2 ,2 )
            pygame .draw .polygon (settings.screen ,NEON_BLUE ,[(x ,y -6 ),(x +6 ,y ),(x ,y +6 ),(x -6 ,y )])

    def get_rect (self ):
        return pygame .Rect (self .x -self .radius ,self .y -self .radius ,self .radius *2 ,self .radius *2 )


class Explosion :
    def __init__ (self ,x ,y ,size =15 ,color_theme ="orange"):
        self .parts =[]
        main_color =get_theme_color (color_theme ,"main")
        light_color =get_theme_color (color_theme ,"light")
        colors =[BLAZAR_YELLOW ,main_color ,light_color ,NEON_RED ,NEON_PINK ,NEON_BLUE ]
        size =max (1 ,int (size *settings .particle_scale ()))
        for _ in range (size ):
            a =random .random ()*6.28 
            s =random .uniform (2 ,7 )
            self .parts .append ([[x ,y ],[math .cos (a )*s ,math .sin (a )*s ],random .randint (2 ,6 ),random .choice (colors )])
        self .life =25 
        self .x ,self .y =x ,y 

    def update (self ,dt =1.0 ):
        self .life -=1 *dt 
        for p in self .parts :
            p [0 ][0 ]+=p [1 ][0 ]*dt 
            p [0 ][1 ]+=p [1 ][1 ]*dt 
            p [1 ][1 ]+=0.1 *dt 
            p [2 ]-=0.1 *dt 

    def draw (self ):
        try :
            import extras .prefs as _p 
            if not _p .get ("particles"):
                return 
        except Exception :
            pass 
        progress =1 -max (0.0 ,self .life )/25 
        ring_size =max (10 ,int (24 +progress *80 ))
        ring =load_image ("textures/ring",(ring_size ,ring_size ))
        if ring is not None :
            tinted =ring .copy ()
            tinted .set_alpha (max (0 ,min (255 ,int (170 *self .life /25 ))))
            settings.screen .blit (tinted ,(int (self .x -ring_size //2 ),int (self .y -ring_size //2 )))
        for p in self .parts :
            if p [2 ]>0 :
                pygame .draw .circle (settings.screen ,p [3 ],(int (p [0 ][0 ]),int (p [0 ][1 ])),int (p [2 ]))
