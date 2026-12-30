from src.data.leaderboard import Leaderboard
from src.data.player import Player
from src.data.settings import Settings
from src.game.game_session import GAME_OVER, VICTORY, GameSession

SCREEN_WELCOME = "WELCOME"
SCREEN_MENU = "MENU"
SCREEN_INSTRUCTIONS = "INSTRUCTIONS"
SCREEN_GAME = "GAME"
SCREEN_PAUSE = "PAUSE"
SCREEN_HIGH_SCORE = "HIGH_SCORE"
SCREEN_GAME_OVER = "GAME_OVER"
SCREEN_LEADERBOARD = "LEADERBOARD"
SCREEN_SETTINGS = "SETTINGS"


# Main game controller for screens, settings, leaderboard and session
class Game:
    def __init__(self):
        self.leaderboard = Leaderboard()
        self.settings = Settings()
        # Tracks each player's own best score in memory (starts at 0 for new names)
        self.player_best_scores = {}
        self.player = Player(self.settings.player_name, 0)
        self.current_screen = SCREEN_WELCOME
        self.session = GameSession(self.settings, 0)
        self.last_summary = None

    def get_player_key(self, name):
        return str(name).strip().lower()

    def get_player_best(self, name):
        key = self.get_player_key(name)
        if key in self.player_best_scores:
            return self.player_best_scores[key]
        return 0

    def navigate(self, screen):
        self.settings.play_click()
        self.current_screen = screen

    def start_new_game(self):
        self.settings.play_click()
        my_best = self.get_player_best(self.player.name)
        self.player.best_score = my_best
        self.session.reset(my_best)
        self.last_summary = None
        self.current_screen = SCREEN_GAME

    def pause_game(self):
        if self.current_screen != SCREEN_GAME:
            return
        self.session.pause()
        self.settings.play_click()
        self.current_screen = SCREEN_PAUSE

    def resume_game(self):
        if self.current_screen != SCREEN_PAUSE:
            return
        self.session.resume()
        self.settings.play_click()
        self.current_screen = SCREEN_GAME

    def set_player_name(self, name):
        clean_name = self.player.clean_name(name)
        my_best = self.get_player_best(clean_name)
        self.player.set_name(clean_name, my_best)
        self.settings.update({"player_name": self.player.name})

    def finish_session(self):
        score = self.session.score_manager.score
        food_eaten = self.session.score_manager.food_eaten
        key = self.get_player_key(self.player.name)
        prev_best = self.get_player_best(self.player.name)

        self.player.best_score = prev_best
        is_new_high = self.player.record_game(score) and score > 0
        if score > prev_best:
            self.player_best_scores[key] = score
        elif key not in self.player_best_scores:
            self.player_best_scores[key] = 0

        self.leaderboard.add_score(
            self.player.name,
            score,
            self.settings.difficulty,
            self.settings.map,
        )

        my_best = self.get_player_best(self.player.name)

        result_message = "Good Try"
        if self.session.status == VICTORY:
            result_message = "Board Cleared"
        elif is_new_high or score >= 350:
            result_message = "Excellent Run"
        elif score >= 150:
            result_message = "Solid Run"
        elif score >= 60:
            result_message = "Nice Start"

        final_status = GAME_OVER
        if self.session.status == VICTORY:
            final_status = VICTORY

        summary = {
            "score": score,
            "high_score": my_best,
            "lives_left": self.session.lives,
            "food_eaten": food_eaten,
            "difficulty": self.settings.difficulty,
            "map": self.settings.map,
            "status": final_status,
            "new_high_score": is_new_high,
            "result_message": result_message,
        }

        self.last_summary = summary
        if is_new_high:
            self.current_screen = SCREEN_HIGH_SCORE
        else:
            self.current_screen = SCREEN_GAME_OVER
        return summary
