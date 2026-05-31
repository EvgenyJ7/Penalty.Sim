# Asset Guide

Игра уже умеет автоматически подхватывать PNG-ассеты из папки `assets/`.
Если какого-то файла нет, используется текущий процедурный fallback.

После того как положишь изображения в нужные пути, достаточно перезапустить игру.

## Структура папок

```text
assets/
  backgrounds/
    stadium_backdrop.png
  goal/
    goal_frame.png
  player/
    player_idle.png
    player_kick.png
  keeper/
    keeper_center.png
    keeper_dive_left.png
    keeper_dive_right.png
  ball/
    ball.png
```

## Требования к файлам

- `assets/backgrounds/stadium_backdrop.png`
  - `PNG`, рекомендованный размер `2000x1400`
  - можно без прозрачности
  - не рисовать ворота, игроков, мяч, текст и UI

- `assets/goal/goal_frame.png`
  - `PNG`, рекомендованный размер `1400x900`
  - прозрачный фон
  - каркас ворот, глубина и сетка в одном изображении

- `assets/player/player_idle.png`
  - `PNG`, рекомендованный размер `900x900`
  - прозрачный фон
  - полный рост, ноги не обрезаны, персонаж по центру

- `assets/player/player_kick.png`
  - `PNG`, рекомендованный размер `900x900`
  - прозрачный фон
  - тот же персонаж и тот же костюм, но в kicking pose

- `assets/keeper/keeper_center.png`
  - `PNG`, рекомендованный размер `900x900`
  - прозрачный фон
  - стойка по центру

- `assets/keeper/keeper_dive_left.png`
  - `PNG`, рекомендованный размер `1100x900`
  - прозрачный фон
  - прыжок именно влево по экрану

- `assets/keeper/keeper_dive_right.png`
  - `PNG`, рекомендованный размер `1100x900`
  - прозрачный фон
  - прыжок именно вправо по экрану

- `assets/ball/ball.png`
  - `PNG`, рекомендованный размер `512x512`
  - прозрачный фон
  - чистый мяч без тени и без motion blur

## Prompt Pack

### `stadium_backdrop.png`

```text
Football penalty stadium backdrop for a casual sports video game, semi-realistic game art, camera from the penalty spot toward the far end of the field, dramatic evening floodlights, crowded stands, banners, subtle haze, deep atmosphere, blue night sky, cinematic but clean, readable central composition, no goal posts, no players, no ball, no text, no scoreboard, no UI, no watermark, designed as a background plate for a game scene, high detail, crisp shapes
```

### `goal_frame.png`

```text
Front-facing football goal for a sports video game, semi-realistic game art, white metal posts and crossbar, visible goal depth, realistic net attached to the frame, centered composition, slight perspective but mostly frontal, clean silhouette, transparent background, no grass, no stadium, no players, no ball, no text, no watermark, production-ready 2D game asset
```

### `player_idle.png`

```text
Soccer player standing ready to take a penalty kick, semi-realistic casual sports game style, full body, front three-quarter view matching a penalty game camera, blue uniform, athletic build, readable silhouette, clean proportions, transparent background, no field, no ball, no text, no watermark, single character centered on canvas, polished 2D game sprite
```

### `player_kick.png`

```text
Soccer player in the middle of a penalty kick, same character and same blue uniform as the idle version, semi-realistic casual sports game style, dynamic kicking pose, full body, readable legs and arms, front three-quarter view matching a penalty game camera, transparent background, no field, no ball, no text, no watermark, single character centered on canvas, polished 2D game sprite
```

### `keeper_center.png`

```text
Football goalkeeper in ready stance, centered, semi-realistic casual sports game style, red goalkeeper kit with gloves, full body, facing the kicker, readable silhouette, transparent background, no goal, no field, no ball, no text, no watermark, single character centered on canvas, polished 2D game sprite
```

### `keeper_dive_left.png`

```text
Football goalkeeper diving to the left side of the screen, same character and same red goalkeeper kit as the center version, semi-realistic casual sports game style, dramatic save pose, full body, stretched arms, readable silhouette, transparent background, no goal, no field, no ball, no text, no watermark, single character centered with enough padding, polished 2D game sprite
```

### `keeper_dive_right.png`

```text
Football goalkeeper diving to the right side of the screen, same character and same red goalkeeper kit as the center version, semi-realistic casual sports game style, dramatic save pose, full body, stretched arms, readable silhouette, transparent background, no goal, no field, no ball, no text, no watermark, single character centered with enough padding, polished 2D game sprite
```

### `ball.png`

```text
Classic black and white football ball for a sports video game, semi-realistic casual sports game style, centered object, clean panel details, no shadow, transparent background, no grass, no text, no watermark, polished 2D game asset
```
