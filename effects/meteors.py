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
from settings import HEIGHT, WIDTH, screen


_meteor_surf =None 
_comet_cache ={}


def _meteor_image ():
    global _meteor_surf 
    if _meteor_surf is None :
        _meteor_surf =settings .load_image ("textures/meteor.png")
    return _meteor_surf 


def _comet_image (color ):
    if color not in _comet_cache :
        base =settings .load_image ("textures/comet.png")
        if base is None :
            _comet_cache [color ]=False 
        else :
            img =base .copy ()
            img .fill ((*color ,255 ),special_flags =pygame .BLEND_RGBA_MULT )
            _comet_cache [color ]=img 
    return _comet_cache [color ]or None 


class Meteor :
    def __init__ (self ):
        self .x =random .randint (0 ,WIDTH +400 )-200 
        self .y =random .randint (-300 ,-50 )
        angle =random .uniform (math .pi *0.35 ,math .pi *0.65 )
        speed =random .uniform (4 ,8 )
        self .vx =math .cos (angle )*speed 
        self .vy =math .sin (angle )*speed 
        self .length =random .randint (30 ,80 )
        self .size =random .randint (1 ,3 )
        self .life =1 
        self ._cool =0 

    def update (self ,dt =1.0 ):
        self ._cool =max (0 ,self ._cool -dt )
        if self ._cool <=0 and pygame .mouse .get_pressed ()[0 ]:
            mx ,my =pygame .mouse .get_pos ()
            if (self .x -mx )**2 +(self .y -my )**2 <45 **2 :
                self .vx *=-1.1 
                self .vy *=-1.1 
                self .vx +=random .uniform (-0.6 ,0.6 )
                self .vy +=random .uniform (-0.6 ,0.6 )
                self ._cool =25 
        self .x +=self .vx *dt 
        self .y +=self .vy *dt 

        if (self .x <-1000 or self .x >WIDTH +1000 or 
        self .y <-1000 or self .y >HEIGHT +1000 ):
            self .life =0 

    def draw (self ,surf ):
        d =math .hypot (self .vx ,self .vy )
        if d <0.01 :
            return 
        img =_meteor_image ()
        if img is not None :
            w =int (self .length +self .size *8 )
            h =max (8 ,int (self .size *7 ))
            s =pygame .transform .rotate (pygame .transform .smoothscale (img ,(w ,h )),
            -math .degrees (math .atan2 (self .vy ,self .vx )))
            surf .blit (s ,s .get_rect (center =(int (self .x ),int (self .y ))))
            return 
        dx ,dy =self .vx /d ,self .vy /d 
        tx =self .x -dx *self .length 
        ty =self .y -dy *self .length 
        for i in range (6 ):
            t =i /6.0 
            hx =self .x +(tx -self .x )*t 
            hy =self .y +(ty -self .y )*t 
            alpha =int (180 *(1 -t ))
            r =max (1 ,int (self .size *(1 -t *0.7 )))
            s =pygame .Surface ((r *4 ,r *4 ),pygame .SRCALPHA )
            pygame .draw .circle (s ,(255 ,240 ,200 ,alpha ),(r *2 ,r *2 ),r )
            surf .blit (s ,(int (hx -r *2 ),int (hy -r *2 )))
        s =pygame .Surface ((self .size *6 ,self .size *6 ),pygame .SRCALPHA )
        pygame .draw .circle (s ,(255 ,255 ,255 ,255 ),
        (self .size *3 ,self .size *3 ),self .size )
        surf .blit (s ,(int (self .x -self .size *3 ),int (self .y -self .size *3 )))


meteors =[]


_meteor_timer =0 


_current_meteor_mode ="menu"


METEOR_RATE ={
"menu":(300 ,600 ),
"calm":(200 ,400 ),
"battle":(40 ,100 ),
}


def set_meteor_mode (mode ):
    global _current_meteor_mode 
    if mode in METEOR_RATE :
        _current_meteor_mode =mode 


class Comet :
    def __init__ (self ,x ,y ,vx ,vy ,color ,length =80 ,size =3 ):
        self .x =x 
        self .y =y 
        self .vx =vx 
        self .vy =vy 
        self .color =color 
        self .length =length 
        self .size =size 
        self .anim =0 

    def update (self ,dt =1.0 ):
        self .x +=self .vx *dt 
        self .y +=self .vy *dt 
        self .anim +=0.1 *dt 

    def draw (self ,surf ):
        x ,y =int (self .x ),int (self .y )
        img =_comet_image (self .color )
        if img is not None :
            w =int (self .length +self .size *10 )
            h =max (10 ,int (self .size *8 ))
            s =pygame .transform .rotate (pygame .transform .smoothscale (img ,(w ,h )),
            -math .degrees (math .atan2 (self .vy ,self .vx )))
            surf .blit (s ,s .get_rect (center =(x ,y )))
            return 
        dx ,dy =-self .vx ,-self .vy 
        d =math .hypot (dx ,dy )
        if d <0.01 :
            return 
        dx ,dy =dx /d ,dy /d 
        tx =x +dx *self .length 
        ty =y +dy *self .length 

        for i in range (9 ,-1 ,-1 ):
            t =i /10.0 
            hx =x +(tx -x )*t 
            hy =y +(ty -y )*t 
            a =int (200 *(1 -t ))
            r =int (self .color [0 ]*(1 -t )+255 *t )
            g =int (self .color [1 ]*(1 -t )+255 *t )
            b =int (self .color [2 ]*(1 -t )+200 *t )
            size =max (1 ,int (self .size *(1 -t )))
            trail_surf =pygame .Surface ((size *4 ,size *4 ),pygame .SRCALPHA )
            pygame .draw .circle (trail_surf ,(r ,g ,b ,a ),
            (size *2 ,size *2 ),size )
            surf .blit (trail_surf ,(int (hx -size *2 ),int (hy -size *2 )))

        core_surf =pygame .Surface ((self .size *6 ,self .size *6 ),pygame .SRCALPHA )
        pygame .draw .circle (core_surf ,(255 ,255 ,255 ,255 ),
        (self .size *3 ,self .size *3 ),self .size )
        pygame .draw .circle (core_surf ,(*self .color ,150 ),
        (self .size *3 ,self .size *3 ),self .size *2 )
        surf .blit (core_surf ,(x -self .size *3 ,y -self .size *3 ))


comets =[]


def spawn_comet ():
    side =random .randint (0 ,3 )
    speed =random .uniform (4 ,9 )
    if side ==0 :
        x =random .randint (0 ,WIDTH )
        y =-150 
        angle =random .uniform (math .pi *0.3 ,math .pi *0.7 )
    elif side ==1 :
        x =WIDTH +150 
        y =random .randint (0 ,HEIGHT //2 )
        angle =random .uniform (math .pi *0.8 ,math .pi *1.2 )
    elif side ==2 :
        x =-150 
        y =random .randint (0 ,HEIGHT //2 )
        angle =random .uniform (-math .pi *0.2 ,math .pi *0.2 )
    else :
        x =random .randint (0 ,WIDTH )
        y =HEIGHT +150 
        angle =random .uniform (math .pi *1.3 ,math .pi *1.7 )
    vx =math .cos (angle )*speed 
    vy =math .sin (angle )*speed 
    colors =[(255 ,200 ,100 ),(200 ,220 ,255 ),(255 ,150 ,200 ),
    (150 ,255 ,200 ),(255 ,220 ,150 )]
    color =random .choice (colors )
    comets .append (Comet (x ,y ,vx ,vy ,color ,
    length =random .randint (60 ,120 ),
    size =random .randint (2 ,4 )))


def update_comets (dt =1.0 ):
    for c in comets [:]:
        c .update (dt )
        if (c .x <-1000 or c .x >WIDTH +1000 or 
        c .y <-1000 or c .y >HEIGHT +1000 ):
            comets .remove (c )


def draw_comets ():
    for c in comets :
        c .draw (settings.screen )
