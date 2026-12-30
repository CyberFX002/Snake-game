from datetime import datetime

DIFFICULTIES = ["Easy", "Normal", "Hard"]
MAPS = ["Classic", "Neo Grid", "Maze"]

SNAKE_COLORS = [
    {"label": "Orange", "value": "#ff8024", "rgb": (255, 128, 36), "hover": (255, 155, 78)},
    {"label": "Green", "value": "#38d981", "rgb": (56, 217, 129), "hover": (94, 230, 156)},
    {"label": "White", "value": "#ffffff", "rgb": (255, 255, 255), "hover": (226, 226, 226)},
    {"label": "Blue", "value": "#56b6ff", "rgb": (86, 182, 255), "hover": (124, 201, 255)},
]

# Base dark UI colors
BG_COLOR = (16, 16, 16)
PANEL_COLOR = (23, 23, 23)
CARD_COLOR = (26, 26, 26)
LINE_COLOR = (46, 46, 46)
GRID_LINE_COLOR = (34, 34, 34)
OBSTACLE_COLOR = (59, 59, 59)
WHITE = (255, 255, 255)
TEXT_SOFT = (212, 212, 212)
TEXT_MUTED = (168, 168, 168)
SUCCESS = (56, 217, 129)
DANGER = (255, 92, 92)
GOLD = (251, 191, 36)

DEFAULT_SETTINGS = {
    "sound_enabled": True,
    "difficulty": "Normal",
    "map": "Classic",
    "snake_color": "#ff8024",
    "player_name": "Player",
}

# Sample leaderboard scores
SEED_SCORES = [
    {"id": "seed-1", "player_name": "Alex", "score": 420, "difficulty": "Hard", "map": "Neo Grid", "date": "21 Dec 2026"},
    {"id": "seed-2", "player_name": "Ini", "score": 395, "difficulty": "Hard", "map": "Classic", "date": "20 Dec 2026"},
    {"id": "seed-3", "player_name": "kanu", "score": 360, "difficulty": "Normal", "map": "Maze", "date": "20 Dec 2026"},
    {"id": "seed-4", "player_name": "peaace", "score": 335, "difficulty": "Normal", "map": "Neo Grid", "date": "19 Dec 2026"},
    {"id": "seed-5", "player_name": "Armand", "score": 318, "difficulty": "Normal", "map": "Classic", "date": "18 Dec 2026"},
    {"id": "seed-6", "player_name": "Benson", "score": 290, "difficulty": "Easy", "map": "Neo Grid", "date": "18 Dec 2026"},
    {"id": "seed-7", "player_name": "Riley", "score": 275, "difficulty": "Easy", "map": "Maze", "date": "17 Dec 2026"},
    {"id": "seed-8", "player_name": "Drew", "score": 251, "difficulty": "Easy", "map": "Classic", "date": "16 Dec 2026"},
    {"id": "seed-9", "player_name": "Parker", "score": 220, "difficulty": "Easy", "map": "Neo Grid", "date": "15 Dec 2026"},
    {"id": "seed-10", "player_name": "Jamie", "score": 198, "difficulty": "Easy", "map": "Classic", "date": "14 Dec 2026"},
]


def get_theme_rgb(hex_color):
    for item in SNAKE_COLORS:
        if item["value"] == hex_color:
            return item["rgb"], item["hover"]
    return SNAKE_COLORS[0]["rgb"], SNAKE_COLORS[0]["hover"]


def format_display_date():
    return datetime.now().strftime("%d %b %Y")
