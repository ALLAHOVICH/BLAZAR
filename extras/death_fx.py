import math
import random

import pygame

import settings
from settings import HEIGHT, WIDTH


def play(x, y):
    try:
        import extras.prefs as prefs
        show_debris = prefs.get("particles")
    except Exception:
        show_debris = True
    screen = settings.screen
    clock = pygame.time.Clock()
    pieces = []
    if show_debris:
        for _ in range(28):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(0.6, 3.4)
            pieces.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd,
                           random.uniform(2, 7),
                           random.choice(((255, 220, 120), (255, 150, 60), (220, 220, 255)))])
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for i in range(60):
        clock.tick(60)
        alpha = min(210, int(210 * i / 40))
        overlay.fill((0, 0, 0, alpha))
        screen.blit(overlay, (0, 0))
        for p in pieces:
            p[0] += p[2] * 0.6
            p[1] += p[3] * 0.6
            p[2] *= 0.985
            p[3] *= 0.985
            p[4] = max(0.5, p[4] - 0.03)
            pygame.draw.rect(screen, p[5], (int(p[0]), int(p[1]), int(p[4]), int(p[4])))
        pygame.display.flip()
