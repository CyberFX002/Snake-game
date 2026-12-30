import random
import time

from src.game.game_object import GameObject

REGULAR = "REGULAR"
BONUS = "BONUS"


# Regular white food gives 10 points and green bonus food gives 25 points
class Food(GameObject):
    def __init__(self, x=0, y=0, food_type=REGULAR):
        super().__init__(x, y)
        self.food_type = food_type
        self.expires_at = 0.0

    def get_points(self):
        if self.food_type == BONUS:
            return 25
        return 10

    def spawn_random(self, board, snake, food_type=REGULAR, blocked=None):
        if blocked is None:
            blocked = []

        free_cells = []
        for y in range(board.rows):
            for x in range(board.cols):
                is_blocked = False
                for pos in blocked:
                    if pos[0] == x and pos[1] == y:
                        is_blocked = True
                if not snake.occupies(x, y) and not board.is_obstacle(x, y) and not is_blocked:
                    free_cells.append((x, y))

        if len(free_cells) == 0:
            return False

        chosen = random.choice(free_cells)
        self.x = chosen[0]
        self.y = chosen[1]
        self.food_type = food_type

        if food_type == BONUS:
            self.expires_at = time.time() + 6.5
        else:
            self.expires_at = 0.0
        return True
