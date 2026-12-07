import tkinter as tk
import sys
from Deck import Deck
from Hand import Hand, save_hands, load_hands

import queue
import threading
from gameplay_client import GameplayClient
from dealer_advisor import format_bust_hint

import odds_network
from odds_network import request_odds
import odds_network

from history_client import submit_game, get_leaderboard
from tkinter import messagebox

class BlackjackUI:
    def __init__(self, root, args):

        # GAMEPLAY CODE
        self.root = root
        self.root.title("Group 3 - Blackjack")
        self.root.geometry("800x620") # Window size

        self.bgcolour = "#2b7a38" # global background colour variable

        self.root.configure(bg=self.bgcolour)

        #The game starts without a deck or any dealt cards
        self.show_soft = args.show_soft
        self.deck = Deck()
        self.player_hand = Hand("Player", show_soft=args.show_soft)
        self.dealer_hand = Hand("Dealer", show_soft=args.show_soft)
        self.game_over = True
        self.history_submitted = False

        self.hole_card = args.hole_card
        self.save_slot = getattr(args, 'load_save', None)

        # this variable is specifically to track the 1s timer status so it doesnt overlap
        self.message_timer = None
        self.odds_queue = queue.Queue()

        # create window
        self.setup_game()
        self.update_hand_labels()

        self.hit_btn.grid_remove()
        self.stand_btn.grid_remove()
        self.split_btn.grid_remove() # nyi
        self.save_btn.grid_remove() # prevent saving of nothing

        # if save parameter passed, attempt to load save
        if self.save_slot:
            self.load_game(self.save_slot)


        # MULTIPLAYER CODE
        self.multiplayer = False
        self.client = None
        self.seat = None
        self.state_queue = queue.Queue()
        self.stop_event = threading.Event()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close) # runs closing code to properly shut connections before exiting


    def setup_game(self):
        # DEALER SECTION (top of screen)
        self.dealer_frame = tk.Frame(self.root, bg=self.bgcolour)
        self.dealer_frame.pack(pady=20)
        # pack() stacks elements vertically

        # label is for text elements
        tk.Label(self.dealer_frame, text="Dealer's Hand", bg=self.bgcolour, fg="white", font=("Arial", 14, "bold")).pack()
        
        # display the actual cards (eg "10 spades, A hearts")
        self.dealer_cards_label = tk.Label(self.dealer_frame, text="[cards appear here]", bg=self.bgcolour, fg="white", font=("Arial", 18))
        self.dealer_cards_label.pack(pady=5)

        # label for dealer's score
        self.dealer_score_label = tk.Label(self.dealer_frame, text="Score: 0", bg=self.bgcolour, fg="white", font=("Arial", 12))
        self.dealer_score_label.pack()

        # label for algorithm
        self.dealer_hint_label = tk.Label(self.dealer_frame, text="", bg=self.bgcolour, fg="yellow", font=("Arial", 11))
        self.dealer_hint_label.pack(pady=2)

        # MIDDLE SECTION (to display game messages)
        self.status_label = tk.Label(self.root, text="Play Blackjack!", bg=self.bgcolour, fg="black", font=("Arial", 16, "bold"))
        self.status_label.pack(pady=30)

        # BOTTOM SECTION 1 (player cards)
        self.player_frame = tk.Frame(self.root, bg=self.bgcolour)
        self.player_frame.pack(pady=20)

        tk.Label(self.player_frame, text="Player's Hand", bg=self.bgcolour, fg="white", font=("Arial", 14, "bold")).pack()
        
        self.player_cards_label = tk.Label(self.player_frame, text="[cards appear here]", bg=self.bgcolour, fg="white", font=("Arial", 18))
        self.player_cards_label.pack(pady=5)

        self.player_score_label = tk.Label(self.player_frame, text="Score: 0", bg=self.bgcolour, fg="lightgray", font=("Arial", 12))
        self.player_score_label.pack()

        self.odds_btn = tk.Button(self.player_frame, text="Show odds", command=self.handle_odds, font=("Arial", 10))
        self.odds_btn.pack(pady=(8, 0))
        self.odds_label = tk.Label(self.player_frame, text = "", bg= self.bgcolour, fg = "yellow", font = ("Arial", 12, "italic"))
        self.odds_label.pack()
        


        # BOTTOM SECTION 2 (player buttons)
        # Frame to hold buttons side-by-side
        self.button_frame = tk.Frame(self.root, bg=self.bgcolour)
        self.button_frame.pack(pady=20)

        # The 'command' parameter connects the button click to a function
        self.hit_btn = tk.Button(self.button_frame, text="Hit", command=self.handle_hit, width=10, font=("Arial", 12))
        self.hit_btn.grid(row=0, column=0, padx=10)
        # grid() aligns items in rows and columns much easier than html

        self.stand_btn = tk.Button(self.button_frame, text="Stand", command=self.handle_stand, width=10, font=("Arial", 12))
        self.stand_btn.grid(row=0, column=1, padx=10)

        self.split_btn = tk.Button(self.button_frame, text="Split", command=self.handle_split, width=10, font=("Arial", 12))
        self.split_btn.grid(row=0, column=2, padx=10)

        self.deal_btn = tk.Button(self.button_frame, text="New Game", command=self.handle_newgame, width=15, font=("Arial", 12))
        self.deal_btn.grid(row=0, column=3, padx=10)
        
        # save button
        self.save_btn = tk.Button(self.button_frame, text="Save", command=self.handle_save, width=10, font=("Arial", 12))
        self.save_btn.grid(row=0, column=4, padx=10)

        # enable multiplayer mode
        self.mp_btn = tk.Button(self.button_frame, text="Multiplayer", command=self.start_multiplayer, width=12, font=("Arial", 12))
        self.mp_btn.grid(row=0, column=5, padx=10)

         # Button to display the shared game history leaderboard
        self.leaderboard_btn = tk.Button(
           self.button_frame,
           text="Shared Leaderboard",
           command=self.show_network_leaderboard,
           width=20,
           font=("Arial", 12)
        )
        self.leaderboard_btn.grid(row=1, column=0, columnspan=6, pady=10)



    def update_hand_labels(self):
        self.player_cards_label.config(text=", ".join(self.player_hand.cards) if self.player_hand.cards else "[no cards]")
        
        # Display the player's score with a breakdown of each card's value
        score_text = f"Score: {self.player_hand.score_display()}"
        if self.player_hand.cards:
            score_text += f"   ({self.player_hand.score_breakdown()})"
        self.player_score_label.config(text=score_text, fg="red" if self.player_hand.is_bust() else "lightgray")
        self.odds_label.config(text="")
        self.odds_btn.config(state="disabled" if self.game_over else "normal")

        if self.game_over or not self.hole_card:
            self.dealer_cards_label.config(text=", ".join(self.dealer_hand.cards) if self.dealer_hand.cards else "[no cards]")
            self.dealer_score_label.config(text=f"Score: {self.dealer_hand.score_display()}", fg="red" if self.dealer_hand.is_bust() else "white")

        # else code runs only when hole card rules are active
        else:
            visible_card = self.dealer_hand.cards[1] if self.dealer_hand.cards else ""
            self.dealer_cards_label.config(text=f"[? ?], {visible_card}" if visible_card else "[no cards]")
            visible_score = Deck.CARD_VALUES[visible_card.split()[0]] if visible_card else 0
            self.dealer_score_label.config(text=f"Score: {visible_score}", fg="white")

        if not self.game_over and self.dealer_hand.cards:
            visible = [self.dealer_hand.cards[1]] if self.hole_card else self.dealer_hand.cards
            self.dealer_hint_label.config(text=format_bust_hint(visible))
        else:
            self.dealer_hint_label.config(text="")

    def finish_game(self, message):
        self.game_over = True
        self.update_hand_labels() # update again to display final score
        self.status_label.config(text=message)
        self.hit_btn.config(state="disabled")
        self.stand_btn.config(state="disabled")
        self.deal_btn.grid()

        # Submit the completed single-player game to shared history
        if not self.multiplayer and not self.history_submitted:
            player_score = self.player_hand.score()
            dealer_score = self.dealer_hand.score()
            result = message


            self.save_network_game(player_score, dealer_score, result)
            self.history_submitted = True


        self.save_btn.grid_remove() # prevent saving of done game
        

        if self.message_timer is not None:
            self.root.after_cancel(self.message_timer)
            self.message_timer = None

    def handle_newgame(self):
        # button action for new game

        # handle multiplayer first so things dont break
        if self.multiplayer:
            resp = self.client.send_action({"action": "START"})
            if not resp.get("ok"):
                self.status_label.config(text=resp.get("error", "Cannot start yet."))
            return

        # if multiplayer was not chosen, disable multiplayer entirely (by just hiding the button)
        self.mp_btn.grid_remove()

        # remove the newgame button until game has ended
        self.deal_btn.grid_remove()

        self.status_label.config(text="Game Started!")
        if self.message_timer is not None:
            self.root.after_cancel(self.message_timer)
        self.message_timer = self.root.after(1000, self.clear_message)
    
        # Create a fresh deck and empty hands
        self.deck.resetDeck()
        self.player_hand = Hand("Player", show_soft=self.show_soft)
        self.dealer_hand = Hand("Dealer", show_soft=self.show_soft)

        # Deal two cards to each hand
        for _ in range(2):
            self.player_hand.add_card(self.deck.dealCard())
            self.dealer_hand.add_card(self.deck.dealCard())

        self.game_over = False
        self.history_submitted = False
        self.hit_btn.config(state="normal")
        self.stand_btn.config(state="normal")
        self.update_hand_labels()

        if self.player_hand.is_blackjack() and self.dealer_hand.is_blackjack():
            self.finish_game("Both have blackjack! Tie!")
        elif self.player_hand.is_blackjack():
            self.finish_game("Blackjack! Player wins!")
        elif self.dealer_hand.is_blackjack():
            self.finish_game("Dealer has blackjack! Dealer wins!")
        else:
            self.status_label.config(text="Game started! Hit or Stand.")

            # fixed unintended indentation error that I don't think affected much -zay
            # show the player action buttons
            self.hit_btn.grid()
            self.stand_btn.grid()
            # self.split_btn.grid()
            self.save_btn.grid()



    def handle_hit(self):
        # button action for hit

        # handle multiplayer first so things dont break
        if self.multiplayer:
            resp = self.client.send_action({"action": "HIT"}) # send hit request
            if not resp.get("ok"): # handle any error
                self.status_label.config(text=resp.get("error", "Hit failed."))
            return # force return so remaining code doesnt run

        if self.game_over:
            return
        
        self.status_label.config(text="Player hits")

        if self.message_timer is not None: # if there is an existing timer
            self.root.after_cancel(self.message_timer) # cancel previous 1s timer
        self.message_timer = self.root.after(1000, self.clear_message) # make new 1s timer
        
        
        # draw card from deck, add to player hand
        card = self.deck.dealCard()
        self.player_hand.add_card(card)

        self.update_hand_labels()

        if self.player_hand.is_bust():
            self.finish_game("Player busts! Dealer wins.")
        else:
            self.status_label.config(text="Player hits. Hit or Stand?")

        # automatic stand after reaching blackjack
        if self.player_hand.is_blackjack():
            self.handle_stand()

        # edge case: reaching 21 after hit does not auto stand
        if self.player_hand.score() == 21:
            self.handle_stand()
        
    def handle_stand(self):
        # button action for stand/pass

        # handle multiplayer first
        if self.multiplayer:
            resp = self.client.send_action({"action": "STAND"})
            if not resp.get("ok"):
                self.status_label.config(text=resp.get("error", "Stand failed."))
            return

        if self.game_over:
            return

        # The dealer draws until reaching at least 17.
        while self.dealer_hand.score() < 17:
            self.dealer_hand.add_card(self.deck.dealCard())

        self.update_hand_labels()

        if self.dealer_hand.is_bust():
            self.finish_game("Dealer busts! Player wins!")
        elif self.player_hand.score() > self.dealer_hand.score():
            self.finish_game("Player wins!")
        elif self.player_hand.score() < self.dealer_hand.score():
            self.finish_game("Dealer wins!")
        else:
            self.finish_game("Tie game!")

        ## why did I do this when finish game handles disabling the buttons anyways - zay
        # # again, disable action buttons
        # self.hit_btn.grid()
        # self.stand_btn.grid()
        # # self.split_btn.grid()

        # # re-show the new game button
        # self.deal_btn.grid()


    def handle_split(self):
        # Splitting is not implemented yet.
        pass

    def handle_odds(self):
        if self.game_over:
            return

        self.odds_btn.config(state="disabled")
        self.odds_label.config(text="Asking the server...")

        player_cards = list(self.player_hand.cards)
        unseen_cards = list(self.deck.deck)

        if self.hole_card:
            unseen_cards.append(self.dealer_hand.cards[0])

        # Run the request on a background thread to prevent the GUI from freezing
        worker = threading.Thread(target=self.odds_worker, args=(player_cards, unseen_cards), daemon=True)
        worker.start()
        self.root.after(100, self.check_odds_queue)

    def odds_worker(self, player_cards, unseen_cards):
        # Pass the server response to the main thread through the queue
        reply = request_odds(player_cards, unseen_cards)
        self.odds_queue.put((player_cards, reply))

    def check_odds_queue(self):
        # Check for a response every 100 ms without blocking the GUI
        try:
            player_cards, reply = self.odds_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self.check_odds_queue)
            return

        if self.game_over:
            return

        self.odds_btn.config(state="normal")

        # Ignore outdated results if the player's hand has changed
        if player_cards != self.player_hand.cards:
            return

        if reply.get("ok"):
            one, two, three = reply["bust_chances"]
            self.odds_label.config(text=f"Chance of busting if you hit: 1 card {one:.0%}  |  2 cards {two:.0%}  |  3 cards {three:.0%}")
        else:
            self.odds_label.config(text="Odds unavailable - is gameplay_server.py running?")

    def clear_message(self):
        self.status_label.config(text="")
        self.message_timer = None


    def handle_save(self):
        # Ensure there is data to save in the first place
        if self.deck and self.player_hand and self.dealer_hand:
            # default to slot 42 if no slot was specified
            slot = self.save_slot if self.save_slot else 42
            
            self.deck.saveDeck(slot)
            save_hands(slot, [self.player_hand, self.dealer_hand])
            
            self.status_label.config(text=f"Game saved to slot {slot}!")
            if self.message_timer:
                self.root.after_cancel(self.message_timer)
            self.message_timer = self.root.after(2000, self.clear_message)


    def load_game(self, slot):
        # call load code
        self.deck.loadDeck(slot)
        hands = load_hands(slot, self.show_soft)
        
        # verify both hands loaded correctly
        if len(hands) == 2:
            self.player_hand = hands[0]
            self.dealer_hand = hands[1]

            # enable game buttons
            self.game_over = False
            self.hit_btn.config(state="normal")
            self.stand_btn.config(state="normal")
            self.hit_btn.grid()
            self.stand_btn.grid()

            self.save_btn.grid()

             # re hide new game button
            self.deal_btn.grid_remove()
            
            self.update_hand_labels()
            self.status_label.config(text=f"Loaded save {slot} successfully!")
        else:
            # invalid loading
            self.status_label.config(text="Save invalid.")


    # MULTIPLAYER CODE FUNCTIONS

    def start_multiplayer(self):
        self.client = GameplayClient()

        # check if server is active. if not, return immediately to avoid more errors.
        try:
            self.client.connect()
        except OSError as e:
            self.status_label.config(text=f"Server Offline")
            print(f"{e}")
            return

        # attempt to join server
        join_resp = self.client.send_action({"action": "JOIN"})
        if not join_resp.get("ok"):
            self.status_label.config(text=join_resp.get("error", "Could not join."))
            self.client.close()
            return

        # set multiplayer flags, remove multiplayer button
        self.multiplayer = True
        self.seat = join_resp["seat"]
        self.is_host = join_resp["is_host"]
        self.mp_btn.grid_remove()

        # host (Player 1) opens the lobby for 2 players, currently hardcoded 2p, need to set one more flag before launching maybe
        if self.is_host:
            self.client.send_action({"action": "SET_PLAYERS", "count": 2})
            self.status_label.config(text="Seat 1: Waiting for Player 2...")
        else:
            self.deal_btn.grid_remove() # hide game start button for player 2
            self.status_label.config(text="Seat 2: Waiting for Host to start...")
        self.stop_event.clear()
        threading.Thread(target=self.poll_server_loop, daemon=True).start()
        # daemon thread to keep asking the server for STATE, prevents weird behaviour on unexpected connection loss because otherwise poll_server will just keep running and stop it from closing

        self.process_server_updates()

    def poll_server_loop(self):
        while not self.stop_event.is_set():
            state = self.client.send_action({"action": "STATE"})
            self.state_queue.put(state)
            self.stop_event.wait(0.5)

    # the below two functions were (mostly) written by AI, no issues so far from my testing
    # confines server action requests into a queue as calling tkinter functions directly can cause errors when multiple requests arrive at the same time
    def process_server_updates(self):
        while not self.state_queue.empty():
            state = self.state_queue.get_nowait()
            self.apply_server_state(state)

        if self.multiplayer and not self.stop_event.is_set():
            self.root.after(100, self.process_server_updates) # recursive condition to manage queue


    def apply_server_state(self, state):
        # handle unexpected connection loss
        if not state.get("ok"):
            self.status_label.config(text=state.get("error", "Connection error"))
            return

        # get phase state to determine if in play or waiting for players
        phase = state.get("phase")

        # initial phase for players to join, currently hardcoded to 2 players
        if phase == "lobby":
            joined = state.get("joined_players", 0)
            target = state.get("target_players")

            if self.is_host and state.get("can_start"):
                self.status_label.config(text="Player 2 joined! Click New Game to start.")
                self.deal_btn.grid()

            elif self.is_host:
                self.status_label.config(text=f"Lobby ({joined}/{target}): Waiting for Player 2...")

        # gameplay phase
        elif phase == "playing":
            # hide and show relevant buttons
            self.deal_btn.grid_remove()
            self.hit_btn.grid()
            self.stand_btn.grid()

            # get card details from server and display them
            cards = state.get("player_cards", [])
            visible_card = state.get("dealer_visible_card", "")
            self.player_cards_label.config(text=", ".join(cards))
            self.player_score_label.config(text=f"Score: {state.get('player_score', 0)}")
            self.dealer_cards_label.config(text=f"[? ?], {visible_card}")
            
            if visible_card: # precaution to handle unexpecteds situations where visible_card does not have anything in it, i.e. when dealer does not have cards in hand.
                visible_score = Deck.CARD_VALUES[visible_card.split()[0]]
                self.dealer_score_label.config(text=f"Score: {visible_score}")
                self.dealer_hint_label.config(text=format_bust_hint(visible_card))

            # check if it is the current player's turn and enable/disable button actions
            my_turn = state.get("active_seat") == self.seat
            btn_state = "normal" if my_turn else "disabled"
            self.hit_btn.config(state=btn_state)
            self.stand_btn.config(state=btn_state)
            self.status_label.config(text="Your turn!" if my_turn else f"Waiting for Player {state.get('active_seat')}...")

        elif phase == "finished":
            self.hit_btn.config(state="disabled")
            self.stand_btn.config(state="disabled")
            self.dealer_hint_label.config(text="")

            self.player_cards_label.config(text=", ".join(state.get("player_cards", [])))
            self.player_score_label.config(text=f"Score: {state.get('player_score', 0)}")
            self.dealer_cards_label.config(text=", ".join(state.get("dealer_cards", [])))
            self.dealer_score_label.config(text=f"Score: {state.get('dealer_score', 0)}")
            self.status_label.config(text=state.get("result", "Round over."))

            if self.is_host and state.get("can_start"):
                self.deal_btn.grid()

    # properly close the server connection: stop the running daemon thread, close connections and then delete the tkinter window
    def on_close(self):
        self.stop_event.set()
        if self.client:
            self.client.close()
        self.root.destroy()

    def save_network_game(self, player_score, dealer_score, result):
       """Send the completed game to the shared history server."""


       response = submit_game(
           player_name="Player",
           player_score=player_score,
           dealer_score=dealer_score,
           result=result
        )


       if response.get("status") == "success":
           print("Game submitted to shared history.")
       else:
           print(response.get("message", "Could not submit game history."))


    def show_network_leaderboard(self):
        """Request and display the shared leaderboard."""
       
       
        response = get_leaderboard(10)

        if response.get("status") != "success":
            messagebox.showerror(
                "History Server",
                response.get("message", "Could not load leaderboard.")
            )
            return 

        leaderboard = response.get("leaderboard", [])

        if not leaderboard:
            messagebox.showinfo(
                "Leaderboard",
                "No completed games have been submitted yet."
            )
            return 

        display_text = "SHARED BLACKJACK LEADERBOARD\n\n"

        for position, record in enumerate(leaderboard, start=1):
            display_text += (
                str(position) + ". "
                + record.get("player_name", "Player")
                + " - Score: "
                + str(record.get("player_score", 0))
                + " - "
                + record.get("result", "Unknown result")
                + "\n"
            ) 

        messagebox.showinfo("Leaderboard", display_text)




# lets you run python tui.py directly for debugging purposes
# intended starting point is blackjack.py
if __name__ == "__main__":
    from types import SimpleNamespace # intended to test tui.py directly for debug only
    root = tk.Tk()
    default_args = SimpleNamespace(
        show_soft="--show-soft" in sys.argv,
        hole_card="--hole-card" in sys.argv,
        load_save=None,
    )

    app = BlackjackUI(root, default_args)
    root.mainloop()
