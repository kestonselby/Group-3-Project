import json
import socket

from Deck import Deck
from score_odds import get_odds

HOST = "127.0.0.1"
PORT = 5000


def is_card(card):
    if not isinstance(card, str):
        return False
    parts = card.split()
    return len(parts) == 2 and parts[0] in Deck.CARD_VALUES and parts[1] in Deck.SUITS


# Server-side odds request handler
def handle_odds_request(request):
    player_cards = request.get("player_cards")
    unseen_cards = request.get("unseen_cards")

    # Validate the card data received from the client
    for cards in (player_cards, unseen_cards):
        if not isinstance(cards, list) or not cards or len(cards) > 52:
            return {"ok": False, "error": "ODDS needs player_cards and unseen_cards lists."}
        for card in cards:
            if not is_card(card):
                return {"ok": False, "error": f"Not a card: {card}"}

    reply = get_odds(player_cards, unseen_cards)
    reply["ok"] = True
    return reply


# Client-side odds request
def request_odds(player_cards, unseen_cards):
    request = {"action": "ODDS", "player_cards": player_cards, "unseen_cards": unseen_cards}

    try:
        with socket.create_connection((HOST, PORT), timeout=5) as connection:
            # Send the request and receive the JSON response
            connection.sendall((json.dumps(request) + "\n").encode("utf-8"))

            with connection.makefile("r", encoding="utf-8") as reader:
                reply_line = reader.readline()

        return json.loads(reply_line)

    except (OSError, ValueError):
        return {"ok": False, "error": "Could not reach the gameplay server."}