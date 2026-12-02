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


class StarField :
    def __init__ (self ):
        self .stars =[]
        for _ in range (100 ):
            self .stars .append ({
            "x":random .randint (0 ,WIDTH ),
            "y":random .randint (0 ,HEIGHT ),
            "size":random .randint (1 ,2 ),
            "speed":random .uniform (0.2 ,1.0 )
            })

    def update (self ,dt =1.0 ):
        for star in self .stars :
            star ["y"]+=star ["speed"]*dt 
            if star ["y"]>HEIGHT :
                star ["y"]=0 
                star ["x"]=random .randint (0 ,WIDTH )

    def draw (self ):
        background =load_image ("textures/background",(WIDTH ,HEIGHT ))
        if background is not None :
            settings.screen .blit (background ,(0 ,0 ))
        for star in self .stars :
            pygame .draw .circle (settings.screen ,(200 ,200 ,255 ),(int (star ["x"]),int (star ["y"])),star ["size"])


star_field =StarField ()
