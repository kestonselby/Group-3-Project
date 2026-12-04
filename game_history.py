
from collections import deque


class GameHistory:
    """Stores completed Blackjack games in arrival order."""

    def __init__(self, max_records=500):
        self.records = deque(maxlen=max_records)

    def add_record(self, record):
        """Add a completed game to the end of the queue."""
        self.records.append(record)

    def get_records(self):
        """Return a list copy so callers cannot change the queue."""
        return list(self.records)

    def greedy_leaderboard(self, limit=10):
        """
        Greedily select the highest player scores.

        Each pass chooses the best remaining record.
        """
        remaining = self.get_records()
        leaderboard = []

        while remaining and len(leaderboard) < limit:
            best_index = 0

            for index in range(1, len(remaining)):
                if remaining[index]["player_score"] > remaining[best_index]["player_score"]:
                    best_index = index

            best_record = remaining.pop(best_index)
            leaderboard.append(best_record)

        return leaderboard
