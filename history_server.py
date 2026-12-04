
import json
import socketserver
import threading
from pathlib import Path

from game_history import GameHistory


HOST = "127.0.0.1"
PORT = 50007
HISTORY_FILE = Path(__file__).with_name("network_game_history.jsonl")

game_history = GameHistory()
history_lock = threading.Lock()


def load_saved_history():
    """Load previous records into the queue when the server starts."""
    if not HISTORY_FILE.exists():
        return

    try:
        with HISTORY_FILE.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    record = json.loads(line)
                    if isinstance(record, dict) and isinstance(
                        record.get("player_score"), int
                    ):
                        game_history.add_record(record)
    except (OSError, json.JSONDecodeError) as error:
        print("Could not load saved history:", error)


class HistoryHandler(socketserver.StreamRequestHandler):
    """Handles one connected client in its own thread."""

    def handle(self):
        try:
            request_line = self.rfile.readline()

            if not request_line:
                return

            request = json.loads(request_line.decode("utf-8"))
            action = request.get("action")

            if action == "submit":
                record = request.get("record")

                if not isinstance(record, dict):
                    response = {
                        "status": "error",
                        "message": "Invalid game record."
                    }
                elif not isinstance(record.get("player_score"), int):
                    response = {
                        "status": "error",
                        "message": "Player score must be an integer."
                    }
                elif not isinstance(record.get("dealer_score"), int):
                    response = {
                        "status": "error",
                        "message": "Dealer score must be an integer."
                    }
                else:
                    with history_lock:
                        game_history.add_record(record)

                        try:
                            with HISTORY_FILE.open(
                                "a", encoding="utf-8"
                            ) as file:
                                file.write(json.dumps(record) + "\n")

                            response = {
                                "status": "success",
                                "message": "Game record saved."
                            }
                        except OSError as error:
                            response = {
                                "status": "error",
                                "message": "Could not save record: " + str(error)
                            }

            elif action == "leaderboard":
                limit = request.get("limit", 10)

                if not isinstance(limit, int) or limit < 1:
                    limit = 10

                with history_lock:
                    leaderboard = game_history.greedy_leaderboard(limit)

                response = {
                    "status": "success",
                    "leaderboard": leaderboard
                }

            else:
                response = {
                    "status": "error",
                    "message": "Unknown request."
                }

        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            response = {
                "status": "error",
                "message": "Invalid request: " + str(error)
            }
        except OSError as error:
            response = {
                "status": "error",
                "message": "Connection error: " + str(error)
            }

        self.wfile.write((json.dumps(response) + "\n").encode("utf-8"))


class ThreadedHistoryServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    load_saved_history()

    with ThreadedHistoryServer((HOST, PORT), HistoryHandler) as server:
        print("Blackjack history server running.")
        print("Address:", HOST, "Port:", PORT)
        print("Waiting for clients...")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nHistory server shutting down.")
