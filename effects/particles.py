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
from settings import WHITE


class Shard :
    def __init__ (self ,x ,y ,color ,size =5 ,speed =6 ):
        self .x =x 
        self .y =y 
        angle =random .uniform (0 ,math .tau )
        spd =random .uniform (speed *0.5 ,speed )
        self .vx =math .cos (angle )*spd 
        self .vy =math .sin (angle )*spd 
        self .color =color 
        self .size =size 
        self .life =40 
        self .rot =random .uniform (0 ,math .tau )
        self .rot_speed =random .uniform (-0.3 ,0.3 )
        self .poly =self ._make_poly ()

    def _make_poly (self ):
        pts =[]
        n =random .randint (3 ,5 )
        for i in range (n ):
            a =(math .tau /n )*i +random .uniform (-0.3 ,0.3 )
            r =self .size *random .uniform (0.6 ,1.2 )
            pts .append ((math .cos (a )*r ,math .sin (a )*r ))
        return pts 

    def update (self ,dt =1.0 ):
        self .x +=self .vx *dt 
        self .y +=self .vy *dt 
        self .vy +=0.15 *dt 
        self .vx *=0.98 **dt 
        self .vy *=0.98 **dt 
        self .rot +=self .rot_speed *dt 
        self .life -=1 *dt 

    def draw (self ,surf ):
        if self .life <=0 :
            return 
        size =max (6 ,int (self .size *3 ))
        icon =load_image ("textures/spark",(size ,size ))
        if icon is not None :
            tinted =icon .copy ()
            tinted .fill ((*self .color ,255 ),special_flags =pygame .BLEND_RGBA_MULT )
            surf .blit (tinted ,(int (self .x -size //2 ),int (self .y -size //2 )))
            return 
        pts =[]
        cos_r =math .cos (self .rot )
        sin_r =math .sin (self .rot )
        for px ,py in self .poly :
            rx =px *cos_r -py *sin_r 
            ry =px *sin_r +py *cos_r 
            pts .append ((int (self .x +rx ),int (self .y +ry )))
        if len (pts )>=3 :
            pygame .draw .polygon (surf ,self .color ,pts )
            pygame .draw .polygon (surf ,WHITE ,pts ,1 )


class EngineParticle :
    def __init__ (self ,x ,y ,color ):
        self .x =x +random .uniform (-4 ,4 )
        self .y =y +random .uniform (-2 ,2 )
        self .vx =random .uniform (-0.4 ,0.4 )
        self .vy =random .uniform (1.5 ,3.0 )
        self .color =color 
        self .size =random .uniform (2 ,4 )
        self .life =30 
        self .max_life =30 

    def update (self ,dt =1.0 ):
        self .x +=self .vx *dt 
        self .y +=self .vy *dt 
        self .size +=0.08 *dt 
        self .life -=1 *dt 

    def draw (self ,surf ):
        if self .life <=0 :
            return 
        ratio =self .life /self .max_life 
        alpha =int (160 *ratio )
        r =max (1 ,int (self .size ))
        s =pygame .Surface ((r *4 ,r *4 ),pygame .SRCALPHA )
        pygame .draw .circle (s ,(*self .color ,alpha ),(r *2 ,r *2 ),r )
        surf .blit (s ,(int (self .x -r *2 ),int (self .y -r *2 )))


class DustParticle :
    def __init__ (self ,x ,y ,color ):
        angle =random .uniform (0 ,math .tau )
        spd =random .uniform (0.5 ,2.5 )
        self .x =x 
        self .y =y 
        self .vx =math .cos (angle )*spd 
        self .vy =math .sin (angle )*spd 
        self .color =color 
        self .size =random .uniform (8 ,16 )
        self .life =50 
        self .max_life =50 

    def update (self ,dt =1.0 ):
        self .x +=self .vx *dt 
        self .y +=self .vy *dt 
        self .vx *=0.96 **dt 
        self .vy *=0.96 **dt 
        self .size +=0.35 *dt 
        self .life -=1 *dt 

    def draw (self ,surf ):
        if self .life <=0 :
            return 
        ratio =self .life /self .max_life 
        alpha =int (150 *ratio )
        r =max (4 ,int (self .size *1.6 ))
        icon =load_image ("textures/smoke",(r *2 ,r *2 ))
        if icon is not None :
            tinted =icon .copy ()
            tinted .fill ((*self .color ,255 ),special_flags =pygame .BLEND_RGBA_MULT )
            tinted .set_alpha (alpha )
            surf .blit (tinted ,(int (self .x -r ),int (self .y -r )))
            return 
        s =pygame .Surface ((r *2 ,r *2 ),pygame .SRCALPHA )
        pygame .draw .circle (s ,(*self .color ,alpha ),(r ,r ),r )
        surf .blit (s ,(int (self .x -r ),int (self .y -r )))


shards =[]


engine_particles =[]


dust_particles =[]


def spawn_shards (x ,y ,color ,count =12 ,size =5 ):
    if not _fx_on ():
        return 
    count =max (1 ,int (count *settings .particle_scale ()))
    for _ in range (count ):
        shards .append (Shard (x ,y ,color ,size =size ))


def _fx_on ():
    try :
        import extras .prefs as _p 
        return bool (_p .get ("particles"))
    except Exception :
        return True 


def spawn_dust (x ,y ,color ,count =8 ):
    if not _fx_on ():
        return 
    count =max (1 ,int (count *settings .particle_scale ()))
    for _ in range (count ):
        dust_particles .append (DustParticle (x ,y ,color ))


def spawn_engine_trail (x ,y ,color ,count =1 ):
    if not _fx_on ():
        return 
    count =max (1 ,int (count *settings .particle_scale ()))
    for _ in range (count ):
        engine_particles .append (EngineParticle (x ,y ,color ))


def update_all_fx (dt =1.0 ):
    try :
        import extras .prefs as _p 
        if not _p .get ("particles"):
            return 
    except Exception :
        pass 
    from effects.meteors import METEOR_RATE
    from effects.meteors import Meteor
    from effects.meteors import _current_meteor_mode
    from effects.meteors import _meteor_timer
    from effects.meteors import meteors
    global _meteor_timer 

    for s in shards [:]:
        s .update (dt )
        if s .life <=0 :
            shards .remove (s )

    for p in engine_particles [:]:
        p .update (dt )
        if p .life <=0 :
            engine_particles .remove (p )

    for p in dust_particles [:]:
        p .update (dt )
        if p .life <=0 :
            dust_particles .remove (p )

    for m in meteors [:]:
        m .update (dt )
        if m .life <=0 :
            meteors .remove (m )

    lo ,hi =METEOR_RATE .get (_current_meteor_mode ,METEOR_RATE ["menu"])
    _meteor_timer +=dt 
    if _meteor_timer >random .uniform (lo ,hi ):
        _meteor_timer =0 
        count =1 
        if _current_meteor_mode =="battle"and random .random ()<0.3 :
            count =2 
        for _ in range (count ):
            meteors .append (Meteor ())


def draw_all_fx (target_screen ,layer ="back"):
    try :
        import extras .prefs as _p 
        if not _p .get ("particles"):
            return 
    except Exception :
        pass 
    from effects.meteors import meteors
    if layer =="back":
        for m in meteors :
            m .draw (target_screen )
    else :
        for p in dust_particles :
            p .draw (target_screen )
        for p in engine_particles :
            p .draw (target_screen )
        for s in shards :
            s .draw (target_screen )
