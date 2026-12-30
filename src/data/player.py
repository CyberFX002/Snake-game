# Stores the player name and stats
class Player:
    def __init__(self, name="Player", best_score=0):
        self.name = self.clean_name(name)
        self.games_played = 0
        self.best_score = best_score
        self.last_score = 0

    def clean_name(self, name):
        text = str(name).strip()[:18]
        if text == "":
            return "Player"
        return text

    def set_name(self, name, best_score=0):
        self.name = self.clean_name(name)
        self.best_score = best_score
        self.last_score = 0

    def record_game(self, score):
        self.games_played = self.games_played + 1
        self.last_score = score
        if score > self.best_score:
            self.best_score = score
            return True
        return False
