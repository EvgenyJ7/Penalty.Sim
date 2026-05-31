# ui.py
# Вспомогательные функции для интерфейса и экранных оверлеев.

import pygame

from settings import ACCENT_BLUE, ACCENT_GOLD, PANEL_BG, PANEL_BORDER, TEXT_SOFT, WHITE, YELLOW


def draw_text(screen, text, font, color, x, y, center=False):
    """Рисует текст на экране."""
    surface = font.render(text, True, color)
    rect = surface.get_rect()

    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)

    screen.blit(surface, rect)


def draw_score_panel(screen, font, small_font, round_number, total_rounds, score):
    """Компактная верхняя панель со счётом и раундом."""
    panel = pygame.Surface((760, 78), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*PANEL_BG, 205), panel.get_rect(), border_radius=24)
    pygame.draw.rect(panel, (*PANEL_BORDER, 42), panel.get_rect(), 2, border_radius=24)

    round_pill = pygame.Rect(18, 18, 144, 42)
    pygame.draw.rect(panel, (*ACCENT_BLUE, 180), round_pill, border_radius=20)
    draw_text(panel, f"Раунд {round_number}/{total_rounds}", small_font, (10, 22, 36), 90, 39, center=True)

    labels = [
        ("Голы", score["goal"], WHITE),
        ("Сейвы", score["save"], TEXT_SOFT),
        ("Мимо", score["miss"], TEXT_SOFT),
        ("Каркас", score["post"], YELLOW),
    ]

    start_x = 210
    for label, value, color in labels:
        draw_text(panel, label, small_font, TEXT_SOFT, start_x, 14)
        draw_text(panel, str(value), font, color, start_x, 34)
        start_x += 132

    screen.blit(panel, (120, 18))


def draw_help(screen, font):
    """Подсказка по управлению на нижней плашке."""
    panel = pygame.Surface((860, 48), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*PANEL_BG, 170), panel.get_rect(), border_radius=18)
    pygame.draw.rect(panel, (*PANEL_BORDER, 34), panel.get_rect(), 1, border_radius=18)
    draw_text(
        panel,
        "Мышь или 1-9 для удара. SPACE — следующий раунд. R — заново. ESC — выход.",
        font,
        TEXT_SOFT,
        430,
        24,
        center=True,
    )
    screen.blit(panel, (70, 634))


def draw_result_message(screen, big_font, small_font, message, hint="Нажми SPACE для следующего раунда", intro=1.0):
    """Сообщение после удара с мягким появлением."""
    width = int(520 + 40 * intro)
    height = 132
    card = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(card, (*PANEL_BG, 228), card.get_rect(), border_radius=24)
    pygame.draw.rect(card, (*ACCENT_GOLD, 210), card.get_rect(), 3, border_radius=24)

    glow_rect = pygame.Rect(22, 18, width - 44, height - 36)
    pygame.draw.rect(card, (255, 255, 255, 18), glow_rect, border_radius=18)

    draw_text(card, message, big_font, ACCENT_GOLD, width // 2, 44, center=True)
    draw_text(card, hint, small_font, WHITE, width // 2, 92, center=True)

    offset_y = int(6 * (1 - intro))
    screen.blit(card, (500 - width // 2, 292 + offset_y))


def draw_final_screen(screen, big_font, font, small_font, score):
    """Финальный экран в стиле стадионной карточки."""
    overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    overlay.fill((7, 12, 22, 156))
    screen.blit(overlay, (0, 0))

    card = pygame.Surface((560, 400), pygame.SRCALPHA)
    pygame.draw.rect(card, (*PANEL_BG, 232), card.get_rect(), border_radius=30)
    pygame.draw.rect(card, (*PANEL_BORDER, 38), card.get_rect(), 2, border_radius=30)
    pygame.draw.rect(card, (*ACCENT_BLUE, 80), pygame.Rect(22, 22, 516, 72), border_radius=24)

    draw_text(card, "Серия завершена", big_font, WHITE, 280, 58, center=True)

    rows = [
        ("Голы", score["goal"], WHITE),
        ("Сейвы", score["save"], TEXT_SOFT),
        ("Мимо", score["miss"], TEXT_SOFT),
        ("Каркас", score["post"], YELLOW),
    ]
    y = 130
    for label, value, color in rows:
        draw_text(card, label, font, TEXT_SOFT, 72, y)
        draw_text(card, str(value), font, color, 470, y, center=True)
        pygame.draw.line(card, (255, 255, 255, 22), (72, y + 34), (490, y + 34), 1)
        y += 58

    if score["goal"] >= 4:
        grade = "Отличная серия пенальти!"
    elif score["goal"] >= 2:
        grade = "Неплохой результат."
    else:
        grade = "Можно потренироваться ещё."

    draw_text(card, grade, font, ACCENT_GOLD, 280, 328, center=True)
    draw_text(card, "R — новая игра   |   ESC — выход", small_font, TEXT_SOFT, 280, 362, center=True)

    screen.blit(card, (220, 150))
