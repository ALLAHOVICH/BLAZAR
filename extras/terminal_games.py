import random

import pygame

import settings
from extras import secret_achievements as secrets


class SnakeGame:
    def __init__(self):
        self.cols = 30
        self.rows = 18
        self.cell = min((settings.WIDTH - 80) // self.cols, (settings.HEIGHT - 180) // self.rows)
        self.offset_x = (settings.WIDTH - self.cols * self.cell) // 2
        self.offset_y = (settings.HEIGHT - self.rows * self.cell) // 2 + 10
        self.reset()

    def reset(self):
        cx = self.cols // 3
        cy = self.rows // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.score = 0
        self.dead = False
        self.food = self.spawn_food()

    def spawn_food(self):
        while True:
            point = (random.randrange(self.cols), random.randrange(self.rows))
            if point not in self.snake:
                return point

    def set_dir(self, dx, dy):
        if (dx, dy) == (-self.direction[0], -self.direction[1]):
            return
        self.direction = (dx, dy)

    def step(self):
        if self.dead:
            return
        head_x, head_y = self.snake[0]
        next_point = (head_x + self.direction[0], head_y + self.direction[1])
        if (next_point[0] < 0 or next_point[1] < 0 or next_point[0] >= self.cols
                or next_point[1] >= self.rows or next_point in self.snake[:-1]):
            self.dead = True
            return
        self.snake.insert(0, next_point)
        if next_point == self.food:
            self.score += 1
            self.food = self.spawn_food()
        else:
            self.snake.pop()

    def draw(self):
        screen = settings.screen
        dim = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
        dim.fill((0, 0, 0, 190))
        screen.blit(dim, (0, 0))
        board = pygame.Rect(self.offset_x - 4, self.offset_y - 4,
                            self.cols * self.cell + 8, self.rows * self.cell + 8)
        pygame.draw.rect(screen, (8, 12, 22), board, border_radius=8)
        pygame.draw.rect(screen, (0, 230, 150), board, 2, border_radius=8)
        food_x, food_y = self.food
        food_rect = pygame.Rect(self.offset_x + food_x * self.cell + 4,
                                self.offset_y + food_y * self.cell + 4,
                                self.cell - 10, self.cell - 10)
        pygame.draw.ellipse(screen, (255, 120, 60), food_rect)
        for index, (x, y) in enumerate(self.snake):
            rect = pygame.Rect(self.offset_x + x * self.cell + 1,
                               self.offset_y + y * self.cell + 1,
                               self.cell - 3, self.cell - 3)
            color = (255, 220, 120) if index == 0 else (110, 230, 150)
            pygame.draw.rect(screen, color, rect, border_radius=5)
        title = settings.font.render("ЗМЕЙКА   Счёт: %d" % self.score, True, (230, 240, 255))
        screen.blit(title, (settings.WIDTH // 2 - title.get_width() // 2, self.offset_y - 56))
        hint = settings.small_font.render("Стрелки или WASD — движение, Esc — выход",
                                          True, (150, 160, 190))
        screen.blit(hint, (settings.WIDTH // 2 - hint.get_width() // 2,
                           self.offset_y + self.rows * self.cell + 12))
        if self.dead:
            over = settings.big_font.render("Игра окончена", True, (255, 90, 90))
            screen.blit(over, (settings.WIDTH // 2 - over.get_width() // 2,
                               self.offset_y + self.rows * self.cell // 2 - 40))
            again = settings.font.render("Enter — заново", True, (230, 240, 255))
            screen.blit(again, (settings.WIDTH // 2 - again.get_width() // 2,
                                self.offset_y + self.rows * self.cell // 2 + 6))


def play_snake(lang="ru"):
    clock = pygame.time.Clock()
    game = SnakeGame()
    accumulate = 0.0
    checked = 0
    from data_manager import load_data, save_data
    total_apples = int(load_data().get("snake_apples", 0))
    prev_score = 0
    while True:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return game.score
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return game.score
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and game.dead:
                    game.reset()
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    game.set_dir(-1, 0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    game.set_dir(1, 0)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    game.set_dir(0, -1)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    game.set_dir(0, 1)
        if not game.dead:
            accumulate += dt
            while accumulate >= 0.12 and not game.dead:
                accumulate -= 0.12
                game.step()
        if game.score != checked:
            checked = game.score
            secrets.check_snake(game.score)
        if game.score > prev_score:
            total_apples += game.score - prev_score
            try:
                d = load_data()
                d["snake_apples"] = total_apples
                save_data(d)
            except Exception:
                pass
        prev_score = game.score
        game.draw()
        settings.flip()
