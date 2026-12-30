# Tracks current score, high score and food eaten
class ScoreManager:
    def __init__(self, high_score=0):
        self.score = 0
        self.high_score = high_score
        self.food_eaten = 0

    def reset(self, high_score):
        self.score = 0
        self.food_eaten = 0
        self.high_score = high_score

    def add_points(self, points):
        self.score = self.score + points
        self.food_eaten = self.food_eaten + 1
        if self.score > self.high_score:
            self.high_score = self.score
