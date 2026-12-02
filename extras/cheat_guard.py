import pygame

import settings
from data_manager import load_data, save_data
from settings import BLACK, GOLD, HEIGHT, WHITE, WIDTH, font, huge_font


def _show(stolen):
    clock = pygame.time.Clock()
    rus = "Воу, воу, воу, полегче, куда накрутил себе столько?\nПридётся откатить как было."
    eng = "Whoa, whoa, whoa, easy there.\nRolling your coins back."
    text = rus if load_data().get("language") == "ru" else eng
    for _ in range(200):
        settings.screen.fill(BLACK)
        t1 = huge_font.render("BLAZAR", True, GOLD)
        settings.screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 90))
        y = 240
        for line in text.split("\n"):
            t = font.render(line, True, WHITE)
            settings.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, y))
            y += 40
        pygame.display.flip()
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return


def check():
    data = load_data()
    stolen = data.get("_cheat_rollback")
    if not stolen:
        return False
    _show(stolen)
    data = load_data(force=True)
    data.pop("_cheat_rollback", None)
    save_data(data)
    return True
