import pygame

import settings
from data_manager import load_data
from settings import BLACK, GOLD, GRAY, HEIGHT, WHITE, WIDTH, font, huge_font, get_theme_color


def profile_menu():
    clock = pygame.time.Clock()
    while True:
        data = load_data()
        lang = data.get("language", "en")
        main_color = get_theme_color(data.get("color_theme", "orange"), "main")
        settings.screen.fill(BLACK)
        title = "ПРОФИЛЬ" if lang == "ru" else "PROFILE"
        t = huge_font.render(title, True, main_color)
        settings.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 40))
        nick = data.get("nickname", "You")
        rows = [
            ("Никнейм" if lang == "ru" else "Nickname", nick),
            ("Монеты" if lang == "ru" else "Coins", data.get("coins", 0)),
            ("Убийств" if lang == "ru" else "Kills", data.get("total_kills", 0)),
            ("Боссов" if lang == "ru" else "Bosses", data.get("total_boss_kills", 0)),
            ("Монет заработано" if lang == "ru" else "Coins earned", data.get("total_coins_earned", 0)),
            ("Яблок съедено" if lang == "ru" else "Apples eaten", data.get("snake_apples", 0)),
            ("Кликов" if lang == "ru" else "Clicks", data.get("clicker_clicks", 0)),
        ]
        y = 140
        for label, value in rows:
            left = font.render(str(label), True, GRAY)
            right = font.render(str(value), True, WHITE)
            settings.screen.blit(left, (WIDTH // 2 - 260, y))
            settings.screen.blit(right, (WIDTH // 2 + 120, y))
            y += 46
        back = pygame.Rect(20, HEIGHT - 55, 120, 40)
        pygame.draw.rect(settings.screen, main_color, back, border_radius=8)
        pygame.draw.rect(settings.screen, WHITE, back, 2, border_radius=8)
        b = font.render("Назад" if lang == "ru" else "Back", True, WHITE)
        settings.screen.blit(b, (back.centerx - b.get_width() // 2, back.centery - b.get_height() // 2))
        pygame.display.flip()
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "exit"
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and back.collidepoint(e.pos):
                return "menu"
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
                return "menu"
