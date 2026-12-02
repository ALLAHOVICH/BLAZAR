import os
import queue
import shutil
import sys
import tempfile
import threading
import time

import pygame

import settings
import update_core

BG_DIM = (0, 0, 0, 190)
PANEL = (20, 23, 38)
PANEL_EDGE = (70, 80, 120)
ACCENT = (255, 122, 26)
ACCENT_HOVER = (255, 160, 80)
SECONDARY = (40, 46, 72)
SECONDARY_HOVER = (56, 64, 98)
TEXT = (235, 238, 248)
MUTED = (150, 158, 180)
RED = (255, 96, 96)
GREEN = (120, 230, 160)

LABELS = {
    "ru": {
        "check": "Проверка обновлений…",
        "title": "Доступно новое обновление",
        "installed": "Установлено",
        "available": "Доступно",
        "update": "ОБНОВИТЬ",
        "skip": "ПРОДОЛЖИТЬ",
        "downloading": "Скачивание обновления…",
        "unpacking": "Установка…",
        "error": "Не удалось обновиться",
        "restart": "Перезапуск…",
        "close": "Нажмите Enter, чтобы продолжить",
    },
    "en": {
        "check": "Checking for updates…",
        "title": "Update available",
        "installed": "Installed",
        "available": "Available",
        "update": "UPDATE",
        "skip": "CONTINUE",
        "downloading": "Downloading update…",
        "unpacking": "Installing…",
        "error": "Update failed",
        "restart": "Restarting…",
        "close": "Press Enter to continue",
    },
}


def _panel_rect():
    w, h = 640, 340
    return pygame.Rect((settings.WIDTH - w) // 2, (settings.HEIGHT - h) // 2, w, h)


def _draw_overlay(surface, rect, radius=18):
    dim = pygame.Surface((settings.WIDTH, settings.HEIGHT), pygame.SRCALPHA)
    dim.fill(BG_DIM)
    surface.blit(dim, (0, 0))
    pygame.draw.rect(surface, PANEL, rect, border_radius=radius)
    pygame.draw.rect(surface, PANEL_EDGE, rect, 2, border_radius=radius)


def _draw_button(surface, rect, text, font, primary, hover, disabled=False):
    if disabled:
        base = (48, 52, 66)
        border = (66, 72, 94)
        color = (120, 126, 146)
    elif primary:
        base = ACCENT_HOVER if hover else ACCENT
        border = (255, 190, 120)
        color = (22, 12, 4)
    else:
        base = SECONDARY_HOVER if hover else SECONDARY
        border = (96, 112, 170) if hover else (62, 70, 104)
        color = TEXT
    pygame.draw.rect(surface, base, rect, border_radius=12)
    pygame.draw.rect(surface, border, rect, 2, border_radius=12)
    label = font.render(text, True, color)
    surface.blit(label, (rect.centerx - label.get_width() // 2,
                         rect.centery - label.get_height() // 2))


class Dialog:
    def __init__(self, screen, manifest, local, lang="ru"):
        self.screen = screen
        self.manifest = manifest
        self.local = local
        self.remote = str(manifest.get("version", ""))
        self.lang = lang if lang in LABELS else "ru"
        self.text = LABELS[self.lang]
        self.state = "ask"
        self.progress = (0, 0)
        self.error = ""
        self.hover = None
        self.font_title = pygame.font.SysFont("Segoe UI", 28, bold=True)
        self.font = pygame.font.SysFont("Segoe UI", 18)
        self.font_btn = pygame.font.SysFont("Segoe UI", 18, bold=True)
        self.font_small = pygame.font.SysFont("Segoe UI", 14)
        self.buttons = {}

    def _layout(self):
        panel = _panel_rect()
        bw, bh = 250, 52
        gap = 20
        self.buttons = {
            "update": pygame.Rect(panel.centerx - bw - gap // 2, panel.bottom - 86, bw, bh),
            "skip": pygame.Rect(panel.centerx + gap // 2, panel.bottom - 86, bw, bh),
        }
        return panel

    def draw(self, hover=None):
        panel = self._layout()
        _draw_overlay(self.screen, panel)
        title = self.font_title.render(self.text["title"], True, ACCENT)
        self.screen.blit(title, (panel.centerx - title.get_width() // 2, panel.y + 26))

        if self.state == "ask":
            left_x = panel.x + 46
            right_x = panel.x + panel.w // 2 + 10
            y = panel.y + 96
            for x, caption, value, color in (
                    (left_x, self.text["installed"], "v" + self.local, MUTED),
                    (right_x, self.text["available"], "v" + self.remote, GREEN)):
                cap = self.font_small.render(caption.upper(), True, (120, 128, 150))
                self.screen.blit(cap, (x, y))
                val = self.font.render(value, True, color)
                self.screen.blit(val, (x, y + 22))
            notes = str(self.manifest.get("notes") or "")
            if notes:
                note = self.font_small.render(notes[:80], True, MUTED)
                self.screen.blit(note, (panel.x + 46, panel.y + 168))
            _draw_button(self.screen, self.buttons["update"], self.text["update"],
                         self.font_btn, True, hover == "update")
            _draw_button(self.screen, self.buttons["skip"], self.text["skip"],
                         self.font_btn, False, hover == "skip")

        elif self.state == "downloading":
            caption = self.text["downloading"]
            got, total = self.progress
            if total > 0 and got >= total:
                caption = self.text["unpacking"]
            status = self.font.render(caption, True, TEXT)
            self.screen.blit(status, (panel.centerx - status.get_width() // 2, panel.y + 130))
            bar = pygame.Rect(panel.x + 60, panel.y + 180, panel.w - 120, 18)
            pygame.draw.rect(self.screen, (28, 32, 50), bar, border_radius=9)
            if total > 0:
                ratio = max(0.0, min(1.0, got / total))
                fill = pygame.Rect(bar.x, bar.y, max(10, int(bar.w * ratio)), bar.h)
                pygame.draw.rect(self.screen, ACCENT, fill, border_radius=9)
                percent = self.font_small.render("%d%%" % int(ratio * 100), True, MUTED)
                self.screen.blit(percent, (bar.right - percent.get_width(), bar.y - 24))
            else:
                phase = (time.time() * 1.6) % 1.0
                width = 150
                x = bar.x + int((bar.w - width) * phase)
                pygame.draw.rect(self.screen, ACCENT, pygame.Rect(x, bar.y, width, bar.h),
                                 border_radius=9)

        elif self.state == "error":
            title = self.font.render(self.text["error"], True, RED)
            self.screen.blit(title, (panel.centerx - title.get_width() // 2, panel.y + 110))
            msg = self.font_small.render(str(self.error)[:96], True, MUTED)
            self.screen.blit(msg, (panel.centerx - msg.get_width() // 2, panel.y + 150))
            hint = self.font_small.render(self.text["close"], True, MUTED)
            self.screen.blit(hint, (panel.centerx - hint.get_width() // 2, panel.y + 188))
            _draw_button(self.screen, self.buttons["skip"], self.text["skip"],
                         self.font_btn, False, hover == "skip")

    def _worker(self, events):
        try:
            zip_path = os.path.join(tempfile.gettempdir(), "blazar-game-update.zip")
            update_core.download(self.manifest["url"], zip_path,
                                 self.manifest.get("sha256"), self.manifest.get("size"),
                                 lambda got, total: events.put(("progress", (got, total))))
            staging = tempfile.mkdtemp(prefix="blazar-upd-")
            update_core.safe_extract(zip_path, staging)
            root = update_core.find_root(staging)
            events.put(("progress", (1, 1)))
            update_core.apply_update(root, update_core.exe_path(), self.remote)
            shutil.rmtree(staging, ignore_errors=True)
            try:
                os.remove(zip_path)
            except OSError:
                pass
            events.put(("done", None))
        except Exception as exc:
            events.put(("error", str(exc)))

    def run(self):
        clock = pygame.time.Clock()
        while True:
            hover = None
            mouse = pygame.mouse.get_pos()
            for key, rect in self.buttons.items():
                if rect.collidepoint(mouse):
                    hover = key
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "skipped"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return "skipped"
                    if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        if self.state == "ask":
                            return self._download()
                        if self.state == "error":
                            return "skipped"
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if hover == "update" and self.state == "ask":
                        return self._download()
                    if hover == "skip":
                        if self.state == "error":
                            return "skipped"
                        return "skipped"
            self.draw(hover)
            pygame.display.flip()
            clock.tick(60)

    def _download(self):
        self.state = "downloading"
        self.progress = (0, 0)
        events = queue.Queue()
        threading.Thread(target=self._worker, args=(events,), daemon=True).start()
        clock = pygame.time.Clock()
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "skipped"
            try:
                while True:
                    kind, payload = events.get_nowait()
                    if kind == "progress":
                        self.progress = payload
                    elif kind == "error":
                        self.state = "error"
                        self.error = payload
                        return self._wait_error()
                    elif kind == "done":
                        pygame.quit()
                        update_core.restart(update_core.exe_path(), update_core.app_dir())
                        return "restarted"
            except queue.Empty:
                pass
            self.draw()
            pygame.display.flip()
            clock.tick(60)

    def _wait_error(self):
        clock = pygame.time.Clock()
        while True:
            self.draw(None)
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "skipped"
                if event.type in (pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN):
                    return "skipped"
            clock.tick(60)


def _check_with_wait(url, timeout=4.0):
    events = queue.Queue()

    def worker():
        try:
            events.put(("ok", update_core.fetch_manifest(url, timeout=3)))
        except Exception as exc:
            events.put(("err", str(exc)))

    threading.Thread(target=worker, daemon=True).start()
    clock = pygame.time.Clock()
    start = time.time()
    label = LABELS["ru"]["check"]
    font = pygame.font.SysFont("Segoe UI", 18)
    while time.time() - start < timeout:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
        try:
            kind, payload = events.get_nowait()
            return payload if kind == "ok" else None
        except queue.Empty:
            pass
        panel = _panel_rect()
        _draw_overlay(settings.screen, panel)
        text = font.render(label, True, MUTED)
        settings.screen.blit(text, (panel.centerx - text.get_width() // 2, panel.y + 120))
        pygame.display.flip()
        clock.tick(60)
    return None


def run(lang="ru"):
    url = update_core.manifest_url()
    if not url:
        return None
    update_core.cleanup_old_exe(update_core.exe_path())
    manifest = _check_with_wait(url)
    if not manifest:
        return None
    local = update_core.current_version()
    if not update_core.is_newer(manifest.get("version", ""), local):
        return None
    return Dialog(settings.screen, manifest, local, lang).run()
