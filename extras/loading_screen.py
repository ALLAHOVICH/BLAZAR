import threading
import time

import pygame

import settings
from settings import BLACK, HEIGHT, WHITE, WIDTH, font, huge_font


def _draw(step, text):
    surf = pygame.Surface((WIDTH, HEIGHT))
    surf.fill(BLACK)
    title = huge_font.render("BLAZAR", True, (255, 150, 60))
    surf.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 90))
    sub = font.render(text, True, (180, 190, 220))
    surf.blit(sub, (WIDTH // 2 - sub.get_width() // 2, HEIGHT // 2 - 20))
    bar_w, bar_h = 420, 10
    bx = WIDTH // 2 - bar_w // 2
    by = HEIGHT // 2 + 30
    pygame.draw.rect(surf, (30, 32, 50), (bx, by, bar_w, bar_h), border_radius=5)
    fill = int(bar_w * step)
    pygame.draw.rect(surf, (255, 150, 60), (bx, by, max(2, fill), bar_h), border_radius=5)
    settings.screen.blit(surf, (0, 0))
    pygame.display.flip()


def run_with_loading(task, lang="ru", timeout=8.0):
    result = {"value": "skipped", "done": False}

    def worker():
        try:
            result["value"] = task()
        except Exception:
            result["value"] = "skipped"
        finally:
            result["done"] = True

    threading.Thread(target=worker, daemon=True).start()
    clock = pygame.time.Clock()
    start = time.time()
    step = 0.0
    text = "Загрузка..." if lang == "ru" else "Loading..."
    while not result["done"]:
        if time.time() - start > timeout:
            break
        step = (step + 0.018) % 1.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "skipped"
        _draw(step, text)
        clock.tick(60)
    return result["value"]
