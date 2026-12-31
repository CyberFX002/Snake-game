import time

from src.game.food import BONUS, REGULAR, Food
from src.game.game_board import GameBoard
from src.game.level_manager import LevelManager
from src.game.score_manager import ScoreManager
from src.game.snake import Snake

PLAYING = "PLAYING"
PAUSED = "PAUSED"
GAME_OVER = "GAME_OVER"
VICTORY = "VICTORY"

INITIAL_LIVES = 3


# Manages a single game round
class GameSession:
    def __init__(self, settings, initial_high_score):
        self.settings = settings
        self.board = GameBoard(20, 20)
        self.board.load_map(settings.map)
        self.snake = Snake(10, 12, 4)
        self.food = Food()
        self.active_bonus = None
        self.score_manager = ScoreManager(initial_high_score)
        self.level_manager = LevelManager(settings.difficulty)

        self.status = PLAYING
        self.lives = INITIAL_LIVES
        self.last_tick_time = 0.0
        self.hit_flash_until = 0.0
        self.next_bonus_at_count = 4
        self.food.spawn_random(self.board, self.snake, REGULAR)

    def respawn_snake(self):
        length = len(self.snake.segments)
        if length < 4:
            length = 4
        if length > 6:
            length = 6
        self.snake.reset(10, 12, length)
        if (
            self.board.is_obstacle(10, 12)
            or self.board.is_obstacle(9, 12)
            or self.board.is_obstacle(8, 12)
        ):
            self.snake.reset(10, 10, 4)
        now = time.time()
        self.last_tick_time = now + 0.26
        self.hit_flash_until = now + 0.45

    def reset(self, initial_high_score):
        self.board.load_map(self.settings.map)
        self.snake.reset(10, 12, 4)
        self.score_manager.reset(initial_high_score)
        self.level_manager.reset(self.settings.difficulty)
        self.lives = INITIAL_LIVES
        self.status = PLAYING
        self.last_tick_time = time.time()
        self.hit_flash_until = 0.0
        self.active_bonus = None
        self.next_bonus_at_count = 4
        self.food.spawn_random(self.board, self.snake, REGULAR)

    def handle_direction(self, direction):
        if self.status != PLAYING:
            return
        self.snake.queue_direction(direction)

    def pause(self):
        if self.status == PLAYING:
            self.status = PAUSED

    def resume(self):
        if self.status == PAUSED:
            self.status = PLAYING
            self.last_tick_time = time.time()

    def expire_bonus_if_needed(self, now):
        if self.active_bonus is not None and now >= self.active_bonus.expires_at:
            self.active_bonus = None
            return True
        return False

    def step(self, now):
        if self.status != PLAYING:
            return False

        self.expire_bonus_if_needed(now)

        move_result = self.snake.move(self.board)
        if move_result["hit_wall"] or move_result["hit_obstacle"] or move_result["hit_self"]:
            self.lives = self.lives - 1
            if self.lives <= 0:
                self.lives = 0
                self.status = GAME_OVER
                self.settings.play_game_over()
                return True
            self.settings.play_hit_life()
            self.respawn_snake()
            return False

        head = self.snake.get_head()

        # Check regular white food
        if self.food.is_at(head[0], head[1]):
            self.snake.grow(1)
            self.score_manager.add_points(self.food.get_points())
            self.level_manager.update_from_score(self.score_manager.score)
            self.settings.play_eat()

            blocked = []
            if self.active_bonus is not None:
                blocked.append(self.active_bonus.get_position())
            spawned = self.food.spawn_random(self.board, self.snake, REGULAR, blocked)
            if not spawned:
                self.status = VICTORY
                self.settings.play_bonus_eat()
                return True

            if self.active_bonus is None and self.score_manager.food_eaten >= self.next_bonus_at_count:
                bonus = Food()
                placed = bonus.spawn_random(
                    self.board,
                    self.snake,
                    BONUS,
                    [self.food.get_position()],
                )
                if placed:
                    self.active_bonus = bonus
                self.next_bonus_at_count = self.score_manager.food_eaten + 5

        # Check green bonus food
        if self.active_bonus is not None and self.active_bonus.is_at(head[0], head[1]):
            self.snake.grow(1)
            self.score_manager.add_points(self.active_bonus.get_points())
            self.level_manager.update_from_score(self.score_manager.score)
            self.settings.play_bonus_eat()
            self.active_bonus = None

        return False

    def get_render_state(self, now=None):
        if now is None:
            now = time.time()

        bonus_progress = 0.0
        bonus_pos = None
        if self.active_bonus is not None:
            bonus_progress = (self.active_bonus.expires_at - now) / 6.5
            if bonus_progress < 0.0:
                bonus_progress = 0.0
            if bonus_progress > 1.0:
                bonus_progress = 1.0
            bonus_pos = self.active_bonus.get_position()

        return {
            "cols": self.board.cols,
            "rows": self.board.rows,
            "segments": list(self.snake.segments),
            "direction": self.snake.direction,
            "obstacles": list(self.board.obstacles),
            "food": self.food.get_position(),
            "bonus_food": bonus_pos,
            "bonus_progress": bonus_progress,
            "score": self.score_manager.score,
            "lives": self.lives,
            "high_score": self.score_manager.high_score,
            "hit_flash": now < self.hit_flash_until,
        }
