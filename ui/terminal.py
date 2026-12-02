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
from data_manager import load_data, save_data
from game_data.achievements import ACHIEVEMENTS, ach_name
from game_data.skins import HUD_SKINS, SKINS, hud_skin_name, skin_name
from settings import COLOR_THEMES, HEIGHT, REFRESH_RATE, VSYNC_ENABLED, WIDTH, clock, frame_dt, set_theme


class Terminal :
    def __init__ (self ):
        self .active =False 
        self .input_text =""
        self .history =[]
        self .output =[]
        self .scroll_offset =0 
        self .commands ={
        "help":self .cmd_help ,"clear":self .cmd_clear ,
        "coins":self .cmd_coins ,"stats":self .cmd_stats ,
        "info":self .cmd_info ,"profile":self .cmd_profile ,
        "level":self .cmd_level ,"boss":self .cmd_boss ,
        "wingmen":self .cmd_wingmen ,"upgrades":self .cmd_upgrades ,
        "theme":self .cmd_theme ,"lang":self .cmd_lang ,
        "version":self .cmd_version ,"settings":self .cmd_settings ,
        "time":self .cmd_time ,"about":self .cmd_about ,
        "credits":self .cmd_credits ,"echo":self .cmd_echo ,
        "history":self .cmd_history ,"achievements":self .cmd_achievements ,
        "skins":self .cmd_skins ,
        "hud":self .cmd_hud ,"crystals":self .cmd_crystals ,
        "vsync":self .cmd_vsync ,"fps":self .cmd_fps ,
        "roll":self .cmd_roll ,"flip":self .cmd_flip ,
        "sum":self .cmd_sum ,"date":self .cmd_date ,
        "daily":self .cmd_daily ,"ship":self .cmd_ship ,
        "clicker":self .cmd_clicker ,
        "snake":self .cmd_snake ,
        "zvuk":self .cmd_zvuk ,
        "quit":self .cmd_quit ,"exit":self .cmd_quit 
        }
        self .font =pygame .font .Font (None ,24 )
        self .bg_color =(0 ,0 ,0 ,220 )
        self .text_color =(0 ,255 ,0 )
        self .input_color =(255 ,255 ,255 )
        self .prompt ="> "
        self .width =700 
        self .height =400 
        self .x =20 
        self .y =20 
        self .line_height =25 
        self .max_lines =12 
        self .cursor_blink =0 
        self .cursor_visible =True 
        self .dragging =False 
        self .drag_offset_x =0 
        self .drag_offset_y =0 
        self .clicker_active =False 
        try :
            from data_manager import load_data as _load_clicks 
            self .clicker_count =int (_load_clicks ().get ("clicker_clicks",0 ))
        except Exception :
            self .clicker_count =0 
        self .clicker_rect =None 
        self .start_time =pygame .time .get_ticks ()
        self .output .append ("BLAZAR Terminal v2.0")
        self .output .append ("Type 'help' for commands")
        self .output .append ("")

    def toggle (self ):
        self .active =not self .active 
        if self .active :
            self .cursor_blink =0 
            self .scroll_offset =0 

    def handle_key (self ,event ):
        if not self .active :
            return 
        if event .key ==pygame .K_RETURN :
            if self .input_text :
                self .execute_command (self .input_text )
                self .input_text =""
        elif event .key ==pygame .K_BACKSPACE :
            self .input_text =self .input_text [:-1 ]
        elif event .key ==pygame .K_ESCAPE :
            self .active =False 
        elif event .key ==pygame .K_PAGEUP :
            self .scroll_offset =min (self .scroll_offset +3 ,max (0 ,len (self .output )-self .max_lines ))
        elif event .key ==pygame .K_PAGEDOWN :
            self .scroll_offset =max (0 ,self .scroll_offset -3 )
        elif event .key ==pygame .K_UP :
            if self .history :
                if not hasattr (self ,'history_index'):
                    self .history_index =len (self .history )
                self .history_index =max (0 ,self .history_index -1 )
                self .input_text =self .history [self .history_index ]
        elif event .key ==pygame .K_DOWN :
            if self .history and hasattr (self ,'history_index'):
                self .history_index =min (len (self .history ),self .history_index +1 )
                if self .history_index >=len (self .history ):
                    self .input_text =""
                else :
                    self .input_text =self .history [self .history_index ]
        else :
            if event .unicode and event .unicode .isprintable ():
                self .input_text +=event .unicode 

    def handle_mouse (self ,event ):
        if not self .active :
            return False 
        if self .clicker_active and event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 :
            if self .clicker_rect is not None and self .clicker_rect .collidepoint (event .pos ):
                self .clicker_count +=1 
                try :
                    from data_manager import load_data as _ld ,save_data as _sd 
                    _d =_ld ()
                    _d ["clicker_clicks"]=self .clicker_count 
                    _sd (_d )
                except Exception :
                    pass 
                try :
                    from extras import secret_achievements as _secret
                    _secret .check_clicker (self .clicker_count )
                except Exception :
                    pass 
                settings .music_manager .play_sfx ("ui_click")
                return True 
        title_rect =pygame .Rect (self .x ,self .y ,self .width ,30 )
        if event .type ==pygame .MOUSEBUTTONDOWN and event .button ==1 :
            if title_rect .collidepoint (event .pos ):
                self .dragging =True 
                self .drag_offset_x =event .pos [0 ]-self .x 
                self .drag_offset_y =event .pos [1 ]-self .y 
                return True 
        elif event .type ==pygame .MOUSEBUTTONUP and event .button ==1 :
            if self .dragging :
                self .dragging =False 
                return True 
        elif event .type ==pygame .MOUSEMOTION :
            if self .dragging :
                self .x =event .pos [0 ]-self .drag_offset_x 
                self .y =event .pos [1 ]-self .drag_offset_y 
                self .x =max (0 ,min (self .x ,WIDTH -self .width ))
                self .y =max (0 ,min (self .y ,HEIGHT -self .height ))
                return True 
        elif event .type ==pygame .MOUSEWHEEL :
            if pygame .Rect (self .x ,self .y ,self .width ,self .height ).collidepoint (pygame .mouse .get_pos ()):
                self .scroll_offset -=event .y *2 
                self .scroll_offset =max (0 ,min (self .scroll_offset ,max (0 ,len (self .output )-self .max_lines )))
                return True 
        return False 

    def execute_command (self ,cmd ):
        self .history .append (cmd )
        self .history_index =len (self .history )
        parts =cmd .strip ().split ()
        if not parts :
            return 
        command =parts [0 ].lower ()
        args =parts [1 :]if len (parts )>1 else []
        self .output .append (f"{self .prompt }{cmd }")
        if command in self .commands :
            try :
                self .commands [command ](args )
            except Exception as e :
                self .output .append (f"Error: {str (e )}")
        else :
            self .output .append (f"Unknown command: {command }. Type 'help'.")
        self .scroll_offset =0 

    def cmd_help (self ,args ):
        self .output .append ("=== COMMANDS ===")
        self .output .append ("help, clear, version, about, credits")
        self .output .append ("time, date, history, echo, quit")
        self .output .append ("coins, crystals, stats, profile, level")
        self .output .append ("boss, wingmen, upgrades, daily")
        self .output .append ("theme [name], lang [en|ru], settings, info")
        self .output .append ("hud [id], skins, ship, achievements")
        self .output .append ("vsync, fps, roll [max], flip, sum a b")
        self .output .append ("clicker")
        self .output .append ("snake")

    def cmd_clear (self ,args ):
        self .output =[]
        self .scroll_offset =0 
        self .output .append ("Terminal cleared.")

    def cmd_coins (self ,args ):
        data =load_data ()
        if data ["coins"]==-1 :
            self .output .append ("Coins: INFINITE")
        else :
            self .output .append (f"Coins: {data ['coins']}")

    def cmd_stats (self ,args ):
        data =load_data ()
        self .output .append ("=== STATISTICS ===")
        self .output .append (f"  Damage: {data ['damage']}")
        self .output .append (f"  Max HP: {data ['max_hp']}")
        self .output .append (f"  Total kills: {data .get ('total_kills',0 )}")
        self .output .append (f"  Bosses: {data .get ('total_boss_kills',0 )}")
        self .output .append (f"  Coins earned: {data .get ('total_coins_earned',0 )}")

    def cmd_info (self ,args ):
        self .output .append ("BLAZAR - space shooter")

    def cmd_profile (self ,args ):
        data =load_data ()
        self .output .append ("=== PROFILE ===")
        self .output .append (f"  Nick: {data .get ('nickname','You')}")
        self .output .append (f"  Lang: {data .get ('language','en')}")
        self .output .append (f"  Skin: {data .get ('ship_skin','default')}")

    def cmd_level (self ,args ):
        data =load_data ()
        self .output .append (f"Campaign: {data .get ('campaign_level',1 )}/500")

    def cmd_boss (self ,args ):
        data =load_data ()
        self .output .append (f"Boss wins: {data .get ('boss_wins',0 )}")

    def cmd_wingmen (self ,args ):
        data =load_data ()
        self .output .append (f"Wingmen: {data .get ('wingmen',0 )}/2")
        self .output .append (f"  Damage lvl: {data .get ('wingman_damage_lvl',1 )}")
        self .output .append (f"  Speed lvl: {data .get ('wingman_speed_lvl',1 )}")

    def cmd_upgrades (self ,args ):
        data =load_data ()
        self .output .append ("=== UPGRADES ===")
        self .output .append (f"  Damage: LVL {data ['damage_lvl']}")
        self .output .append (f"  Fire: LVL {data ['fire_lvl']}")
        self .output .append (f"  Speed: LVL {data ['speed_lvl']}")
        self .output .append (f"  HP: LVL {data ['hp_lvl']}")
        self .output .append (f"  Bullets: LVL {data ['bullet_lvl']}")
        self .output .append (f"  Crit: LVL {data .get ('crit_lvl',1 )}")
        self .output .append (f"  Shield: LVL {data .get ('shield_lvl',1 )}")

    def cmd_theme (self ,args ):
        data =load_data ()
        if args :
            name =args [0 ].lower ()
            if name in COLOR_THEMES :
                data ["color_theme"]=name 
                save_data (data )
                set_theme (name )
                self .output .append (f"Theme set: {name }")
            else :
                self .output .append (f"Unknown theme. Available: {', '.join (COLOR_THEMES )}")
            return 
        self .output .append (f"Theme: {data .get ('color_theme','orange')}")
        self .output .append (f"  Available: {', '.join (COLOR_THEMES )}")

    def cmd_lang (self ,args ):
        data =load_data ()
        if args :
            code =args [0 ].lower ()
            if code in ("ru","en"):
                data ["language"]=code 
                save_data (data )
                self .output .append (f"Language set: {code }")
            else :
                self .output .append ("Usage: lang <en|ru>")
            return 
        self .output .append (f"Lang: {data .get ('language','en')}")

    def cmd_version (self ,args ):
        self .output .append ("BLAZAR v4.1")

    def cmd_settings (self ,args ):
        data =load_data ()
        self .output .append ("=== SETTINGS ===")
        self .output .append (f"  Music: {data .get ('music_volume',50 )}%")
        self .output .append (f"  SFX: {data .get ('sfx_volume',70 )}%")
        self .output .append (f"  FPS: {data .get ('fps_limit',60 )}")

    def cmd_time (self ,args ):
        elapsed =(pygame .time .get_ticks ()-self .start_time )//1000 
        self .output .append (f"Session: {elapsed //60 }m {elapsed %60 }s")

    def cmd_about (self ,args ):
        self .output .append ("BLAZAR - neon space shooter")

    def cmd_credits (self ,args ):
        self .output .append ("Dev: Crismon | Engine: Pygame")

    def cmd_echo (self ,args ):
        if args :
            self .output .append ("  "+" ".join (args ))

    def cmd_history (self ,args ):
        for i ,cmd in enumerate (self .history [-10 :],1 ):
            self .output .append (f"  {i }. {cmd }")

    def cmd_achievements (self ,args ):
        data =load_data ()
        lang =data .get ("language","en")
        earned =data .get ("achievements",[])
        self .output .append (f"=== {len (earned )}/{len (ACHIEVEMENTS )} ===")
        for ach_id in ACHIEVEMENTS :
            if ach_id in earned :
                self .output .append (f"  [X] {ach_name (ach_id ,lang )}")
            else :
                self .output .append (f"  [ ] {ach_name (ach_id ,lang )}")

    def cmd_skins (self ,args ):
        data =load_data ()
        lang =data .get ("language","en")
        owned =data .get ("skins_owned",["default"])
        current =data .get ("ship_skin","default")
        self .output .append (f"=== SKINS: {len (owned )}/{len (SKINS )} ===")
        for skin_id ,skin in SKINS .items ():
            mark ="[X]"if skin_id in owned else "[ ]"
            cur =" <- current"if skin_id ==current else ""
            self .output .append (f"  {mark } {skin_name (skin_id ,lang )} ({skin ['price']}c){cur }")

    def cmd_hud (self ,args ):
        data =load_data ()
        lang =data .get ("language","en")
        owned =data .get ("hud_skins_owned",["default"])
        current =data .get ("hud_skin","default")
        if args :
            sid =args [0 ].lower ()
            if sid not in HUD_SKINS :
                self .output .append ("Unknown HUD skin. Type 'hud' to list.")
                return 
            if sid not in owned :
                self .output .append ("Skin not owned. Buy it in the shop (HUD SKINS tab).")
                return 
            data ["hud_skin"]=sid 
            save_data (data )
            self .output .append (f"HUD skin set: {hud_skin_name (sid ,lang )}")
            return 
        self .output .append (f"HUD skin: {hud_skin_name (current ,lang )}")
        for sid ,skin in HUD_SKINS .items ():
            mark ="[X]"if sid in owned else "[ ]"
            cur =" <- current"if sid ==current else ""
            self .output .append (f"  {mark } {sid } - {hud_skin_name (sid ,lang )} ({skin ['price']}c){cur }")

    def cmd_crystals (self ,args ):
        data =load_data ()
        self .output .append (f"Crystals: {data .get ('crystals',0 )}")

    def cmd_vsync (self ,args ):
        self .output .append (f"V-Sync: {'ON'if settings.VSYNC_ENABLED else 'OFF'}")
        self .output .append (f"  Refresh rate: {settings.REFRESH_RATE } Hz")
        self .output .append (f"  FPS limit: {load_data ().get ('fps_limit',60 )}")

    def cmd_fps (self ,args ):
        self .output .append (f"FPS now: {int (clock .get_fps ())}")
        self .output .append (f"  Limit: {load_data ().get ('fps_limit',60 )}")

    def cmd_roll (self ,args ):
        try :
            top =int (args [0 ])if args else 100 
        except ValueError :
            self .output .append ("Usage: roll <max>")
            return 
        top =max (2 ,min (1000000 ,top ))
        self .output .append (f"d{top }: {random .randint (1 ,top )}")

    def cmd_flip (self ,args ):
        self .output .append ("Heads"if random .random ()<0.5 else "Tails")

    def cmd_sum (self ,args ):
        try :
            total =sum (int (a )for a in args )
        except ValueError :
            self .output .append ("Usage: sum 1 2 3")
            return 
        self .output .append (f"Sum: {total }")

    def cmd_date (self ,args ):
        self .output .append (datetime .now ().strftime ("%Y-%m-%d %H:%M:%S"))

    def cmd_daily (self ,args ):
        data =load_data ()
        last =data .get ("last_daily_reward",0 )
        if not last :
            self .output .append ("Daily reward: available")
            return 
        ready_at =last +86400 
        left =int (ready_at -time .time ())
        if left <=0 :
            self .output .append ("Daily reward: available")
        else :
            self .output .append (f"Daily reward in: {left //3600 }h {(left %3600 )//60 }m")

    def cmd_ship (self ,args ):
        data =load_data ()
        lang =data .get ("language","en")
        self .output .append (f"Ship skin: {skin_name (data .get ('ship_skin','default'),lang )}")

    def cmd_clicker (self ,args ):
        self .clicker_active =not self .clicker_active 
        if self .clicker_active :
            self .output .append ("Clicker module: ON")
            self .output .append ("Just a clicker. Gives nothing.")
        else :
            self .output .append ("Clicker module: OFF")

    def cmd_zvuk (self ,args ):
        try :
            from extras import zvuk as zvuk_sound 
            zvuk_sound .play ()
        except Exception :
            pass 

    def cmd_snake (self ,args ):
        from extras .terminal_games import play_snake 
        self .output .append ("Snake: open")
        score =play_snake ("ru")
        self .output .append ("Snake closed. Score: %d"%score )

    def cmd_quit (self ,args ):
        self .active =False 
        self .output .append ("Closed.")

    def draw (self ,target_screen ):
        if not self .active :
            return 
        s =pygame .Surface ((self .width ,self .height ),pygame .SRCALPHA )
        s .fill (self .bg_color )
        target_screen .blit (s ,(self .x ,self .y ))
        pygame .draw .rect (target_screen ,(0 ,255 ,0 ),(self .x ,self .y ,self .width ,self .height ),2 )
        pygame .draw .rect (target_screen ,(0 ,60 ,0 ),(self .x ,self .y ,self .width ,30 ))
        pygame .draw .rect (target_screen ,(0 ,255 ,0 ),(self .x ,self .y ,self .width ,30 ),2 )
        title =self .font .render ("=== BLAZAR TERMINAL ===",True ,self .text_color )
        target_screen .blit (title ,(self .x +10 ,self .y +6 ))
        total =len (self .output )
        end_index =total -self .scroll_offset 
        start_index =max (0 ,end_index -self .max_lines )
        visible_lines =self .output [start_index :end_index ]
        y_offset =self .y +40 
        for line in visible_lines :
            text =self .font .render (line ,True ,self .text_color )
            target_screen .blit (text ,(self .x +10 ,y_offset ))
            y_offset +=self .line_height 
        input_y =self .y +self .height -35 
        input_display =self .prompt +self .input_text 
        if self .cursor_visible :
            input_display +="_"
        input_render =self .font .render (input_display ,True ,self .input_color )
        target_screen .blit (input_render ,(self .x +10 ,input_y ))
        self .cursor_blink +=frame_dt ()
        if self .cursor_blink >15 :
            self .cursor_blink =0 
            self .cursor_visible =not self .cursor_visible 
        if self .clicker_active :
            self .clicker_rect =pygame .Rect (self .x +self .width -200 ,self .y +45 ,180 ,60 )
            pygame .draw .rect (target_screen ,(0 ,40 ,0 ),self .clicker_rect )
            pygame .draw .rect (target_screen ,(0 ,255 ,0 ),self .clicker_rect ,2 )
            label =self .font .render (f"CLICKER: {self .clicker_count }",True ,self .text_color )
            target_screen .blit (label ,(self .clicker_rect .x +10 ,self .clicker_rect .y +8 ))
            hint =self .font .render ("click me",True ,(0 ,180 ,0 ))
            target_screen .blit (hint ,(self .clicker_rect .x +10 ,self .clicker_rect .y +34 ))


terminal =Terminal ()
