from src.game.game_object import GameObject

UP = "UP"
DOWN = "DOWN"
LEFT = "LEFT"
RIGHT = "RIGHT"


def get_opposite(direction):
    if direction == UP:
        return DOWN
    if direction == DOWN:
        return UP
    if direction == LEFT:
        return RIGHT
    return LEFT


def get_move_step(direction):
    if direction == UP:
        return (0, -1)
    if direction == DOWN:
        return (0, 1)
    if direction == LEFT:
        return (-1, 0)
    return (1, 0)


# Snake body, movement, growth and collision
class Snake(GameObject):
    def __init__(self, start_x, start_y, initial_length=4):
        super().__init__(start_x, start_y)
        self.segments = []
        self.direction = RIGHT
        self.direction_queue = []
        self.grow_pending = 0
        self.reset(start_x, start_y, initial_length)

    def reset(self, start_x, start_y, initial_length=4):
        self.segments = []
        for i in range(initial_length):
            self.segments.append((start_x - i, start_y))
        self.x = self.segments[0][0]
        self.y = self.segments[0][1]
        self.direction = RIGHT
        self.direction_queue = []
        self.grow_pending = 0

    def queue_direction(self, next_dir):
        last_dir = self.direction
        if len(self.direction_queue) > 0:
            last_dir = self.direction_queue[-1]
        if next_dir == last_dir or get_opposite(last_dir) == next_dir:
            return
        if len(self.direction_queue) < 2:
            self.direction_queue.append(next_dir)

    def move(self, board):
        if len(self.direction_queue) > 0:
            self.direction = self.direction_queue.pop(0)

        dx, dy = get_move_step(self.direction)
        nx = self.segments[0][0] + dx
        ny = self.segments[0][1] + dy

        if board.is_out_of_bounds(nx, ny):
            return {"hit_wall": True, "hit_obstacle": False, "hit_self": False}
        if board.is_obstacle(nx, ny):
            return {"hit_wall": False, "hit_obstacle": True, "hit_self": False}

        check_length = len(self.segments) - 1
        if self.grow_pending > 0:
            check_length = len(self.segments)

        for i in range(check_length):
            if self.segments[i][0] == nx and self.segments[i][1] == ny:
                return {"hit_wall": False, "hit_obstacle": False, "hit_self": True}

        self.segments.insert(0, (nx, ny))
        self.x = nx
        self.y = ny

        if self.grow_pending > 0:
            self.grow_pending = self.grow_pending - 1
        else:
            self.segments.pop()

        return {"hit_wall": False, "hit_obstacle": False, "hit_self": False}

    def grow(self, amount=1):
        self.grow_pending = self.grow_pending + amount

    def occupies(self, x, y):
        for seg in self.segments:
            if seg[0] == x and seg[1] == y:
                return True
        return False

    def get_head(self):
        return self.segments[0]
