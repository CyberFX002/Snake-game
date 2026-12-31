# Snake Game (SEN 301 OOAD Project)

A Snake game built in Python with Pygame.

## Requirements
- Python 3.12 or newer
- Pygame (installed with the command below)

## How to run
```
python -m pip install -r requirements.txt
python main.py
```

## Folder guide
- `main.py` starts the game window and handles clicks and keys
- `src/game/` game rules (`game_board.py`, `snake.py`, `food.py`, `score_manager.py`, `level_manager.py`, `game_session.py`, `game.py`)
- `src/screens/` menus, screens, and simple UI helpers (`screens.py`, `widgets.py`)
- `src/data/` data files (`game_data.py`, `player.py`, `settings.py`, `leaderboard.py`)
- `assets/` sounds and images (`assets/images/snake-logo.jpg`)
- `data/` saved files (`data/settings.json` saves settings locally)
- `docs/` SRS, diagrams, testing, and report
- `tests/` test code

## Backend handoff notes
- Settings already save locally to `data/settings.json` in `src/data/settings.py`.
- Leaderboard scores stay in memory in `src/data/leaderboard.py` so a backend or database can plug right into `get_entries()` and `add_score()`.
- Each player starts with a personal best score of `0` inside `src/game/game.py`.

