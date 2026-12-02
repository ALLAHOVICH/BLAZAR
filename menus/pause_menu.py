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
from effects.meteors import set_meteor_mode
from effects.particles import draw_all_fx, update_all_fx
from effects.weather import star_field
from localization import get_text
from settings import BLACK, WHITE, WIDTH, font, frame_dt, get_theme_color, huge_font, screen, tick_fps
from ui.draw_utils import draw_centered


def pause_menu (lang ="en"):
    data =load_data ()
    main_color =get_theme_color (data .get ("color_theme","orange"),"main")
    paused =True 
    selected =0 
    options =[get_text ('resume',lang ),get_text ('main_menu',lang ),get_text ('exit',lang )]

    while paused :
        settings.screen .fill (BLACK )
        star_field .update (frame_dt ())
        star_field .draw ()
        set_meteor_mode ("menu")
        update_all_fx (frame_dt ())
        draw_all_fx (settings.screen ,"back")
        draw_centered (get_text ('pause',lang ),huge_font ,main_color ,150 )
        y =250 
        for i ,option in enumerate (options ):
            color =main_color if i ==selected else get_theme_color (data .get ("color_theme","orange"),"dark")
            draw_centered (option ,font ,color ,y )
            y +=50 
        flip ()
        tick_fps ()

        for e in pygame .event .get ():
            if e .type ==pygame .QUIT :
                pygame .quit ()
                sys .exit ()
            if e .type ==pygame .KEYDOWN :
                if e .key ==pygame .K_UP :
                    selected =(selected -1 )%len (options )
                elif e .key ==pygame .K_DOWN or e .key ==pygame .K_TAB :
                    selected =(selected +1 )%len (options )
                elif e .key ==pygame .K_RETURN :
                    if options [selected ]==get_text ('resume',lang ):
                        return "resume"
                    elif options [selected ]==get_text ('main_menu',lang ):
                        return "menu"
                    elif options [selected ]==get_text ('exit',lang ):
                        return "exit"
                elif e .key ==pygame .K_ESCAPE :
                    return "resume"
            if e .type ==pygame .MOUSEWHEEL :
                if e .y >0 :
                    selected =(selected -1 )%len (options )
                elif e .y <0 :
                    selected =(selected +1 )%len (options )
            if e .type ==pygame .MOUSEBUTTONDOWN and e .button ==1 :
                y =250 
                for i ,option in enumerate (options ):
                    text =font .render (option ,True ,WHITE )
                    rect =text .get_rect (center =(WIDTH //2 ,y ))
                    if rect .collidepoint (e .pos ):
                        if option ==get_text ('resume',lang ):
                            return "resume"
                        elif option ==get_text ('main_menu',lang ):
                            return "menu"
                        elif option ==get_text ('exit',lang ):
                            return "exit"
                    y +=50 
