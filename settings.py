# settings.py
# Общие настройки игры: размеры окна, цвета, параметры раундов.

SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

TOTAL_ROUNDS = 5

# Цвета RGB
SKY_TOP = (20, 34, 62)
SKY_BOTTOM = (86, 136, 178)
STADIUM_DARK = (30, 45, 64)
STADIUM_LIGHT = (72, 95, 118)
GREEN = (48, 142, 78)
FIELD_LIGHT = (72, 166, 92)
FIELD_DARK = (44, 122, 68)
DARK_GREEN = (28, 92, 56)
WHITE = (245, 245, 245)
BLACK = (20, 20, 20)
RED = (215, 72, 72)
BLUE = (72, 124, 235)
YELLOW = (244, 208, 84)
GRAY = (150, 150, 150)
DARK_GRAY = (62, 68, 78)
ORANGE = (230, 154, 88)
NET_COLOR = (210, 226, 238)
GOAL_METAL = (236, 240, 245)
GOAL_SHADOW = (120, 136, 148)
TURF_SHADOW = (19, 55, 36)
PANEL_BG = (11, 18, 28)
PANEL_BORDER = (255, 255, 255)
ACCENT_BLUE = (102, 196, 255)
ACCENT_GOLD = (255, 214, 92)
TEXT_SOFT = (218, 230, 240)

# Интерактивная область ворот: по ней выбирается зона удара и в неё летит мяч.
GOAL_X = 285
GOAL_Y = 244
GOAL_WIDTH = 430
GOAL_HEIGHT = 170

# Размер и привязка спрайта ворот. Они отдельно от hitbox, потому что у PNG есть поля.
GOAL_SPRITE_WIDTH = 608
GOAL_SPRITE_HEIGHT = 367
GOAL_SPRITE_CENTER_X = SCREEN_WIDTH // 2
GOAL_SPRITE_BOTTOM_Y = 482

# Позиции игрока и мяча
BALL_START_X = SCREEN_WIDTH // 2
BALL_START_Y = 585

KEEPER_START_X = SCREEN_WIDTH // 2
KEEPER_START_Y = 380
