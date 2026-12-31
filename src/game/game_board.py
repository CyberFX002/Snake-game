# Game board grid and obstacles for each map
class GameBoard:
    def __init__(self, cols=20, rows=20):
        self.cols = cols
        self.rows = rows
        self.obstacles = []

    def add_rect(self, x, y, width, height):
        for dy in range(height):
            for dx in range(width):
                self.obstacles.append((x + dx, y + dy))

    def load_map(self, map_name):
        self.obstacles = []
        if map_name == "Neo Grid":
            self.add_rect(13, 4, 2, 2)
            self.add_rect(3, 9, 1, 3)
            self.add_rect(15, 9, 2, 1)
        elif map_name == "Maze":
            self.add_rect(4, 3, 5, 1)
            self.add_rect(11, 3, 5, 1)
            self.add_rect(4, 16, 5, 1)
            self.add_rect(11, 16, 5, 1)
            self.add_rect(3, 7, 1, 6)
            self.add_rect(16, 7, 1, 6)

    def is_out_of_bounds(self, x, y):
        if x < 0 or x >= self.cols or y < 0 or y >= self.rows:
            return True
        return False

    def is_obstacle(self, x, y):
        for obs in self.obstacles:
            if obs[0] == x and obs[1] == y:
                return True
        return False
