# mechanics.py
# Здесь находится основная логика расчёта результата удара.

import random


# 9 зон ворот.
# Нумерация соответствует клавишам:
# 1 2 3
# 4 5 6
# 7 8 9
ZONES = {
    1: "верхний левый угол",
    2: "верх по центру",
    3: "верхний правый угол",
    4: "средний левый угол",
    5: "центр",
    6: "средний правый угол",
    7: "нижний левый угол",
    8: "низ по центру",
    9: "нижний правый угол",
}

# Крайние зоны: туда бить выгодно, но сложнее попасть точно.
CORNER_ZONES = {1, 3, 4, 6, 7, 9}

# Самые опасные зоны около штанг и перекладины.
POST_RISK_ZONES = {1, 3, 7, 9}


def is_corner_zone(zone: int) -> bool:
    """Проверяет, является ли зона угловой/крайней."""
    return zone in CORNER_ZONES


def choose_keeper_zone(difficulty: str) -> int:
    """
    Вратарь выбирает зону прыжка.

    В простой версии это случайный выбор.
    Сложность влияет не на выбор зоны, а на шанс сейва при совпадении направления.
    """
    return random.randint(1, 9)


def calculate_shot_result(target_zone: int, difficulty: str = "normal") -> dict:
    """
    Рассчитывает результат удара.

    Возможные результаты:
    - goal: гол
    - save: сейв
    - miss: мимо
    - post: штанга/перекладина

    Возвращает словарь с подробностями, чтобы игра могла показать текст и анимацию.
    """
    keeper_zone = choose_keeper_zone(difficulty)

    # Базовые вероятности.
    # Они специально простые, чтобы проект был понятен при защите.
    if target_zone in POST_RISK_ZONES:
        miss_chance = 0.20
        post_chance = 0.14
    elif target_zone in CORNER_ZONES:
        miss_chance = 0.14
        post_chance = 0.07
    else:
        miss_chance = 0.06
        post_chance = 0.02

    # Сложность влияет на шанс сейва.
    if difficulty == "easy":
        save_chance_if_guessed = 0.45
    elif difficulty == "hard":
        save_chance_if_guessed = 0.80
    else:
        save_chance_if_guessed = 0.65

    roll = random.random()

    # Сначала проверяем неточность удара.
    if roll < miss_chance:
        return {
            "result": "miss",
            "message": "Мимо ворот!",
            "target_zone": target_zone,
            "keeper_zone": keeper_zone,
        }

    # Затем проверяем попадание в каркас.
    if roll < miss_chance + post_chance:
        return {
            "result": "post",
            "message": "Штанга или перекладина!",
            "target_zone": target_zone,
            "keeper_zone": keeper_zone,
        }

    # Если удар в створ, проверяем действие вратаря.
    keeper_guessed = keeper_zone == target_zone

    if keeper_guessed and random.random() < save_chance_if_guessed:
        return {
            "result": "save",
            "message": "Сейв вратаря!",
            "target_zone": target_zone,
            "keeper_zone": keeper_zone,
        }

    return {
        "result": "goal",
        "message": "ГОЛ!",
        "target_zone": target_zone,
        "keeper_zone": keeper_zone,
    }


def get_zone_label(zone: int) -> str:
    """Возвращает человекочитаемое название зоны."""
    return ZONES.get(zone, "неизвестная зона")
