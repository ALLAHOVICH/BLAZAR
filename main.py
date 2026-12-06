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
from save_extras import backup_saves, ensure_readme, install_logging
import extras.focus_pause as focus_pause_hook
focus_pause_hook .install ()
import extras.hud_scale as hud_scale_hook
hud_scale_hook .install ()
import extras.shake as shake_hook
shake_hook .install ()
from game_modes.arcade import arcade_game
from game_modes.boss_battle import boss_battle
from game_modes.campaign import campaign_level, campaign_menu
from game_modes.survival import survival_game
from game_modes.trial import trial_game
import extras.secret_achievements as secret_achievements
secret_achievements.register()
from menus.achievements_menu import achievements_menu
from menus.daily_reward import daily_reward_menu
from menus.main_menu import main_menu, play_menu
from menus.settings_menu import settings_menu
from menus.shop_menu import shop_menu
from menus.skins_menu import hangar_menu, skins_menu
from settings import close_discord_rpc, enforce_fullscreen, init_discord_rpc, set_theme, set_vsync
import ui.update_prompt as update_prompt
import tutorial


def main ():

    install_logging ()
    ensure_readme ()
    backup_saves ()
    preload_assets ()
    init_discord_rpc ()

    data =load_data ()
    set_theme (data .get ("color_theme","orange"))
    set_vsync (data .get ("vsync",False ))
    lang =data .get ("language","en")
    from extras .loading_screen import run_with_loading 
    _update_result =run_with_loading (lambda :update_prompt .run (lang ),lang )
    if _update_result =="restarted":
        pygame .quit ()
        sys .exit (0 )
    try :
        import extras .cheat_guard as _cheat_guard 
        _cheat_guard .check ()
    except Exception :
        pass 
    if data .get ("control_mode")not in ("wasd","mouse"):
        from extras .control_choice import choose_control 
        data ["control_mode"]=choose_control ()
        save_data (data )
    if not data .get ("tutorial_done",False ):
        tutorial .run (lang )
        data ["tutorial_done"]=True 
        save_data (data )

    running =True 
    try :
        from extras .seasonal import auto_apply as _season_apply 
        from extras .crafting import register_saved as _craft_restore 
        _craft_restore ()
        _season_apply ()
    except Exception :
        pass 
    while running :
        enforce_fullscreen (1.0 )
        state =main_menu ()

        if state =="exit":
            running =False 
        elif state =="play_menu":
            sub_state =play_menu ()
            if sub_state =="exit":
                running =False 
            elif sub_state =="campaign":
                while True :
                    sub =campaign_menu ()
                    if sub =="play":
                        result =campaign_level ()
                        if result =="exit":
                            running =False 
                            break 
                        elif result =="menu":
                            continue 
                    elif sub =="menu":
                        break 
                    elif sub =="exit":
                        running =False 
                        break 
            elif sub_state =="arcade":
                while arcade_game ()=="retry":
                    pass 
            elif sub_state =="buffrun":
                from menus .buff_menu import buff_menu 
                _choice =buff_menu ()
                if isinstance (_choice ,tuple ):
                    while arcade_game (_choice [0 ],_choice [1 ])=="retry":
                        pass 
            elif sub_state =="boss":
                boss_battle ()
            elif sub_state =="survival":
                while survival_game ()=="retry":
                    pass 
            elif sub_state =="trial":
                trial_game ()
        elif state =="shop":
            shop_menu ()
        elif state =="achievements":
            achievements_menu ()
        elif state =="skins":
            skins_menu ()
        elif state =="hangar":
            hangar_menu ()
        elif state =="rewards":
            daily_reward_menu ()
        elif state =="settings":
            settings_menu ()

    close_discord_rpc ()
    pygame .quit ()
    sys .exit ()
