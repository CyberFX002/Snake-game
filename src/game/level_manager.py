# Controls game speed based on difficulty and score
class LevelManager:
    def __init__(self, difficulty="Normal"):
        self.level = 1
        self.difficulty = difficulty

    def reset(self, difficulty):
        self.difficulty = difficulty
        self.level = 1

    def update_from_score(self, score):
        computed = 1 + (score // 80)
        if computed > 10:
            computed = 10
        if computed > self.level:
            self.level = computed
            return True
        return False

    # Returns how many seconds to wait between snake moves
    def get_tick_seconds(self):
        base = 0.145
        step = 0.008

        if self.difficulty == "Easy":
            base = 0.185
        elif self.difficulty == "Hard":
            base = 0.110
            step = 0.006

        delay = base - (self.level - 1) * step
        if delay < 0.068:
            return 0.068
        return delay
