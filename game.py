# game.py
# Основной игровой цикл, визуальные состояния и управление сценой.

import math
from pathlib import Path

import pygame

from assets import AssetStore
from entities import Ball, Goal, Keeper, Player, get_zone_center
from mechanics import calculate_shot_result, get_zone_label
from settings import (
    ACCENT_BLUE,
    BALL_START_X,
    BALL_START_Y,
    DARK_GREEN,
    FIELD_DARK,
    FIELD_LIGHT,
    FPS,
    GOAL_X,
    GOAL_Y,
    GREEN,
    KEEPER_START_X,
    KEEPER_START_Y,
    PANEL_BG,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SKY_BOTTOM,
    SKY_TOP,
    STADIUM_DARK,
    STADIUM_LIGHT,
    TOTAL_ROUNDS,
    WHITE,
    YELLOW,
)
from ui import draw_final_screen, draw_help, draw_result_message, draw_score_panel, draw_text


class Game:
    """
    Главный класс игры.

    Состояния:
    - aiming: игрок выбирает направление удара;
    - animation: проигрывается короткая анимация удара;
    - result: показывается результат удара;
    - finished: игра завершена.
    """

    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Симулятор пенальти")

        self.clock = pygame.time.Clock()

        self.font = pygame.font.SysFont("verdana", 26, bold=True)
        self.small_font = pygame.font.SysFont("verdana", 18)
        self.big_font = pygame.font.SysFont("verdana", 42, bold=True)

        self.assets = AssetStore(Path(__file__).resolve().parent)

        self.goal = Goal(self.assets)
        self.ball = Ball(BALL_START_X, BALL_START_Y, self.assets)
        self.player = Player(BALL_START_X - 170, BALL_START_Y + 6, self.assets)
        self.keeper = Keeper(KEEPER_START_X, KEEPER_START_Y, self.assets)

        self.background = self.build_background()
        self.has_background_asset = self.assets.get_image("background_stadium") is not None
        self.scene_time = 0.0
        self.running = True
        self.reset_game()

    def build_background(self):
        """Собирает сцену: использует стадионный PNG, если он есть, иначе procedural fallback."""
        background_asset = self.assets.get_image("background_stadium")
        if background_asset is not None:
            return pygame.transform.smoothscale(background_asset, (SCREEN_WIDTH, SCREEN_HEIGHT))

        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        for y in range(SCREEN_HEIGHT):
            progress = y / SCREEN_HEIGHT
            color = (
                int(SKY_TOP[0] + (SKY_BOTTOM[0] - SKY_TOP[0]) * progress),
                int(SKY_TOP[1] + (SKY_BOTTOM[1] - SKY_TOP[1]) * progress),
                int(SKY_TOP[2] + (SKY_BOTTOM[2] - SKY_TOP[2]) * progress),
            )
            pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y))

        stadium_layers = [
            ((0, 118), (SCREEN_WIDTH, 118), (855, 212), (145, 212), STADIUM_DARK),
            ((0, 150), (SCREEN_WIDTH, 150), (840, 246), (160, 246), STADIUM_LIGHT),
        ]
        for points in stadium_layers:
            color = points[-1]
            pygame.draw.polygon(surface, color, points[:-1])

        for x in range(60, SCREEN_WIDTH, 94):
            for y in range(132, 224, 18):
                radius = 3 if (x + y) % 2 == 0 else 2
                glow = (230, 236, 255) if y < 170 else (185, 202, 220)
                pygame.draw.circle(surface, glow, (x, y), radius)

        light_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        for center_x in (150, 360, 650, 860):
            points = [(center_x - 70, 0), (center_x + 70, 0), (center_x + 160, 430), (center_x - 160, 430)]
            pygame.draw.polygon(light_surface, (255, 246, 208, 28), points)
        surface.blit(light_surface, (0, 0))

        return surface

    def reset_game(self):
        """Начинает игру заново."""
        self.round_number = 1
        self.score = {
            "goal": 0,
            "save": 0,
            "miss": 0,
            "post": 0,
        }
        self.selected_zone = None
        self.hover_zone = None
        self.last_result = None
        self.state = "aiming"
        self.animation_timer = 0.0
        self.result_intro = 1.0
        self.shot_started = False
        self.impact_triggered = False
        self.goal_shake = 0.0
        self.screen_flash = 0.0
        self.shot_target = None
        self.ball.reset()
        self.player.reset()
        self.keeper.reset()

    def handle_events(self):
        """Обрабатывает клавиатуру и мышь."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False

                if event.key == pygame.K_r:
                    self.reset_game()

                if self.state == "aiming":
                    self.handle_aiming_key(event.key)

                elif self.state == "result" and event.key == pygame.K_SPACE:
                    self.next_round()

                elif self.state == "finished" and event.key == pygame.K_r:
                    self.reset_game()

            if event.type == pygame.MOUSEMOTION and self.state == "aiming":
                self.update_hover_zone(event.pos)

            if event.type == pygame.MOUSEBUTTONDOWN and self.state == "aiming":
                self.handle_mouse_click(event.pos)

    def update_hover_zone(self, pos):
        """Подсвечивает зону ворот под курсором."""
        self.hover_zone = None
        for zone, rect in self.goal.zone_rects.items():
            if rect.collidepoint(pos):
                self.hover_zone = zone
                break

    def handle_aiming_key(self, key):
        """Выбор зоны клавишами 1-9."""
        key_to_zone = {
            pygame.K_1: 1,
            pygame.K_2: 2,
            pygame.K_3: 3,
            pygame.K_4: 4,
            pygame.K_5: 5,
            pygame.K_6: 6,
            pygame.K_7: 7,
            pygame.K_8: 8,
            pygame.K_9: 9,
        }

        if key in key_to_zone:
            self.make_shot(key_to_zone[key])

    def handle_mouse_click(self, pos):
        """Выбор зоны кликом мыши по воротам."""
        for zone, rect in self.goal.zone_rects.items():
            if rect.collidepoint(pos):
                self.make_shot(zone)
                return

    def get_visual_target(self, zone, result, keeper_zone):
        """Подбирает визуальную точку полёта без изменения игровой механики."""
        rect = self.goal.zone_rects[zone]
        center = pygame.Vector2(rect.center)

        if result == "miss":
            side_offset = -110 if zone in (1, 4, 7) else 110 if zone in (3, 6, 9) else 0
            up_offset = -125 if zone in (1, 2, 3) else -35 if zone in (4, 5, 6) else 42
            return center + pygame.Vector2(side_offset, up_offset)

        if result == "post":
            if zone in (1, 4, 7):
                return pygame.Vector2(rect.left + 8, rect.centery - 8)
            if zone in (3, 6, 9):
                return pygame.Vector2(rect.right - 8, rect.centery - 8)
            return pygame.Vector2(rect.centerx, rect.top + 10)

        if result == "save":
            keeper_target = pygame.Vector2(get_zone_center(keeper_zone))
            return center.lerp(keeper_target, 0.45) + pygame.Vector2(0, 12)

        return center

    def make_shot(self, zone):
        """Выполняет удар по выбранной зоне."""
        self.selected_zone = zone
        self.hover_zone = zone
        self.last_result = calculate_shot_result(zone, difficulty="normal")
        self.score[self.last_result["result"]] += 1

        self.player.start_kick(zone)
        self.keeper.queue_dive(self.last_result["keeper_zone"])
        self.ball.reset()

        self.shot_target = self.get_visual_target(zone, self.last_result["result"], self.last_result["keeper_zone"])
        self.animation_timer = 0.0
        self.shot_started = False
        self.impact_triggered = False
        self.goal_shake = 0.0
        self.screen_flash = 0.0
        self.state = "animation"

    def next_round(self):
        """Переход к следующему раунду или финальному экрану."""
        if self.round_number >= TOTAL_ROUNDS:
            self.state = "finished"
            self.result_intro = 0.0
            return

        self.round_number += 1
        self.selected_zone = None
        self.hover_zone = None
        self.last_result = None
        self.animation_timer = 0.0
        self.result_intro = 1.0
        self.shot_started = False
        self.impact_triggered = False
        self.goal_shake = 0.0
        self.screen_flash = 0.0
        self.shot_target = None
        self.ball.reset()
        self.player.reset()
        self.keeper.reset()
        self.state = "aiming"

    def update(self, dt):
        """Обновляет игровые объекты и визуальные таймеры."""
        self.scene_time += dt
        self.goal_shake = max(0.0, self.goal_shake - dt * 3.8)
        self.screen_flash = max(0.0, self.screen_flash - dt * 2.4)

        self.player.update(dt)
        self.keeper.update(dt)

        if self.state == "animation":
            self.animation_timer += dt

            if self.animation_timer >= 0.08 and not self.keeper.dive_started:
                self.keeper.start_dive()

            if self.animation_timer >= 0.18 and not self.shot_started and self.shot_target is not None:
                self.ball.shoot_to(self.shot_target, self.last_result["result"])
                self.shot_started = True

            if self.shot_started:
                self.ball.update(dt)

                if not self.impact_triggered:
                    progress = self.ball.flight_progress
                    result = self.last_result["result"]

                    if result == "post" and progress >= 0.88:
                        self.goal_shake = 1.0
                        self.screen_flash = 0.4
                        self.impact_triggered = True
                    elif result == "save" and progress >= 0.76:
                        self.goal_shake = 0.35
                        self.screen_flash = 0.22
                        self.impact_triggered = True
                    elif result == "goal" and progress >= 0.96:
                        self.screen_flash = 0.1
                        self.impact_triggered = True
                    elif result == "miss" and progress >= 0.94:
                        self.impact_triggered = True

                if not self.ball.is_moving:
                    self.state = "result"
                    self.result_intro = 0.0

        elif self.state == "result":
            self.result_intro = min(1.0, self.result_intro + dt * 3.2)

        elif self.state == "finished":
            self.result_intro = min(1.0, self.result_intro + dt * 1.5)

    def draw_pitch(self):
        """Рисует ближнее поле и разметку поверх стадионного бэкграунда."""
        if self.has_background_asset:
            return

        field_layers = [
            ((0, 222), (SCREEN_WIDTH, 222), (818, 394), (182, 394), GREEN),
            ((0, 258), (SCREEN_WIDTH, 258), (802, 476), (198, 476), DARK_GREEN),
            ((0, 330), (SCREEN_WIDTH, 330), (780, 700), (220, 700), FIELD_DARK),
        ]
        for points in field_layers:
            color = points[-1]
            pygame.draw.polygon(self.screen, color, points[:-1])

        for stripe in range(8):
            progress = stripe / 8
            next_progress = (stripe + 1) / 8
            top_left = (lerp(0, 205, progress), lerp(330, 700, progress))
            top_right = (lerp(SCREEN_WIDTH, 795, progress), lerp(330, 700, progress))
            bottom_right = (lerp(SCREEN_WIDTH, 795, next_progress), lerp(330, 700, next_progress))
            bottom_left = (lerp(0, 205, next_progress), lerp(330, 700, next_progress))
            color = FIELD_LIGHT if stripe % 2 == 0 else FIELD_DARK
            pygame.draw.polygon(self.screen, color, [top_left, top_right, bottom_right, bottom_left])

        pygame.draw.line(self.screen, WHITE, (205, 394), (0, SCREEN_HEIGHT), 4)
        pygame.draw.line(self.screen, WHITE, (795, 394), (SCREEN_WIDTH, SCREEN_HEIGHT), 4)
        pygame.draw.polygon(self.screen, WHITE, [(298, 350), (702, 350), (654, 448), (346, 448)], 3)
        pygame.draw.arc(self.screen, WHITE, pygame.Rect(384, 444, 232, 108), math.pi * 0.06, math.pi * 0.94, 3)
        pygame.draw.circle(self.screen, WHITE, (SCREEN_WIDTH // 2, 535), 5)

        penalty_arc = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.ellipse(penalty_arc, (255, 255, 255, 32), pygame.Rect(250, 432, 500, 170), 2)
        self.screen.blit(penalty_arc, (0, 0))

    def draw_field(self):
        """Рисует сцену стадиона и живые световые акценты поверх неё."""
        self.screen.blit(self.background, (0, 0))
        self.draw_pitch()

        pulse = (math.sin(self.scene_time * 1.2) + 1) / 2
        atmosphere = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.ellipse(
            atmosphere,
            (255, 236, 190, 18 + int(18 * pulse)),
            pygame.Rect(240, 58, 520, 190),
        )
        pygame.draw.ellipse(
            atmosphere,
            (18, 26, 44, 34),
            pygame.Rect(-40, 230, SCREEN_WIDTH + 80, 430),
        )
        self.screen.blit(atmosphere, (0, 0))

    def draw_shot_prompt(self):
        """Подпись на этапе выбора направления."""
        panel = pygame.Surface((356, 84), pygame.SRCALPHA)
        pygame.draw.rect(panel, (*PANEL_BG, 176), panel.get_rect(), border_radius=24)
        pygame.draw.rect(panel, (*ACCENT_BLUE, 86), panel.get_rect(), 2, border_radius=24)
        draw_text(panel, "Выбери зону удара", self.font, WHITE, 178, 28, center=True)
        draw_text(panel, "Мышь по воротам или клавиши 1-9", self.small_font, YELLOW, 178, 58, center=True)
        self.screen.blit(panel, (580, 542))

    def draw_flash_overlay(self):
        """Короткая вспышка при ключевых событиях."""
        if self.screen_flash <= 0:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        alpha = int(70 * self.screen_flash)
        overlay.fill((255, 244, 208, alpha))
        self.screen.blit(overlay, (0, 0))

    def draw(self):
        """Рисует всё состояние игры."""
        self.draw_field()

        if self.state == "finished":
            draw_final_screen(self.screen, self.big_font, self.font, self.small_font, self.score)
            pygame.display.flip()
            return

        shake_offset = int(math.sin(self.scene_time * 48) * self.goal_shake * 7)
        pulse = (math.sin(self.scene_time * 8) + 1) / 2

        self.goal.draw_frame(
            self.screen,
            self.small_font,
            selected_zone=self.selected_zone,
            hover_zone=self.hover_zone,
            pulse=pulse,
            shake_x=shake_offset,
        )
        self.keeper.draw(self.screen)
        self.player.draw(self.screen)
        self.ball.draw(self.screen)
        self.goal.draw_overlay(self.screen, shake_x=shake_offset)

        draw_score_panel(self.screen, self.font, self.small_font, self.round_number, TOTAL_ROUNDS, self.score)

        if self.state == "aiming":
            self.draw_shot_prompt()

        if self.state == "result" and self.last_result:
            zone_text = get_zone_label(self.last_result["target_zone"])
            keeper_text = get_zone_label(self.last_result["keeper_zone"])

            draw_result_message(
                self.screen,
                self.big_font,
                self.small_font,
                self.last_result["message"],
                intro=self.result_intro,
            )

            detail_panel = pygame.Surface((540, 54), pygame.SRCALPHA)
            pygame.draw.rect(detail_panel, (*PANEL_BG, 165), detail_panel.get_rect(), border_radius=18)
            draw_text(
                detail_panel,
                f"Удар: {zone_text}. Вратарь прыгнул: {keeper_text}.",
                self.small_font,
                WHITE,
                270,
                27,
                center=True,
            )
            self.screen.blit(detail_panel, (230, 438))

        draw_help(self.screen, self.small_font)
        self.draw_flash_overlay()

        pygame.display.flip()

    def run(self):
        """Запускает игровой цикл."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            self.handle_events()
            self.update(dt)
            self.draw()

        pygame.quit()


def lerp(start: float, end: float, progress: float) -> float:
    """Локальная интерполяция для построения фона и поля."""
    return start + (end - start) * progress
