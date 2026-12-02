import pygame

import settings
from data_manager import load_data, save_data
from settings import BLACK, GOLD, GRAY, HEIGHT, WHITE, WIDTH, font, get_theme_color, huge_font


def choose_control():
    clock = pygame.time.Clock()
    while True:
        data = load_data()
        lang = data.get("language", "en")
        main_color = get_theme_color(data.get("color_theme", "orange"), "main")
        settings.screen.fill(BLACK)
        title = "КАК УПРАВЛЯТЬ?" if lang == "ru" else "HOW TO MOVE?"
        t = huge_font.render(title, True, main_color)
        settings.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 80))
        sub = "Выбери способ движения" if lang == "ru" else "Pick movement"
        s = font.render(sub, True, GRAY)
        settings.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, 140))
        bw, bh, gap = 320, 200, 60
        x = WIDTH // 2 - (bw * 2 + gap) // 2
        r1 = pygame.Rect(x, 220, bw, bh)
        r2 = pygame.Rect(x + bw + gap, 220, bw, bh)
        for r, name, desc in ((r1, "WASD", "W A S D / стрелки" if lang == "ru" else "W A S D / arrows"),
                              (r2, "МЫШЬ" if lang == "ru" else "MOUSE", "Корабль следует за курсором" if lang == "ru" else "Ship follows cursor")):
            pygame.draw.rect(settings.screen, (25, 25, 40), r, border_radius=14)
            pygame.draw.rect(settings.screen, main_color, r, 3, border_radius=14)
            n = huge_font.render(name, True, WHITE)
            settings.screen.blit(n, (r.centerx - n.get_width() // 2, r.y + 30))
            d = font.render(desc, True, GRAY)
            settings.screen.blit(d, (r.centerx - d.get_width() // 2, r.y + 110))
        pygame.display.flip()
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                raise SystemExit
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if r1.collidepoint(e.pos):
                    return "wasd"
                if r2.collidepoint(e.pos):
                    return "mouse"
