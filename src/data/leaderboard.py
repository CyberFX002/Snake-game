import random
import time

from src.data.game_data import SEED_SCORES, format_display_date

MAX_ENTRIES = 10


# Helper function used to sort scores from highest to lowest
def get_score(entry):
    return entry["score"]


# Handles top 10 leaderboard scores in memory only
# Backend note: load and save entries here when connecting a database
class Leaderboard:
    def __init__(self):
        self.entries = []
        for item in SEED_SCORES:
            self.entries.append(dict(item))
        self.entries = self.sort_entries(self.entries)

    def sort_entries(self, items):
        copy = []
        for item in items:
            copy.append(item)
        copy.sort(key=get_score, reverse=True)
        return copy[:MAX_ENTRIES]

    def get_entries(self, difficulty_filter="All", map_filter="All"):
        result = []
        for entry in self.entries:
            if difficulty_filter != "All" and entry["difficulty"] != difficulty_filter:
                continue
            if map_filter != "All" and entry["map"] != map_filter:
                continue
            result.append(entry)
        return result

    def get_top_score(self):
        if len(self.entries) > 0:
            return self.entries[0]["score"]
        return 0

    def add_score(self, player_name, score, difficulty, map_name):
        if score <= 0:
            return None

        clean_name = str(player_name).strip()[:18]
        if clean_name == "":
            clean_name = "Player"

        entry = {
            "id": str(int(time.time() * 1000)) + "-" + str(random.randint(100, 99999)),
            "player_name": clean_name,
            "score": score,
            "difficulty": difficulty,
            "map": map_name,
            "date": format_display_date(),
        }

        updated = list(self.entries)
        updated.append(entry)
        self.entries = self.sort_entries(updated)

        for item in self.entries:
            if item["id"] == entry["id"]:
                return entry
        return None
