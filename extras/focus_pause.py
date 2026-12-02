import inspect
import os

import pygame

import extras.prefs as prefs


def _in_gameplay():
    for frame in inspect.stack():
        path = os.path.abspath(frame.filename).replace("\\", "/")
        if "/game_modes/" in path:
            return True
    return False


def install():
    if getattr(pygame.event.get, "_focus_pause_installed", False):
        return
    original = pygame.event.get

    def event_get(*args, **kwargs):
        events = original(*args, **kwargs)
        try:
            if not prefs.get("auto_pause"):
                return events
            lost = [event for event in events if event.type == pygame.WINDOWFOCUSLOST]
            if not lost or not _in_gameplay():
                return events
            esc = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0,
                                     unicode="", scancode=41)
            return list(events) + [esc]
        except pygame.error:
            return events

    event_get._focus_pause_installed = True
    pygame.event.get = event_get
