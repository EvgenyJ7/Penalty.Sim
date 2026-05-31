# entities.py
# Игровые объекты и визуальные элементы сцены.

import math

import pygame

from settings import (
    ACCENT_BLUE,
    BLACK,
    BLUE,
    DARK_GRAY,
    GOAL_HEIGHT,
    GOAL_METAL,
    GOAL_SPRITE_BOTTOM_Y,
    GOAL_SPRITE_CENTER_X,
    GOAL_SPRITE_HEIGHT,
    GOAL_SPRITE_WIDTH,
    GOAL_SHADOW,
    GOAL_WIDTH,
    GOAL_X,
    GOAL_Y,
    NET_COLOR,
    ORANGE,
    RED,
    TEXT_SOFT,
    TURF_SHADOW,
    WHITE,
    YELLOW,
)


def lerp(start: float, end: float, progress: float) -> float:
    """Линейная интерполяция между двумя значениями."""
    return start + (end - start) * progress


def ease_out_cubic(progress: float) -> float:
    """Плавное ускорение с быстрым выходом в конец траектории."""
    return 1 - pow(1 - progress, 3)


def ease_in_out_sine(progress: float) -> float:
    """Плавная синусоидальная интерполяция для анимаций персонажей."""
    return -(math.cos(math.pi * progress) - 1) / 2


def get_zone_rects():
    """
    Возвращает прямоугольники для 9 зон ворот.

    Зоны нужны и для механики выбора удара, и для мягкой подсветки при наведении.
    """
    rects = {}
    zone_width = GOAL_WIDTH // 3
    zone_height = GOAL_HEIGHT // 3

    zone = 1
    for row in range(3):
        for col in range(3):
            rects[zone] = pygame.Rect(
                GOAL_X + col * zone_width,
                GOAL_Y + row * zone_height,
                zone_width,
                zone_height,
            )
            zone += 1

    return rects


def get_zone_center(zone: int):
    """Возвращает центр выбранной зоны ворот."""
    rect = get_zone_rects()[zone]
    return rect.center


def scale_sprite(image, width: int, height: int):
    """Масштабирует спрайт в нужный размер, если изображение доступно."""
    if image is None:
        return None
    return pygame.transform.smoothscale(image, (max(1, width), max(1, height)))


def blit_bottom_center(screen, image, x: float, y: float):
    """Рисует спрайт по нижнему центру."""
    rect = image.get_rect(midbottom=(int(x), int(y)))
    screen.blit(image, rect)


class Goal:
    """Ворота с ассетами или процедурным fallback."""

    def __init__(self, assets):
        self.assets = assets
        self.rect = pygame.Rect(GOAL_X, GOAL_Y, GOAL_WIDTH, GOAL_HEIGHT)
        self.zone_rects = get_zone_rects()
        self.depth_x = 42
        self.depth_y = 30
        self.net_rows = 6
        self.net_cols = 10

    def _interpolate_point(self, point_a, point_b, progress):
        return (
            lerp(point_a[0], point_b[0], progress),
            lerp(point_a[1], point_b[1], progress),
        )

    def _draw_goal_frame_fallback(self, screen, shake_x=0):
        offset = pygame.Vector2(shake_x, 0)
        front_rect = self.rect.move(offset.x, offset.y)

        front_tl = pygame.Vector2(front_rect.topleft)
        front_tr = pygame.Vector2(front_rect.topright)
        front_bl = pygame.Vector2(front_rect.bottomleft)
        front_br = pygame.Vector2(front_rect.bottomright)

        back_offset = pygame.Vector2(self.depth_x, -self.depth_y)
        back_tl = front_tl + back_offset
        back_tr = front_tr + back_offset
        back_bl = front_bl + back_offset
        back_br = front_br + back_offset

        shadow_points = [
            (front_bl.x - 15, front_bl.y + 16),
            (front_br.x + 18, front_br.y + 16),
            (back_br.x + 52, back_br.y + 46),
            (back_bl.x - 52, back_bl.y + 46),
        ]
        pygame.draw.polygon(screen, TURF_SHADOW, shadow_points)

        right_frame = [front_tr, back_tr, back_br, front_br]
        left_frame = [front_tl, back_tl, back_bl, front_bl]
        top_frame = [front_tl, front_tr, back_tr, back_tl]

        pygame.draw.polygon(screen, GOAL_SHADOW, [(p.x, p.y) for p in left_frame])
        pygame.draw.polygon(screen, GOAL_SHADOW, [(p.x, p.y) for p in right_frame])
        pygame.draw.polygon(screen, (214, 222, 230), [(p.x, p.y) for p in top_frame])

        pygame.draw.line(screen, GOAL_METAL, front_tl, front_tr, 8)
        pygame.draw.line(screen, GOAL_METAL, front_tl, front_bl, 8)
        pygame.draw.line(screen, GOAL_METAL, front_tr, front_br, 8)
        pygame.draw.line(screen, GOAL_METAL, back_tl, back_tr, 5)
        pygame.draw.line(screen, GOAL_METAL, back_tl, back_bl, 5)
        pygame.draw.line(screen, GOAL_METAL, back_tr, back_br, 5)
        pygame.draw.line(screen, GOAL_METAL, front_tl, back_tl, 5)
        pygame.draw.line(screen, GOAL_METAL, front_tr, back_tr, 5)
        pygame.draw.line(screen, GOAL_METAL, front_bl, back_bl, 4)
        pygame.draw.line(screen, GOAL_METAL, front_br, back_br, 4)

    def _draw_goal_net_fallback(self, screen, shake_x=0):
        offset = pygame.Vector2(shake_x, 0)
        front_rect = self.rect.move(offset.x, offset.y)

        front_tl = pygame.Vector2(front_rect.topleft)
        front_tr = pygame.Vector2(front_rect.topright)
        front_bl = pygame.Vector2(front_rect.bottomleft)
        front_br = pygame.Vector2(front_rect.bottomright)

        back_offset = pygame.Vector2(self.depth_x, -self.depth_y)
        back_tl = front_tl + back_offset
        back_tr = front_tr + back_offset
        back_bl = front_bl + back_offset
        back_br = front_br + back_offset

        net_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        for row in range(self.net_rows + 1):
            progress = row / self.net_rows
            left = self._interpolate_point(front_tl, back_tl, progress)
            right = self._interpolate_point(front_tr, back_tr, progress)
            left_bottom = self._interpolate_point(front_bl, back_bl, progress)
            right_bottom = self._interpolate_point(front_br, back_br, progress)

            pygame.draw.line(net_surface, (*NET_COLOR, 95), left, right, 1)
            pygame.draw.line(net_surface, (*NET_COLOR, 90), left_bottom, right_bottom, 1)

        for col in range(self.net_cols + 1):
            progress = col / self.net_cols
            top_front = self._interpolate_point(front_tl, front_tr, progress)
            bottom_front = self._interpolate_point(front_bl, front_br, progress)
            top_back = self._interpolate_point(back_tl, back_tr, progress)
            bottom_back = self._interpolate_point(back_bl, back_br, progress)

            pygame.draw.line(net_surface, (*NET_COLOR, 100), top_front, top_back, 1)
            pygame.draw.line(net_surface, (*NET_COLOR, 75), bottom_front, bottom_back, 1)

        screen.blit(net_surface, (0, 0))

    def _draw_zone_overlay(self, screen, font, selected_zone=None, hover_zone=None, pulse=0.0, shake_x=0):
        zone_surface = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        label_alpha = 85
        for zone, rect in self.zone_rects.items():
            draw_rect = rect.move(shake_x, 0)
            base_alpha = 28
            border_alpha = 38

            if hover_zone == zone:
                base_alpha = 54
                border_alpha = 92
            if selected_zone == zone:
                extra = int(45 + 35 * pulse)
                base_alpha = 78 + extra
                border_alpha = 150 + int(70 * pulse)

            pygame.draw.rect(zone_surface, (90, 162, 255, base_alpha), draw_rect, border_radius=10)
            pygame.draw.rect(zone_surface, (200, 228, 255, border_alpha), draw_rect, 2, border_radius=10)

            label = font.render(str(zone), True, TEXT_SOFT)
            label.set_alpha(label_alpha if selected_zone != zone else 180)
            label_rect = label.get_rect(center=draw_rect.center)
            zone_surface.blit(label, label_rect)

        screen.blit(zone_surface, (0, 0))

    def draw_frame(self, screen, font, selected_zone=None, hover_zone=None, pulse=0.0, shake_x=0):
        """Рисует каркас ворот и интерактивную сетку зон под персонажами."""
        frame_asset = self.assets.get_image("goal_frame")
        if frame_asset is not None:
            scaled = scale_sprite(frame_asset, GOAL_SPRITE_WIDTH, GOAL_SPRITE_HEIGHT)
            blit_bottom_center(screen, scaled, GOAL_SPRITE_CENTER_X + shake_x, GOAL_SPRITE_BOTTOM_Y)
        else:
            self._draw_goal_frame_fallback(screen, shake_x=shake_x)

        self._draw_zone_overlay(
            screen,
            font,
            selected_zone=selected_zone,
            hover_zone=hover_zone,
            pulse=pulse,
            shake_x=shake_x,
        )

    def draw_overlay(self, screen, shake_x=0):
        """Рисует сетку только в procedural fallback-режиме без ассета ворот."""
        if self.assets.get_image("goal_frame") is not None:
            return
        self._draw_goal_net_fallback(screen, shake_x=shake_x)


class Ball:
    """Мяч с дугой полёта, масштабированием и опциональным sprite-рендером."""

    def __init__(self, x, y, assets):
        self.assets = assets
        self.start_pos = pygame.Vector2(x, y)
        self.pos = pygame.Vector2(x, y)
        self.ground_pos = pygame.Vector2(x, y)
        self.target_pos = pygame.Vector2(x, y)
        self.base_radius = 16
        self.radius = self.base_radius
        self.is_moving = False
        self.flight_progress = 0.0
        self.flight_time = 0.0
        self.flight_duration = 0.52
        self.outcome = "idle"
        self.arc_height = 140

    def reset(self):
        self.pos = self.start_pos.copy()
        self.ground_pos = self.start_pos.copy()
        self.target_pos = self.start_pos.copy()
        self.radius = self.base_radius
        self.is_moving = False
        self.flight_progress = 0.0
        self.flight_time = 0.0
        self.outcome = "idle"

    def shoot_to(self, target, outcome="goal"):
        self.target_pos = pygame.Vector2(target)
        self.ground_pos = self.start_pos.copy()
        self.flight_progress = 0.0
        self.flight_time = 0.0
        self.is_moving = True
        self.outcome = outcome

        distance = self.start_pos.distance_to(self.target_pos)
        self.flight_duration = max(0.38, min(0.62, distance / 900))

        if outcome == "miss":
            self.arc_height = 168
        elif outcome == "post":
            self.arc_height = 152
        else:
            self.arc_height = 136

    def update(self, dt):
        if not self.is_moving:
            return

        self.flight_time += dt
        self.flight_progress = min(1.0, self.flight_time / self.flight_duration)
        eased = ease_out_cubic(self.flight_progress)

        self.ground_pos = self.start_pos.lerp(self.target_pos, eased)
        arc = math.sin(math.pi * self.flight_progress) * self.arc_height
        self.pos.x = self.ground_pos.x
        self.pos.y = self.ground_pos.y - arc
        self.radius = max(7, int(self.base_radius * lerp(1.0, 0.55, eased)))

        if self.flight_progress >= 1.0:
            self.pos = self.target_pos.copy()
            self.ground_pos = self.target_pos.copy()
            self.is_moving = False

    def draw(self, screen):
        shadow_width = int(self.radius * 2.2 * (1.15 - 0.4 * self.flight_progress))
        shadow_height = int(self.radius * 0.78)
        shadow_rect = pygame.Rect(0, 0, shadow_width, shadow_height)
        shadow_rect.center = (int(self.ground_pos.x), int(self.ground_pos.y + self.radius + 5))
        pygame.draw.ellipse(screen, (18, 34, 24), shadow_rect)

        ball_asset = self.assets.get_image("ball")
        if ball_asset is not None:
            size = int(self.radius * 2.25)
            scaled = scale_sprite(ball_asset, size, size)
            rect = scaled.get_rect(center=(int(self.pos.x), int(self.pos.y)))
            screen.blit(scaled, rect)
            return

        center = (int(self.pos.x), int(self.pos.y))
        pygame.draw.circle(screen, WHITE, center, self.radius)
        pygame.draw.circle(screen, BLACK, center, self.radius, 2)

        panel_radius = max(4, self.radius // 3)
        for angle in (18, 90, 162, 234, 306):
            rad = math.radians(angle + self.flight_progress * 140)
            px = int(center[0] + math.cos(rad) * panel_radius)
            py = int(center[1] + math.sin(rad) * panel_radius)
            pygame.draw.circle(screen, BLACK, (px, py), max(2, self.radius // 6), 1)

        highlight = pygame.Rect(0, 0, int(self.radius * 0.9), int(self.radius * 0.55))
        highlight.center = (center[0] - self.radius // 3, center[1] - self.radius // 3)
        pygame.draw.ellipse(screen, (255, 255, 255, 170), highlight)


class Player:
    """Игрок с короткой фазой разбега и удара, поддерживает sprites."""

    def __init__(self, x, y, assets):
        self.assets = assets
        self.base_x = x
        self.base_y = y
        self.kick_progress = 0.0
        self.kick_active = False
        self.target_zone = 5

    def reset(self):
        self.kick_progress = 0.0
        self.kick_active = False
        self.target_zone = 5

    def start_kick(self, zone: int):
        self.kick_progress = 0.0
        self.kick_active = True
        self.target_zone = zone

    def update(self, dt):
        if not self.kick_active:
            return

        self.kick_progress = min(1.0, self.kick_progress + dt / 0.34)
        if self.kick_progress >= 1.0:
            self.kick_active = False

    def draw(self, screen):
        progress = ease_in_out_sine(self.kick_progress) if self.kick_progress > 0 else 0.0
        attack_frame = math.sin(progress * math.pi)
        body_x = self.base_x + lerp(0, 18, progress)
        body_y = self.base_y - lerp(0, 8, progress)
        lean = lerp(0, 12, progress)

        shadow_rect = pygame.Rect(0, 0, 92, 22)
        shadow_rect.center = (int(body_x - 8), int(self.base_y + 56))
        pygame.draw.ellipse(screen, (18, 30, 22), shadow_rect)

        idle_asset = self.assets.get_image("player_idle")
        kick_asset = self.assets.get_image("player_kick")
        sprite = kick_asset if progress > 0.18 and kick_asset is not None else idle_asset
        if sprite is not None:
            width = int(176 + 18 * progress)
            height = int(176 + 18 * progress)
            scaled = scale_sprite(sprite, width, height)
            blit_bottom_center(screen, scaled, body_x, body_y + 58)
            return

        head_center = (int(body_x - lean * 0.2), int(body_y - 70))
        shoulder = pygame.Vector2(body_x - lean * 0.4, body_y - 42)
        hip = pygame.Vector2(body_x + lean * 0.2, body_y + 18)

        left_hand = shoulder + pygame.Vector2(-28, 15 - 10 * progress)
        right_hand = shoulder + pygame.Vector2(34 + 6 * progress, 8 - 16 * progress)
        plant_foot = hip + pygame.Vector2(-20, 48)
        kick_foot = hip + pygame.Vector2(32 + 26 * attack_frame, 40 - 34 * attack_frame)

        pygame.draw.circle(screen, ORANGE, head_center, 18)
        pygame.draw.circle(screen, (60, 42, 28), (head_center[0], head_center[1] - 5), 16)

        pygame.draw.line(screen, BLUE, shoulder, hip, 12)
        pygame.draw.line(screen, BLUE, shoulder, left_hand, 7)
        pygame.draw.line(screen, BLUE, shoulder, right_hand, 7)
        pygame.draw.line(screen, DARK_GRAY, hip, plant_foot, 8)
        pygame.draw.line(screen, DARK_GRAY, hip, kick_foot, 8)

        pygame.draw.circle(screen, WHITE, (int(plant_foot.x), int(plant_foot.y)), 6)
        pygame.draw.circle(screen, WHITE, (int(kick_foot.x), int(kick_foot.y)), 6)


class Keeper:
    """Вратарь с плавным движением и поддержкой разных поз-сохранений."""

    def __init__(self, x, y, assets):
        self.assets = assets
        self.start_pos = pygame.Vector2(x, y)
        self.pos = pygame.Vector2(x, y)
        self.target_pos = pygame.Vector2(x, y)
        self.target_zone = 5
        self.dive_progress = 0.0
        self.is_diving = False
        self.dive_started = False
        self.dive_direction = 0
        self.reach_height = 0

    def reset(self):
        self.pos = self.start_pos.copy()
        self.target_pos = self.start_pos.copy()
        self.target_zone = 5
        self.dive_progress = 0.0
        self.is_diving = False
        self.dive_started = False
        self.dive_direction = 0
        self.reach_height = 0

    def queue_dive(self, zone: int):
        self.target_zone = zone
        center = pygame.Vector2(get_zone_center(zone))
        self.target_pos = pygame.Vector2(center.x, center.y + 16)
        self.dive_started = False
        self.is_diving = False
        self.dive_progress = 0.0

        if zone in (1, 4, 7):
            self.dive_direction = -1
        elif zone in (3, 6, 9):
            self.dive_direction = 1
        else:
            self.dive_direction = 0

        if zone in (1, 2, 3):
            self.reach_height = -26
        elif zone in (7, 8, 9):
            self.reach_height = 22
        else:
            self.reach_height = 0

    def start_dive(self):
        self.dive_started = True
        self.is_diving = True
        self.dive_progress = 0.0

    def update(self, dt):
        if not self.is_diving:
            return

        self.dive_progress = min(1.0, self.dive_progress + dt / 0.4)
        eased = ease_out_cubic(self.dive_progress)
        self.pos = self.start_pos.lerp(self.target_pos, eased)

        if self.dive_progress >= 1.0:
            self.is_diving = False

    def _choose_sprite(self):
        if not self.dive_started or self.dive_progress < 0.14:
            return self.assets.get_image("keeper_center")

        if self.dive_direction < 0:
            return self.assets.get_image("keeper_dive_left") or self.assets.get_image("keeper_center")
        if self.dive_direction > 0:
            return self.assets.get_image("keeper_dive_right") or self.assets.get_image("keeper_center")
        return self.assets.get_image("keeper_center")

    def draw(self, screen):
        progress = ease_out_cubic(self.dive_progress) if self.dive_started else 0.0
        horizontal_shift = self.dive_direction * 32 * progress
        jump = 18 * math.sin(progress * math.pi)
        torso_center = pygame.Vector2(self.pos.x + horizontal_shift * 0.2, self.pos.y - jump)
        shoulder = torso_center + pygame.Vector2(0, -18)
        hip = torso_center + pygame.Vector2(0, 28)

        shadow_rect = pygame.Rect(0, 0, int(86 + 22 * progress), int(18 + 6 * progress))
        shadow_rect.center = (int(self.pos.x + horizontal_shift * 0.35), int(self.start_pos.y + 68))
        pygame.draw.ellipse(screen, (16, 34, 26), shadow_rect)

        sprite = self._choose_sprite()
        if sprite is not None:
            width = 180 if self.dive_direction == 0 else 238
            width += int(18 * progress)
            height = 180 if self.dive_direction == 0 else 196
            scaled = scale_sprite(sprite, width, height)
            blit_bottom_center(screen, scaled, torso_center.x, torso_center.y + 78)
            return

        arm_spread = 32 + 46 * progress
        left_hand = shoulder + pygame.Vector2(-arm_spread + horizontal_shift * 0.2, -10 + self.reach_height)
        right_hand = shoulder + pygame.Vector2(arm_spread + horizontal_shift * 0.2, -10 + self.reach_height)

        left_foot = hip + pygame.Vector2(-22 - 10 * progress, 34 + 10 * progress)
        right_foot = hip + pygame.Vector2(22 + 10 * progress, 34 + 10 * progress)

        torso_rect = pygame.Rect(0, 0, 58, 78)
        torso_rect.center = (int(torso_center.x), int(torso_center.y))
        pygame.draw.rect(screen, RED, torso_rect, border_radius=16)
        pygame.draw.rect(screen, YELLOW, torso_rect, 2, border_radius=16)

        head_center = (int(shoulder.x), int(shoulder.y - 30))
        pygame.draw.circle(screen, ORANGE, head_center, 17)
        pygame.draw.circle(screen, (92, 56, 36), (head_center[0], head_center[1] - 4), 14)

        pygame.draw.line(screen, RED, shoulder, left_hand, 8)
        pygame.draw.line(screen, RED, shoulder, right_hand, 8)
        pygame.draw.line(screen, BLACK, hip, left_foot, 8)
        pygame.draw.line(screen, BLACK, hip, right_foot, 8)

        glove_size = 8 + int(3 * progress)
        pygame.draw.circle(screen, ACCENT_BLUE, (int(left_hand.x), int(left_hand.y)), glove_size)
        pygame.draw.circle(screen, ACCENT_BLUE, (int(right_hand.x), int(right_hand.y)), glove_size)
