from Hand import Hand

# m3 backtracking algorithm implementaion, tries cards from the practice pool 
# until a sequence is found which brings hand to exactly 21
def find_draws_to_21(starting_cards, card_pool, max_draws=3):
    # sets up a temp hand
    practice_hand = Hand("Practice")
    for card in starting_cards:
        practice_hand.add_card(card)

    chosen_cards = [] # holds cards being drawn and tried
    used_positions = set() # tracks which positions in the pool are already used in current path

    # checks whether current path is finished then tries more draws if possible
    def search():
        score = practice_hand.score()

        if score == 21:
            return chosen_cards.copy()
        
        if score > 21 or len(chosen_cards) >= max_draws:
            return None

        # chooses a card and explores
        for position, card in enumerate(card_pool):
            # if position is already used it's skipped
            if position in used_positions:
                continue

            # adds cards and positions to be checked
            practice_hand.add_card(card)
            chosen_cards.append(card)
            used_positions.add(position)
            
            # recursive call
            result = search()

            # removes the cards and positions after recursive call
            practice_hand.cards.pop()
            chosen_cards.pop()
            used_positions.remove(position)
            
            if result is not None:
                return result

        return None

    return search()