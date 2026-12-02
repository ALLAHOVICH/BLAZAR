import math
import random
import time

import pygame

import settings

LABELS = {
    "ru": {
        "move": "Двигайте мышью",
        "move_sub": "Корабль следует за курсором",
        "shoot": "Стреляйте",
        "shoot_sub": "ЛКМ или Пробел — уничтожьте 3 цели",
        "coins": "Собирайте монеты",
        "coins_sub": "Подлетайте к монетам, чтобы забрать их",
        "done": "Готово!",
        "done_sub": "Приятной игры",
        "skip": "Пропустить (Esc)",
        "targets": "Цели",
        "coins_left": "Монеты",
    },
    "en": {
        "move": "Move the mouse",
        "move_sub": "The ship follows your cursor",
        "shoot": "Shoot",
        "shoot_sub": "LMB or Space — destroy 3 targets",
        "coins": "Collect coins",
        "coins_sub": "Fly into coins to pick them up",
        "done": "Done!",
        "done_sub": "Have fun",
        "skip": "Skip (Esc)",
        "targets": "Targets",
        "coins_left": "Coins",
    },
}

ACCENT = (255, 130, 50)
ACCENT_LIGHT = (255, 180, 110)
TEXT = (235, 238, 248)
MUTED = (150, 158, 180)
DARK = (8, 9, 18)


class Scene:
    def __init__(self, screen, lang="ru"):
        self.screen = screen
        self.lang = lang if lang in LABELS else "ru"
        self.text = LABELS[self.lang]
        self.W, self.H = settings.WIDTH, settings.HEIGHT
        self.font_title = pygame.font.SysFont("Segoe UI", 30, bold=True)
        self.font = pygame.font.SysFont("Segoe UI", 18)
        self.font_small = pygame.font.SysFont("Segoe UI", 14)
        self.ship = [self.W // 2, int(self.H * 0.7)]
        self.prev = list(self.ship)
        self.step = 0
        self.moved = 0.0
        self.bullets = []
        self.targets = []
        self.coins = []
        self.hits = 0
        self.last_shot = 0.0
        self.finished_at = None
        self.stars = [[random.uniform(0, self.W), random.uniform(0, self.H),
                       random.uniform(4, 20), random.choice((1, 1, 2)),
                       random.uniform(0, 6.28)] for _ in range(110)]
        self.skip_rect = pygame.Rect(self.W - 200, 24, 176, 38)

    def spawn_targets(self):
        self.targets = []
        for i in range(3):
            self.targets.append({
                "x": random.uniform(160, self.W - 160),
                "y": random.uniform(-160, -40),
                "r": 18,
                "vy": random.uniform(38, 60),
                "vx": random.uniform(-18, 18),
            })

    def spawn_coins(self):
        self.coins = []
        for i in range(3):
            self.coins.append({
                "x": random.uniform(140, self.W - 140),
                "y": random.uniform(-120, -30),
                "r": 13,
                "vy": random.uniform(45, 70),
            })

    def update(self, dt):
        mx, my = pygame.mouse.get_pos()
        target_x = max(30, min(self.W - 30, mx))
        target_y = max(30, min(self.H - 30, my))
        moved = math.hypot(target_x - self.ship[0], target_y - self.ship[1])
        self.ship[0] += (target_x - self.ship[0]) * min(1.0, dt * 14)
        self.ship[1] += (target_y - self.ship[1]) * min(1.0, dt * 14)
        if self.step == 0:
            self.moved += moved
            if self.moved > 360:
                self.step = 1
                self.spawn_targets()

        pressed = pygame.mouse.get_pressed()[0] or pygame.key.get_pressed()[pygame.K_SPACE]
        now = time.time()
        if pressed and now - self.last_shot > 0.12:
            self.last_shot = now
            self.bullets.append([self.ship[0], self.ship[1] - 18, -680.0])

        for bullet in self.bullets[:]:
            bullet[1] += bullet[2] * dt
            if bullet[1] < -20:
                self.bullets.remove(bullet)

        for target in self.targets[:]:
            target["y"] += target["vy"] * dt
            target["x"] += target["vx"] * dt
            if target["y"] > self.H + 50:
                target["y"] = -50
                target["x"] = random.uniform(140, self.W - 140)
            for bullet in self.bullets[:]:
                if math.hypot(bullet[0] - target["x"], bullet[1] - target["y"]) < target["r"]:
                    self.bullets.remove(bullet)
                    self.targets.remove(target)
                    self.hits += 1
                    break

        if self.step == 1 and self.hits >= 3:
            self.targets = []
            self.step = 2
            self.spawn_coins()

        if self.step == 2:
            for coin in self.coins[:]:
                coin["y"] += coin["vy"] * dt
                if coin["y"] > self.H + 40:
                    coin["y"] = -40
                    coin["x"] = random.uniform(120, self.W - 120)
                if math.hypot(self.ship[0] - coin["x"], self.ship[1] - coin["y"]) < 30:
                    self.coins.remove(coin)
            if not self.coins:
                self.step = 3
                self.finished_at = time.time()

        if self.step == 3 and self.finished_at and time.time() - self.finished_at > 1.3:
            return "done"
        return None

    def draw_ship(self):
        x, y = self.ship
        pygame.draw.circle(self.screen, (40, 26, 14), (int(x), int(y + 18)), 12)
        pygame.draw.polygon(self.screen, ACCENT, [(x, y - 20), (x - 15, y + 14), (x, y + 7)])
        pygame.draw.polygon(self.screen, ACCENT, [(x, y - 20), (x + 15, y + 14), (x, y + 7)])
        pygame.draw.polygon(self.screen, ACCENT_LIGHT, [(x, y - 12), (x - 6, y + 10), (x + 6, y + 10)])
        pygame.draw.circle(self.screen, (255, 240, 200), (int(x), int(y - 2)), 4)

    def draw(self):
        self.screen.fill(DARK)
        for star in self.stars:
            alpha = 90 + int(110 * (0.5 + 0.5 * math.sin(time.time() * 2 + star[4])))
            pygame.draw.circle(self.screen, (200, 215, 245), (int(star[0]), int(star[1])), star[3])

        for bullet in self.bullets:
            pygame.draw.rect(self.screen, (255, 235, 150),
                             (int(bullet[0]) - 2, int(bullet[1]) - 8, 4, 14))

        for target in self.targets:
            x, y, r = int(target["x"]), int(target["y"]), target["r"]
            pygame.draw.circle(self.screen, (255, 70, 70), (x, y), r, 3)
            pygame.draw.circle(self.screen, (255, 140, 90), (x, y), r - 6, 2)
            pygame.draw.circle(self.screen, (255, 220, 190), (x, y), 3)

        for coin in self.coins:
            x, y, r = int(coin["x"]), int(coin["y"]), coin["r"]
            pygame.draw.circle(self.screen, (255, 205, 60), (x, y), r)
            pygame.draw.circle(self.screen, (255, 240, 160), (x, y), r - 5)

        self.draw_ship()

        panel = pygame.Rect(self.W // 2 - 300, 24, 600, 96)
        surface = pygame.Surface((panel.w, panel.h), pygame.SRCALPHA)
        surface.fill((16, 18, 30, 210))
        self.screen.blit(surface, panel.topleft)
        pygame.draw.rect(self.screen, (60, 70, 110), panel, 2, border_radius=14)

        titles = (self.text["move"], self.text["shoot"], self.text["coins"], self.text["done"])
        subs = (self.text["move_sub"], self.text["shoot_sub"], self.text["coins_sub"], self.text["done_sub"])
        title = self.font_title.render(titles[self.step], True, ACCENT_LIGHT)
        self.screen.blit(title, (panel.x + 24, panel.y + 14))
        sub = self.font.render(subs[self.step], True, MUTED)
        self.screen.blit(sub, (panel.x + 24, panel.y + 58))

        if self.step == 1:
            counter = self.font_small.render("%s: %d/3" % (self.text["targets"], min(3, self.hits)), True, TEXT)
        elif self.step == 2:
            counter = self.font_small.render("%s: %d" % (self.text["coins_left"], len(self.coins)), True, TEXT)
        else:
            counter = self.font_small.render("%d/3" % min(3, self.step), True, TEXT)
        self.screen.blit(counter, (panel.right - counter.get_width() - 24, panel.y + 22))

        for i in range(3):
            color = ACCENT if i < self.step else (60, 66, 90)
            pygame.draw.circle(self.screen, color, (panel.right - 150 + i * 22, panel.y + 66), 6)

        hover = self.skip_rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(self.screen, (40, 46, 72) if hover else (28, 32, 50),
                         self.skip_rect, border_radius=10)
        pygame.draw.rect(self.screen, (80, 92, 130), self.skip_rect, 2, border_radius=10)
        skip = self.font_small.render(self.text["skip"], True, TEXT)
        self.screen.blit(skip, (self.skip_rect.centerx - skip.get_width() // 2,
                                self.skip_rect.centery - skip.get_height() // 2))

    def run(self, limit=None):
        clock = pygame.time.Clock()
        start = time.time()
        while True:
            dt = clock.tick(60) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return False
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.skip_rect.collidepoint(event.pos):
                        return False
            state = self.update(dt)
            self.draw()
            pygame.display.flip()
            if state == "done":
                return True
            if limit is not None and time.time() - start > limit:
                return False


def run(lang="ru", limit=None):
    return Scene(settings.screen, lang).run(limit)
