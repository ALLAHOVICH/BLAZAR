import pygame

import settings
import extras.prefs as prefs


def install():
    try:
        import ui.hud as hud
    except ImportError:
        return
    if getattr(hud, "_hud_scale_installed", False):
        return
    original = hud.draw_hud

    def draw_hud(*args, **kwargs):
        scale = float(prefs.get("hud_scale") or 1.0)
        if abs(scale - 1.0) < 0.01:
            return original(*args, **kwargs)
        real = settings.screen
        temp = pygame.Surface(real.get_size(), pygame.SRCALPHA)
        settings.screen = temp
        had_screen = hasattr(hud, "screen")
        old_screen = getattr(hud, "screen", None)
        hud.screen = temp
        try:
            original(*args, **kwargs)
        finally:
            settings.screen = real
            if had_screen:
                hud.screen = old_screen
        width, height = temp.get_size()
        scaled = pygame.transform.smoothscale(temp, (int(width * scale), int(height * scale)))
        real.blit(scaled, ((width - scaled.get_width()) // 2, (height - scaled.get_height()) // 2))

    hud.draw_hud = draw_hud
    hud._hud_scale_installed = True
