import array
import json
import math
import os
import pygame

from src.data.game_data import (
    DEFAULT_SETTINGS,
    DIFFICULTIES,
    MAPS,
    SNAKE_COLORS,
)

DATA_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "data",
)
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")


# Loads saved settings from data/settings.json
def load_saved_settings():
    data = dict(DEFAULT_SETTINGS)
    try:
        if not os.path.exists(SETTINGS_FILE):
            return data
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            saved = json.load(file)

        if saved.get("difficulty") in DIFFICULTIES:
            data["difficulty"] = saved["difficulty"]
        if saved.get("map") in MAPS:
            data["map"] = saved["map"]
        for item in SNAKE_COLORS:
            if item["value"] == saved.get("snake_color"):
                data["snake_color"] = item["value"]
        if isinstance(saved.get("sound_enabled"), bool):
            data["sound_enabled"] = saved["sound_enabled"]
        name = saved.get("player_name")
        if isinstance(name, str) and name.strip() != "":
            data["player_name"] = name.strip()[:18]
    except Exception:
        return dict(DEFAULT_SETTINGS)
    return data


# Saves settings to data/settings.json
def save_settings_to_file(settings_dict):
    try:
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
            json.dump(settings_dict, file, indent=2)
    except Exception:
        pass


# Makes a simple tone sound without needing audio files
def make_tone(start_freq, end_freq, duration_sec, volume=0.15):
    sample_rate = 22050
    total = int(sample_rate * duration_sec)
    samples = array.array("h")
    for i in range(total):
        progress = i / max(1, total)
        freq = start_freq + (end_freq - start_freq) * progress
        fade = 1.0 - progress
        value = math.sin(2.0 * math.pi * freq * (i / sample_rate))
        samples.append(int(32767 * volume * fade * value))
    return pygame.mixer.Sound(buffer=samples.tobytes())


# Saves game settings locally and plays sound effects
class Settings:
    def __init__(self):
        saved = load_saved_settings()
        self.sound_enabled = saved["sound_enabled"]
        self.difficulty = saved["difficulty"]
        self.map = saved["map"]
        self.snake_color = saved["snake_color"]
        self.player_name = saved["player_name"]

        self.sounds = {}
        self.init_sounds()

    def init_sounds(self):
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            self.sounds["eat"] = make_tone(460, 820, 0.08, 0.14)
            self.sounds["bonus"] = make_tone(587, 1174, 0.14, 0.16)
            self.sounds["hit"] = make_tone(220, 95, 0.22, 0.18)
            self.sounds["gameover"] = make_tone(300, 80, 0.30, 0.20)
            self.sounds["click"] = make_tone(620, 420, 0.04, 0.08)
        except Exception:
            self.sounds = {}

    def update(self, new_values):
        if "sound_enabled" in new_values:
            self.sound_enabled = bool(new_values["sound_enabled"])
        if "difficulty" in new_values and new_values["difficulty"] in DIFFICULTIES:
            self.difficulty = new_values["difficulty"]
        if "map" in new_values and new_values["map"] in MAPS:
            self.map = new_values["map"]
        if "snake_color" in new_values:
            for item in SNAKE_COLORS:
                if item["value"] == new_values["snake_color"]:
                    self.snake_color = item["value"]
        if "player_name" in new_values:
            clean = str(new_values["player_name"]).strip()[:18]
            if clean == "":
                clean = "Player"
            self.player_name = clean
        save_settings_to_file(self.to_dict())

    def to_dict(self):
        return {
            "sound_enabled": self.sound_enabled,
            "difficulty": self.difficulty,
            "map": self.map,
            "snake_color": self.snake_color,
            "player_name": self.player_name,
        }

    def play(self, name):
        if not self.sound_enabled:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            try:
                sound.play()
            except Exception:
                pass

    def play_eat(self):
        self.play("eat")

    def play_bonus_eat(self):
        self.play("bonus")

    def play_hit_life(self):
        self.play("hit")

    def play_game_over(self):
        self.play("gameover")

    def play_click(self):
        self.play("click")
