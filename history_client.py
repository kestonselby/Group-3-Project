
import json
import socket
from datetime import datetime


HOST = "127.0.0.1"
PORT = 50007


def send_request(request):
    """Send one JSON request and receive one JSON response."""
    try:
        with socket.create_connection((HOST, PORT), timeout=5) as client:
            with client.makefile("rwb") as connection:
                message = json.dumps(request) + "\n"
                connection.write(message.encode("utf-8"))
                connection.flush()

                response_line = connection.readline()

                if not response_line:
                    return {
                        "status": "error",
                        "message": "The server did not respond."
                    }

                return json.loads(response_line.decode("utf-8"))

    except (OSError, json.JSONDecodeError) as error:
        return {
            "status": "error",
            "message": "Could not contact history server: " + str(error)
        }


def submit_game(player_name, player_score, dealer_score, result):
    """Submit a completed Blackjack game to the shared server."""
    record = {
        "player_name": player_name,
        "player_score": int(player_score),
        "dealer_score": int(dealer_score),
        "result": result,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    return send_request({
        "action": "submit",
        "record": record
    })


def get_leaderboard(limit=10):
    """Request the shared leaderboard from the server."""
    return send_request({
        "action": "leaderboard",
        "limit": limit
    })
