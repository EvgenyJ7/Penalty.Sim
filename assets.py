# assets.py
# Загрузка и реестр графических ассетов с безопасным fallback.

from pathlib import Path
from typing import Union

import pygame


ASSET_PATHS = {
    "background_stadium": "assets/backgrounds/stadium_backdrop.png",
    "goal_frame": "assets/goal/goal_frame.png",
    "player_idle": "assets/player/player_idle.png",
    "player_kick": "assets/player/player_kick.png",
    "keeper_center": "assets/keeper/keeper_center.png",
    "keeper_dive_left": "assets/keeper/keeper_dive_left.png",
    "keeper_dive_right": "assets/keeper/keeper_dive_right.png",
    "ball": "assets/ball/ball.png",
}


class AssetStore:
    """Загружает PNG-ассеты, но не ломает игру, если файла ещё нет."""

    def __init__(self, root_path: Union[str, Path]):
        self.root_path = Path(root_path)
        self.images = {}

    def asset_file(self, key: str) -> Path:
        return self.root_path / ASSET_PATHS[key]

    def load_image(self, key: str):
        path = self.asset_file(key)
        if not path.exists():
            self.images[key] = None
            return None

        try:
            image = pygame.image.load(path.as_posix())
            if image.get_alpha() is not None:
                image = image.convert_alpha()
            else:
                image = image.convert()
        except pygame.error:
            image = None

        self.images[key] = image
        return image

    def get_image(self, key: str):
        if key not in self.images:
            return self.load_image(key)
        return self.images[key]
