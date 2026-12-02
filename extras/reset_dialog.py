import pygame

import settings
from data_manager import reset_all

LABELS = {
    "ru": {
        "title": "Сбросить прогресс?",
        "sub": "Монеты, оружие, уровни и достижения будут удалены.",
        "yes": "СБРОСИТЬ",
        "no": "ОТМЕНА",
    },
    "en": {
        "title": "Reset progress?",
        "sub": "Coins, weapons, levels and achievements will be deleted.",
        "yes": "RESET",
        "no": "CANCEL",
    },
}


def run(lang="ru"):
    text = LABELS.get(lang, LABELS["ru"])
    rect = pygame.Rect(settings.WIDTH // 2 - 280, settings.HEIGHT // 2 - 120, 560, 240)
    yes = pygame.Rect(rect.right - 220, rect.bottom - 70, 190, 44)
    no = pygame.Rect(rect.x + 30, rect.bottom - 70, 160, 44)
    dim = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
    dim.fill((0, 0, 0, 190))
    font = settings.font
    big = settings.big_font
    small = settings.small_font
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if yes.collidepoint(event.pos):
                    reset_all()
                    return True
                if no.collidepoint(event.pos):
                    return False
        settings.screen.blit(dim, (0, 0))
        pygame.draw.rect(settings.screen, (20, 23, 38), rect, border_radius=16)
        pygame.draw.rect(settings.screen, (78, 88, 128), rect, 2, border_radius=16)
        title = big.render(text["title"], True, settings.WHITE)
        settings.screen.blit(title, (rect.centerx - title.get_width() // 2, rect.y + 30))
        sub = small.render(text["sub"], True, (170, 176, 196))
        settings.screen.blit(sub, (rect.centerx - sub.get_width() // 2, rect.y + 92))
        for button, label, primary in ((yes, text["yes"], True), (no, text["no"], False)):
            color = (255, 122, 26) if primary else (40, 46, 72)
            pygame.draw.rect(settings.screen, color, button, border_radius=10)
            txt = font.render(label, True, (20, 14, 8) if primary else settings.WHITE)
            settings.screen.blit(txt, (button.centerx - txt.get_width() // 2,
                                       button.centery - txt.get_height() // 2))
        settings.flip()
