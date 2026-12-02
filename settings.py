import math
import random
import os
import sys
import copy
import json
import time
import datetime

import array

import pygame

try:
    from pypresence import Presence
    PYPRESENCE_AVAILABLE = True
except ImportError:
    PYPRESENCE_AVAILABLE = False



pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=1024)
pygame.display.init()


info =pygame .display .Info ()


WIDTH ,HEIGHT =info .current_w ,info .current_h 


WIDTH ,HEIGHT =info .current_w ,info .current_h 


FULLSCREEN =True 


screen =None 
try:
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
except pygame.error:
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

if getattr(sys, 'frozen', False):
    ASSET_DIR = os.path.join(os.path.dirname(sys.executable), 'assets')
else:
    ASSET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')

ICON_PATH = os.path.join(ASSET_DIR, 'icon.png')

try:
    pygame.display.set_icon(pygame.image.load(ICON_PATH))
except (pygame.error, OSError):
    pass

_image_cache = {}

_IMAGE_EXTS = ('.png', '.jpg', '.jpeg', '.bmp')


def asset_path (*parts ):
    return os .path .join (ASSET_DIR ,*parts )


def load_image (name ,scale =None ):
    key =(name ,scale )
    if key in _image_cache :
        return _image_cache [key ]
    base =asset_path (name )
    path =None 
    for ext in _IMAGE_EXTS :
        candidate =base if base .lower ().endswith (ext )else base +ext 
        if os .path .exists (candidate ):
            path =candidate 
            break 
    if path is None :
        _image_cache [key ]=None 
        return None 
    try :
        image =pygame .image .load (path ).convert_alpha ()
        if scale is not None :
            image =pygame .transform .smoothscale (image ,scale )
    except (pygame .error ,OSError ,ValueError ):
        _image_cache [key ]=None 
        return None 
    _image_cache [key ]=image 
    return image 


def preload_assets ():
    for rel ,size in (
    ("ui/logo.png",None ),
    ("textures/background.png",(WIDTH ,HEIGHT )),
    ("textures/nebula.png",(WIDTH ,HEIGHT )),
    ("textures/spark.png",None ),
    ("textures/smoke.png",None ),
    ("textures/ring.png",None ),
    ("sprites/pickups/coin.png",None ),
    ("sprites/pickups/crystal.png",None ),
    ("sprites/pickups/magnet.png",None ),
    ("sprites/pickups/shield.png",None ),
    ("sprites/pickups/powerup.png",None ),
    ("sprites/weapons/0_bullet.png",None ),
    ("sprites/weapons/1_plasma.png",None ),
    ("sprites/weapons/2_rocket.png",None ),
    ("sprites/weapons/3_shotgun.png",None ),
    ("sprites/weapons/4_laser.png",None ),
    ):
        load_image (rel ,size )


clock =pygame .time .Clock ()


def detect_refresh_rate ():
    rates =[]
    try :
        info =pygame .display .Info ()
        rate =getattr (info ,"refresh_rate",0 )
        if rate :
            rates .append (int (rate ))
    except pygame .error :
        pass 
    try :
        for entry in pygame .display .get_desktop_refresh_rates ()or []:
            if len (entry )>=3 and entry [2 ]:
                rates .append (int (entry [2 ]))
    except (pygame .error ,AttributeError ,IndexError ,TypeError ):
        pass 
    return max (rates )if rates else 60 


def refresh_display_rate ():
    global REFRESH_RATE 
    rate =detect_refresh_rate ()
    if rate :
        REFRESH_RATE =rate 
    return REFRESH_RATE 


VSYNC_ENABLED =False 


REFRESH_RATE =detect_refresh_rate ()


def set_vsync (enabled ):
    global VSYNC_ENABLED ,screen ,WIDTH ,HEIGHT 
    VSYNC_ENABLED =bool (enabled )
    flags =pygame .FULLSCREEN if FULLSCREEN else 0 
    try :
        screen =pygame .display .set_mode (
        (WIDTH ,HEIGHT ),flags ,vsync =1 if VSYNC_ENABLED else 0 
        )
    except pygame .error :
        VSYNC_ENABLED =False 
    refresh_display_rate ()


font =pygame .font .Font (None ,28 )


big_font =pygame .font .Font (None ,40 )


small_font =pygame .font .Font (None ,20 )


huge_font =pygame .font .Font (None ,56 )


_shot_prev =False 


_shot_toast ="" 


_shot_toast_until =0 


def take_screenshot ():
    global _shot_toast ,_shot_toast_until 
    from data_manager import SCREENSHOTS_DIR 
    stamp =datetime .datetime .now ().strftime ("%Y-%m-%d_%H-%M-%S")
    path =os .path .join (SCREENSHOTS_DIR ,stamp +".png")
    try :
        os .makedirs (SCREENSHOTS_DIR ,exist_ok =True )
        pygame .image .save (screen ,path )
    except (pygame .error ,OSError ):
        return None 
    try :
        from data_manager import load_data 
        from localization import get_text 
        label =get_text ("screenshot_saved",load_data ().get ("language","ru"))
    except Exception :
        label ="Screenshot saved"
    _shot_toast =f"{label }: {os .path .basename (path )}"
    _shot_toast_until =pygame .time .get_ticks ()+2500 
    return path 


def _draw_shot_toast ():
    global _shot_toast 
    if not _shot_toast :
        return 
    if pygame .time .get_ticks ()>_shot_toast_until :
        _shot_toast =""
        return 
    text =small_font .render (_shot_toast ,True ,(255 ,255 ,255 ))
    rect =text .get_rect (bottomright =(screen .get_width ()-24 ,screen .get_height ()-24 ))
    box =rect .inflate (20 ,20 )
    overlay =pygame .Surface (box .size ,pygame .SRCALPHA )
    overlay .fill ((0 ,0 ,0 ,190 ))
    screen .blit (overlay ,box .topleft )
    screen .blit (text ,rect )


def flip ():
    global _shot_prev 
    pressed =pygame .key .get_pressed ()[pygame .K_F2 ]
    if pressed and not _shot_prev :
        take_screenshot ()
    _shot_prev =pressed 
    _draw_shot_toast ()
    retry_discord_rpc ()
    pygame .display .flip ()


COLOR_THEMES ={
"orange":{"main":(255 ,80 ,0 ),"light":(255 ,120 ,40 ),"dark":(200 ,100 ,40 ),"dim":(150 ,60 ,20 )},
"blue":{"main":(0 ,150 ,255 ),"light":(50 ,180 ,255 ),"dark":(0 ,100 ,200 ),"dim":(0 ,60 ,150 )},
"green":{"main":(0 ,255 ,100 ),"light":(50 ,255 ,150 ),"dark":(0 ,200 ,80 ),"dim":(0 ,150 ,60 )},
"red":{"main":(255 ,50 ,50 ),"light":(255 ,100 ,100 ),"dark":(200 ,30 ,30 ),"dim":(150 ,20 ,20 )},
"purple":{"main":(180 ,50 ,255 ),"light":(200 ,100 ,255 ),"dark":(140 ,30 ,200 ),"dim":(100 ,20 ,150 )},
"cyan":{"main":(0 ,220 ,240 ),"light":(80 ,240 ,255 ),"dark":(0 ,160 ,180 ),"dim":(0 ,110 ,130 )},
"pink":{"main":(255 ,60 ,180 ),"light":(255 ,120 ,210 ),"dark":(200 ,30 ,140 ),"dim":(150 ,20 ,100 )},
"gold":{"main":(255 ,200 ,0 ),"light":(255 ,225 ,80 ),"dark":(200 ,150 ,0 ),"dim":(150 ,110 ,0 )},
"lime":{"main":(150 ,255 ,0 ),"light":(190 ,255 ,80 ),"dark":(110 ,200 ,0 ),"dim":(80 ,150 ,0 )},
"teal":{"main":(0 ,200 ,160 ),"light":(60 ,230 ,190 ),"dark":(0 ,150 ,120 ),"dim":(0 ,110 ,90 )}
}


BLACK =(8 ,8 ,16 )


WHITE =(240 ,240 ,255 )


BLAZAR_ORANGE =(255 ,80 ,0 )


BLAZAR_YELLOW =(255 ,200 ,50 )


NEON_BLUE =(0 ,200 ,255 )


NEON_GREEN =(0 ,255 ,200 )


NEON_RED =(255 ,0 ,50 )


NEON_PURPLE =(180 ,0 ,255 )


NEON_PINK =(255 ,0 ,128 )


NEON_YELLOW =(255 ,255 ,100 )


GOLD =(255 ,215 ,0 )


GRAY =(60 ,60 ,80 )


DARK_GRAY =(40 ,40 ,50 )


ORANGE_DARK =(200 ,100 ,40 )


ORANGE_LIGHT =(255 ,120 ,40 )


ORANGE_DIM =(150 ,60 ,20 )


def get_theme_color (color_name ,key ="main"):
    theme =COLOR_THEMES .get (color_name ,COLOR_THEMES ["orange"])
    return theme .get (key ,(255 ,80 ,0 ))


current_theme_name ="orange"


def set_theme (theme_name ):
    global current_theme_name 
    if theme_name in COLOR_THEMES :
        current_theme_name =theme_name 


def get_main_color ():
    return get_theme_color (current_theme_name ,"main")


def get_dark_color ():
    return get_theme_color (current_theme_name ,"dark")


def particle_scale ():
    from data_manager import load_data 
    quality =load_data ().get ("particle_quality","medium")
    return {"low":0.5 ,"medium":1.0 ,"high":1.6 }.get (quality ,1.0 )


DISCORD_CLIENT_ID ="1550183035595653120"


rpc =None 


rpc_start_time =int (time .time ())


_rpc_next_try =0.0 


_RPC_RETRY_SECONDS =15.0 


def init_discord_rpc ():
    global rpc ,_rpc_next_try 
    _rpc_next_try =time .time ()+_RPC_RETRY_SECONDS 
    if not PYPRESENCE_AVAILABLE :
        return 
    try :
        rpc =Presence (DISCORD_CLIENT_ID )
        rpc .connect ()
        rpc .update (details ="Играет в BLAZAR",state ="В главном меню",start =rpc_start_time ,large_image ="blazar_logo",large_text ="BLAZAR")
    except Exception :
        rpc =None 


def retry_discord_rpc ():
    if rpc is not None or not PYPRESENCE_AVAILABLE :
        return 
    if time .time ()<_rpc_next_try :
        return 
    init_discord_rpc ()


def update_discord (state_text ="В игре"):
    global rpc ,_rpc_next_try 
    retry_discord_rpc ()
    if rpc is None :
        return 
    try :
        rpc .update (details ="Играет в BLAZAR",state =state_text ,start =rpc_start_time ,large_image ="blazar_logo",large_text ="BLAZAR")
    except Exception :
        rpc =None 
        _rpc_next_try =time .time ()+_RPC_RETRY_SECONDS 



def close_discord_rpc ():
    global rpc 
    if rpc is not None :
        try :
            rpc .close ()
        except Exception :
            pass 
        rpc =None 


class MusicManager :
    def __init__ (self ):
        self .sfx_sounds ={}
        self .current_music =None 
        self .init_sounds ()

    def init_sounds (self ):
        try :
            self .sfx_sounds ["shoot"]=self .make_sweep (1200 ,400 ,0.08 ,0.4 ,"sine")
            self .sfx_sounds ["explosion"]=self .make_explosion (0.5 ,0.6 )
            self .sfx_sounds ["coin"]=self .make_double_tone (1318 ,1760 ,0.15 ,0.5 )
            self .sfx_sounds ["hit"]=self .make_sweep (300 ,100 ,0.15 ,0.6 ,"square")
            self .sfx_sounds ["powerup"]=self .make_arpeggio ([523 ,659 ,784 ,1046 ],0.06 ,0.5 )
            self .sfx_sounds ["achievement"]=self .make_arpeggio ([523 ,659 ,784 ,1046 ,1318 ],0.09 ,0.6 )
            self .sfx_sounds ["bomb"]=self .make_explosion (0.9 ,0.8 ,True )
            self .sfx_sounds ["shield"]=self .make_arpeggio ([392 ,523 ,659 ,784 ,1046 ],0.08 ,0.6 )
            self .sfx_sounds ["ui_click"]=self .make_sweep (900 ,600 ,0.06 ,0.45 ,"sine")
            self .sfx_sounds ["ui_hover"]=self .make_sweep (1500 ,1400 ,0.035 ,0.25 ,"sine")
        except Exception :
            pass 
        for name in ("shoot","explosion","coin","hit","powerup","achievement","bomb","shield","laser","ui_click","ui_hover"):
            path =asset_path ("sounds",name +".wav")
            if not os .path .exists (path ):
                continue 
            try :
                self .sfx_sounds [name ]=pygame .mixer .Sound (path )
            except pygame .error :
                pass 

    def make_sweep (self ,start_freq ,end_freq ,duration ,volume =0.5 ,waveform ="sine"):
        try :
            sample_rate =22050 
            num_samples =int (sample_rate *duration )
            wave =array .array ("h")
            phase =0.0 
            for i in range (num_samples ):
                progress =i /num_samples 
                freq =start_freq +(end_freq -start_freq )*progress 
                phase +=2 *math .pi *freq /sample_rate 
                if waveform =="sine":
                    val =math .sin (phase )
                elif waveform =="square":
                    val =1.0 if math .sin (phase )>0 else -1.0 
                else :
                    val =2 *(phase /(2 *math .pi )-math .floor (phase /(2 *math .pi )+0.5 ))
                env =math .exp (-3 *progress )
                val *=env *volume *16000 
                wave .append (int (max (-32767 ,min (32767 ,val ))))
            return pygame .mixer .Sound (buffer =wave .tobytes ())
        except Exception :
            return None 

    def make_double_tone (self ,freq1 ,freq2 ,duration ,volume =0.5 ):
        try :
            sample_rate =22050 
            half =duration /2 
            num_samples =int (sample_rate *duration )
            wave =array .array ("h")
            phase =0.0 
            for i in range (num_samples ):
                t =i /sample_rate 
                freq =freq1 if t <half else freq2 
                phase +=2 *math .pi *freq /sample_rate 
                val =math .sin (phase )
                env =1.0 -(i /num_samples )*0.6 
                val *=env *volume *14000 
                wave .append (int (max (-32767 ,min (32767 ,val ))))
            return pygame .mixer .Sound (buffer =wave .tobytes ())
        except Exception :
            return None 

    def make_arpeggio (self ,notes ,duration_per_note ,volume =0.5 ):
        try :
            sample_rate =22050 
            total_duration =duration_per_note *len (notes )
            num_samples =int (sample_rate *total_duration )
            wave =array .array ("h")
            phase =0.0 
            for i in range (num_samples ):
                t =i /sample_rate 
                note_idx =min (int (t /duration_per_note ),len (notes )-1 )
                freq =notes [note_idx ]
                phase +=2 *math .pi *freq /sample_rate 
                val =math .sin (phase )+0.3 *math .sin (phase *2 )
                progress =i /num_samples 
                env =1.0 if progress <0.7 else (1.0 -(progress -0.7 )/0.3 )
                val *=env *volume *11000 
                wave .append (int (max (-32767 ,min (32767 ,val ))))
            return pygame .mixer .Sound (buffer =wave .tobytes ())
        except Exception :
            return None 

    def make_explosion (self ,duration =0.5 ,volume =0.5 ,lowpass =False ):
        try :
            sample_rate =22050 
            num_samples =int (sample_rate *duration )
            wave =array .array ("h")
            prev =0.0 
            for i in range (num_samples ):
                progress =i /num_samples 
                noise =random .uniform (-1 ,1 )
                if lowpass :
                    noise =prev *0.85 +noise *0.15 
                    prev =noise 
                env =math .exp (-4 *progress )
                val =noise *env *volume *16000 
                wave .append (int (max (-32767 ,min (32767 ,val ))))
            return pygame .mixer .Sound (buffer =wave .tobytes ())
        except Exception :
            return None 

    def play_sfx (self ,sfx_name ):
        from data_manager import load_data
        try :
            data =load_data ()
            vol =data .get ("sfx_volume",70 )/100.0 
        except Exception :
            vol =0.7 
        if vol <=0 :
            return 
        sound =self .sfx_sounds .get (sfx_name )
        if sound :
            try :
                sound .set_volume (vol )
                sound .play ()
            except Exception :
                pass 

    def play_music (self ,name ,volume =None ):
        path =None 
        for ext in (".wav",".ogg",".mp3"):
            candidate =asset_path ("music",name +ext )
            if os .path .exists (candidate ):
                path =candidate 
                break 
        if path is None :
            return False 
        if self .current_music ==name :
            return True 
        if volume is None :
            from data_manager import load_data 
            try :
                volume =load_data ().get ("music_volume",50 )/100.0 
            except Exception :
                volume =0.5 
        if volume <=0 :
            self .stop_music ()
            return False 
        try :
            pygame .mixer .music .load (path )
            pygame .mixer .music .set_volume (max (0.0 ,min (1.0 ,volume )))
            pygame .mixer .music .play (-1 )
            self .current_music =name 
            return True 
        except pygame .error :
            self .current_music =None 
            return False 

    def set_music_volume (self ,volume ):
        try :
            pygame .mixer .music .set_volume (max (0.0 ,min (1.0 ,volume )))
        except pygame .error :
            pass 

    def stop_music (self ):
        try :
            pygame .mixer .music .stop ()
        except pygame .error :
            pass 
        self .current_music =None 


music_manager =MusicManager ()


_last_dt =1.0 


_last_tick_ms =None 


def frame_dt ():
    return _last_dt 


def tick_fps ():
    from data_manager import load_data
    global _last_dt ,_last_tick_ms 
    fps =load_data ().get ("fps_limit",60 )
    if VSYNC_ENABLED :
        fps =REFRESH_RATE 
    elif fps <0 or fps >260 :
        fps =260 
    clock .tick (fps )
    now =time .perf_counter ()*1000.0 
    if _last_tick_ms is None :
        _last_tick_ms =now 
    elapsed =now -_last_tick_ms 
    _last_tick_ms =now 
    if elapsed <=0 :
        elapsed =1000 /60 
    _last_dt =min (3.0 ,elapsed /(1000 /60 ))
    enforce_fullscreen (_last_dt )
    return _last_dt 


def toggle_fullscreen ():
    pass 


_fullscreen_watchdog_timer =0 


_fullscreen_target_w =None 


_fullscreen_target_h =None 


def enforce_fullscreen (dt =1.0 ):
    global _fullscreen_watchdog_timer ,screen ,WIDTH ,HEIGHT 
    global _fullscreen_target_w ,_fullscreen_target_h 

    if not FULLSCREEN :
        return 

    _fullscreen_watchdog_timer +=dt 
    if _fullscreen_watchdog_timer <20 :
        return 
    _fullscreen_watchdog_timer =0 

    try :
        if _fullscreen_target_w is None :
            info =pygame .display .Info ()
            _fullscreen_target_w =info .current_w 
            _fullscreen_target_h =info .current_h 

        cur_w ,cur_h =screen .get_width (),screen .get_height ()

        if cur_w !=_fullscreen_target_w or cur_h !=_fullscreen_target_h :
            screen =pygame .display .set_mode (
            (_fullscreen_target_w ,_fullscreen_target_h ),
            pygame .FULLSCREEN ,
            vsync =1 if VSYNC_ENABLED else 0 
            )
            WIDTH ,HEIGHT =screen .get_width (),screen .get_height ()
    except Exception :
        pass 
