# Local multiplayer test
# 1. Open three terminal sessions on the same computer. Separate windows,
#    tabs, or split panes all work.
# 2. From the project folder, start the server with `python gameplay_server.py`.
#    Use `python3` on macOS/Linux or `py` on Windows if needed.
# 3. Connect both test clients to 127.0.0.1 on port 5000.
#    Use `nc 127.0.0.1 5000` or `ncat 127.0.0.1 5000` if installed.
#    Send one JSON request per line and keep both connections open.
# 4. Host: send {"action":"JOIN"}, then {"action":"SET_PLAYERS","count":2}.
#    Guest: send {"action":"JOIN"} and check that you receive seat 2.
# 5. Host: send {"action":"START"}. Both clients: send {"action":"STATE"}.
#    Each should see its own hand, the same dealer upcard, and active seat 1.
# 6. Send {"action":"HIT"} from the guest first and confirm it is rejected.
#    Send HIT from the host with a score below 21, then send STATE to confirm
#    that exactly one card was added to the host's hand.

import json
import socketserver
import threading

from Deck import Deck
from Hand import Hand

from odds_network import handle_odds_request


HOST = "127.0.0.1"
PORT = 5000

# class to hold all lobby and state info shared by all gameplay connections
class GameplayState:
    def __init__(self):
        # lobby elements
        self.lock = threading.Lock()
        self.phase = "lobby"
        self.target_players = None
        self.players = {}

        # game elements
        self.deck = None
        self.player_hands = {}
        self.dealer_hand = None
        self.active_seat = None
        self.results = {}

# class to handle one client's connection from connection time until disconnect
class GameplayHandler(socketserver.StreamRequestHandler):
    # manages the clients connection, reads and replies to requests on one connection and finally cleans up the seat for next player
    def handle(self):
        self.seat = None

        try:
            for request_line in self.rfile:
                try:
                    request = json.loads(request_line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    response = {"ok": False, "error": "Invalid JSON request."}
                else:
                    if isinstance(request, dict):
                        response = self.dispatch(request)
                    else:
                        response = {"ok": False, "error": "Expected a JSON object."}

                response_line = json.dumps(response) + "\n"
                self.wfile.write(response_line.encode("utf-8"))
        finally:
            self.disconnect()

    def advance_turn(self, state):
        seats = sorted(state.player_hands)
        next_seats = [s for s in seats if s > state.active_seat]

        if next_seats:
            state.active_seat = next_seats[0]
            return

        # All players finished -> dealer draws to 17
        while state.dealer_hand.score() < 17:
            state.dealer_hand.add_card(state.deck.dealCard())

        dealer_score = state.dealer_hand.score()
        dealer_bust = state.dealer_hand.is_bust()
        state.results = {}

        for seat, hand in state.player_hands.items():
            p_score = hand.score()
            if hand.is_bust():
                state.results[seat] = "You busted! Dealer wins."
            elif dealer_bust:
                state.results[seat] = "Dealer busted! You win!"
            elif p_score > dealer_score:
                state.results[seat] = "You win!"
            elif p_score < dealer_score:
                state.results[seat] = "Dealer wins!"
            else:
                state.results[seat] = "Tie game!"

        state.active_seat = None
        state.phase = "finished"

    # routes request to its action and returns the associated reply
    def dispatch(self, request):
        action = request.get("action")
        state = self.server.game_state

        if action == "ODDS":
            return handle_odds_request(request)

        with state.lock:
            joined = state.players.get(self.seat) is self

            # gives the connection a seat, first player becomes 'host', a second player can join upon the host selecting the 2 player option
            if action == "JOIN":
                if joined:
                    return {"ok": False, "error": "You already joined."}
                if state.phase != "lobby":
                    return {"ok": False, "error": "The round already started."}

                if not state.players:
                    self.seat = 1
                elif state.target_players == 2 and 2 not in state.players:
                    self.seat = 2
                else:
                    return {"ok": False, "error": "No guest seat is available."}

                state.players[self.seat] = self
                return {"ok": True, "seat": self.seat, "is_host": self.seat == 1}
            
            # checks seat ownership for every request after JOIN
            if not joined:
                return {"ok": False, "error": "Join the lobby first."}

            # checks that the round is active, if it's the player's turn, and if the player can still draw
            # if those pass, deals one card, adds it to player's hand, and returns updated score 
            if action == "HIT":
                if state.phase != "playing":
                    return {"ok": False, "error": "No round is in progress."}

                if self.seat != state.active_seat:
                    return {"ok": False, "error": "It isn't your turn."}

                hand = state.player_hands[self.seat]

                if hand.score() >= 21:
                    return {"ok": False, "error": "This hand cannot draw again."}

                try:
                    card = state.deck.dealCard()
                except IndexError:
                    return {"ok": False, "error": "The deck is empty."}

                hand.add_card(card)
                score = hand.score()

                if score >= 21:
                    self.advance_turn(state)

                return {
                    "ok": True,
                    "drawn_card": card,
                    "player_score": score,
                    "busted": score > 21,
                }

            if action == "STAND":
                if state.phase != "playing":
                    return {"ok": False, "error": "No round is in progress."}
                if self.seat != state.active_seat:
                    return {"ok": False, "error": "It isn't your turn."}

                self.advance_turn(state)
                return {"ok": True}

            # lets host choose to play against a second opponent or just the dealer (single player / two player)
            if action == "SET_PLAYERS":
                count = request.get("count")
                if self.seat != 1 or state.phase != "lobby":
                    return {"ok": False, "error": "Only the host can set the lobby size."}
                if type(count) is not int or count not in (1, 2):
                    return {"ok": False, "error": "Choose 1 or 2 players."}
                if count < len(state.players):
                    return {"ok": False, "error": "A guest is already connected."}

                state.target_players = count
                return {"ok": True}

            can_start = (
                self.seat == 1
                and state.phase in ("lobby", "finished")
                and state.target_players is not None
                and len(state.players) == state.target_players
            )

            # Reply with the current lobby status and include hand details during a round.
            if action == "STATE":
                response = {
                    "ok": True,
                    "phase": state.phase,
                    "target_players": state.target_players,
                    "joined_players": len(state.players),
                    "can_start": can_start,
                }

                if state.phase == "playing":
                    player_hand = state.player_hands[self.seat]
                    response["player_cards"] = player_hand.cards.copy()
                    response["player_score"] = player_hand.score()
                    response["dealer_visible_card"] = state.dealer_hand.cards[0]
                    response["active_seat"] = state.active_seat
                elif state.phase == "finished":
                    player_hand = state.player_hands[self.seat]
                    response["player_cards"] = player_hand.cards.copy()
                    response["player_score"] = player_hand.score()
                    response["dealer_cards"] = state.dealer_hand.cards.copy()
                    response["dealer_score"] = state.dealer_hand.score()
                    response["result"] = state.results.get(self.seat, "Round over.")

                return response

            # uses can_start to check that host is starting a ready lobby,then deals two cards to each player and dealer, sets first active seat and changes to play phase
            if action == "START":
                if not can_start:
                    return {"ok": False, "error": "Only the host can start a full lobby."}

                state.deck = Deck()
                state.dealer_hand = Hand("Dealer")
                state.player_hands = {}

                for seat in sorted(state.players):
                    state.player_hands[seat] = Hand(f"Player {seat}")

                for deal_pass in range(2):
                    for hand in state.player_hands.values():
                        hand.add_card(state.deck.dealCard())

                    state.dealer_hand.add_card(state.deck.dealCard())

                state.active_seat = min(state.player_hands)

                state.phase = "playing"
                return {"ok": True}

            return {"ok": False, "error": f"Unknown action: {action}"}

    # cleans up when a client's connection closes, called in the finally block 
    def disconnect(self):
        state = self.server.game_state

        with state.lock:
            if state.players.get(self.seat) is not self:
                return

            if self.seat == 1:
                state.players.clear()
                state.target_players = None
                state.phase = "lobby"
            else:
                del state.players[self.seat]
                state.phase = "lobby"

# class to let the server handle multiple clients at the same time
class ThreadedGameplayServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

def main():
    with ThreadedGameplayServer((HOST, PORT), GameplayHandler) as server:
        server.game_state = GameplayState()
        print(f"Gameplay server listening on {HOST}:{PORT}")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nGameplay server stopped.")


if __name__ == "__main__":
    main()