import pygame

import settings
from data_manager import load_data
from settings import BLACK, GOLD, GRAY, HEIGHT, WHITE, WIDTH, font, get_theme_color, huge_font

CARDS = [
    ("more_damage", "rocket", {"ru": ("Перегрузка", "+25% урон", "Ракеты −50%"), "en": ("Overcharge", "+25% damage", "Rockets −50%")}),
    ("rapid_fire", "damage", {"ru": ("Скорострельность", "+15% темп", "−15% урон"), "en": ("Rapid Fire", "+15% rate", "−15% damage")}),
    ("repair", "hp", {"ru": ("Ремонт", "+3 HP и щит", "−10% макс. HP"), "en": ("Repair", "+3 HP and shield", "−10% max HP")}),
]


def buff_menu():
    clock = pygame.time.Clock()
    while True:
        data = load_data()
        lang = data.get("language", "en")
        main_color = get_theme_color(data.get("color_theme", "orange"), "main")
        settings.screen.fill(BLACK)
        title = "ЗАБЕГ" if lang == "ru" else "BUFF RUN"
        t = huge_font.render(title, True, main_color)
        settings.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 40))
        sub = "Выбери усилитель — у каждого есть дебафф" if lang == "ru" else "Pick a buff, each has a drawback"
        s = font.render(sub, True, GRAY)
        settings.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, 100))
        rects = []
        cw, ch = 300, 260
        gap = 30
        x = WIDTH // 2 - (cw * 3 + gap * 2) // 2
        for i, (buff, pen, names) in enumerate(CARDS):
            r = pygame.Rect(x + i * (cw + gap), 180, cw, ch)
            rects.append(r)
            pygame.draw.rect(settings.screen, (25, 25, 40), r, border_radius=12)
            pygame.draw.rect(settings.screen, main_color, r, 2, border_radius=12)
            nm, btxt, ptxt = names.get(lang, names["en"])
            n = font.render(nm, True, WHITE)
            settings.screen.blit(n, (r.centerx - n.get_width() // 2, r.y + 20))
            b = font.render(btxt, True, (100, 255, 120))
            settings.screen.blit(b, (r.centerx - b.get_width() // 2, r.y + 90))
            p = font.render(ptxt, True, (255, 120, 120))
            settings.screen.blit(p, (r.centerx - p.get_width() // 2, r.y + 150))
        pygame.display.flip()
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "exit"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                for i, r in enumerate(rects):
                    if r.collidepoint(e.pos):
                        return CARDS[i][0], CARDS[i][1]
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return "menu"
