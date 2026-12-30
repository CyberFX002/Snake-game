# Base class for objects placed on the grid
class GameObject:
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y

    def get_position(self):
        return (self.x, self.y)

    def set_position(self, x, y):
        self.x = x
        self.y = y

    def is_at(self, x, y):
        return self.x == x and self.y == y
