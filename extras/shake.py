import random

import pygame

import extras.prefs as prefs

_amplitude = 0.0
_offset = [0, 0]
_installed = False


def trigger(amount=7.0):
    global _amplitude
    if prefs.get("shake"):
        _amplitude = min(14.0, _amplitude + amount)


def _decay(dt):
    global _amplitude, _offset
    _amplitude = max(0.0, _amplitude - dt * 26.0)
    if _amplitude > 0.2:
        span = int(_amplitude)
        _offset = [random.randint(-span, span), random.randint(-span, span)]
    else:
        _offset = [0, 0]


def _wrap(original):
    def wrapper(*args, **kwargs):
        _decay(1 / 60.0)
        if _offset[0] or _offset[1]:
            screen = pygame.display.get_surface()
            if screen is not None:
                frame = screen.copy()
                screen.fill((0, 0, 0))
                screen.blit(frame, (_offset[0], _offset[1]))
        return original(*args, **kwargs)

    return wrapper


def install():
    global _installed
    if _installed:
        return
    _installed = True
    pygame.display.flip = _wrap(pygame.display.flip)
    try:
        from core import player as player_module
        original = player_module.Player.take_damage

        def take_damage(self, amount):
            result = original(self, amount)
            trigger(7.0)
            return result

        player_module.Player.take_damage = take_damage
    except (ImportError, AttributeError):
        pass
