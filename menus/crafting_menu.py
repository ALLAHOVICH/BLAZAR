import pygame

import settings
import game_data .weapons as W 
from data_manager import load_data, save_data
from extras .crafting import can_craft, grant, hybrid_for, hybrid_name, owned_weapons
from settings import BLACK, GOLD, GRAY, HEIGHT, WHITE, WIDTH, font, get_theme_color, huge_font


def crafting_menu():
    slot_a = None
    slot_b = None
    clock = pygame .time .Clock()
    while True:
        data = load_data()
        lang = data.get("language", "en")
        main_color = get_theme_color(data.get("color_theme", "orange"), "main")
        owned = owned_weapons(data)
        pool = [None] + owned
        hybrid = hybrid_for(slot_a, slot_b) if slot_a is not None and slot_b is not None else None
        settings.screen.fill(BLACK)
        title = "КРАФТ" if lang == "ru" else "CRAFT"
        t = huge_font.render(title, True, main_color)
        settings.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 30))
        boxes = [pygame.Rect(WIDTH // 2 - 330, 160, 200, 120),
                 pygame.Rect(WIDTH // 2 - 100, 160, 200, 120),
                 pygame.Rect(WIDTH // 2 + 130, 160, 200, 120)]
        ids = [slot_a, slot_b, hybrid]
        for i, r in enumerate(boxes):
            pygame.draw.rect(settings.screen, (25, 25, 40), r, border_radius=10)
            pygame.draw.rect(settings.screen, main_color if ids[i] is not None else GRAY, r, 2, border_radius=10)
            label = "?"
            if ids[i] is not None:
                label = W.weapon_name(ids[i], lang) if i < 2 else hybrid_name(ids[i], lang)
            s = font.render(str(label), True, WHITE)
            settings.screen.blit(s, (r.centerx - s.get_width() // 2, r.centery - s.get_height() // 2))
        plus1 = font.render("+", True, GOLD)
        plus2 = font.render("=", True, GOLD)
        settings.screen.blit(plus1, (WIDTH // 2 - 118, 205))
        settings.screen.blit(plus2, (WIDTH // 2 + 112, 205))
        hint = "ЛКМ по слоту — листать оружие" if lang == "ru" else "Click a slot to cycle weapons"
        h = font.render(hint, True, GRAY)
        settings.screen.blit(h, (WIDTH // 2 - h.get_width() // 2, 300))
        btn = None
        if hybrid is not None and hybrid not in owned:
            btn = pygame.Rect(WIDTH // 2 - 110, 360, 220, 56)
            pygame.draw.rect(settings.screen, main_color, btn, border_radius=10)
            pygame.draw.rect(settings.screen, WHITE, btn, 2, border_radius=10)
            b = font.render("ПОЛУЧИТЬ" if lang == "ru" else "GET", True, WHITE)
            settings.screen.blit(b, (btn.centerx - b.get_width() // 2, btn.centery - b.get_height() // 2))
        elif hybrid is not None:
            s = font.render("Уже получено" if lang == "ru" else "Already owned", True, GOLD)
            settings.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, 375))
        back = pygame.Rect(20, HEIGHT - 55, 120, 40)
        pygame.draw.rect(settings.screen, main_color, back, border_radius=8)
        b = font.render("Назад" if lang == "ru" else "Back", True, WHITE)
        settings.screen.blit(b, (back.centerx - b.get_width() // 2, back.centery - b.get_height() // 2))
        pygame.display.flip()
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "exit"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if back.collidepoint(e.pos):
                    return "menu"
                if boxes[0].collidepoint(e.pos):
                    slot_a = pool[(pool.index(slot_a) + 1) % len(pool)] if slot_a in pool else pool[0]
                elif boxes[1].collidepoint(e.pos):
                    slot_b = pool[(pool.index(slot_b) + 1) % len(pool)] if slot_b in pool else pool[0]
                elif btn is not None and btn.collidepoint(e.pos):
                    grant(data, hybrid)
                    save_data(data)
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return "menu"
