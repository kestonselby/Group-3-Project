# Computes the probability that a Blackjack dealer busts given their visible upcard.

from Deck import Deck

# Probability of drawing each card value from a standard deck:
# - Cards 2 through 9 each appear in 4 of 52 cards (1/13)
# - 10, J, Q, K all have value 10 and appear in 16 of 52 cards (4/13)
# - Ace has value 11 (can soften to 1) and appears in 4 of 52 cards (1/13)
CARD_PROBABILITIES = [
    (2, 1 / 13),
    (3, 1 / 13),
    (4, 1 / 13),
    (5, 1 / 13),
    (6, 1 / 13),
    (7, 1 / 13),
    (8, 1 / 13),
    (9, 1 / 13),
    (10, 4 / 13),
    (11, 1 / 13),  # Ace
]


def dealer_bust_probability(visible_cards):
    """
    Return the probability (0.0 to 1.0) that the dealer busts,
    starting from a single visible upcard (e.g. "6 spades" or "K").
    """

    if isinstance(visible_cards, str):
        visible_cards = [visible_cards]

    # Calculate starting total and soft-Ace status from all visible cards
    start_total = 0
    aces = 0
    for card in visible_cards:
        rank = card.split()[0]
        start_total += Deck.CARD_VALUES[rank]
        if rank == "A":
            aces += 1

    # Convert Aces from 11 to 1 if already over 21
    while start_total > 21 and aces > 0:
        start_total -= 10
        aces -= 1

    start_soft = aces > 0
    memo = {}

    def solve(total, has_soft_ace):
        # Base case 1: Dealer went over 21 -> 100% chance of bust
        if total > 21:
            return 1.0

        # Base case 2: Dealer stands on 17 or higher -> 0% chance of bust
        if total >= 17:
            return 0.0

        # DP lookup: return cached result if we already solved this state
        state = (total, has_soft_ace)
        if state in memo:
            return memo[state]

        bust_chance = 0.0

        # Try every possible next card the dealer could draw
        for card_value, prob in CARD_PROBABILITIES:
            if card_value == 11:
                # If an Ace fits as 11 without busting, keep it soft;
                # otherwise count it as 1 right away.
                if total + 11 <= 21:
                    next_total = total + 11
                    next_soft = True
                else:
                    next_total = total + 1
                    next_soft = has_soft_ace
            else:
                next_total = total + card_value
                next_soft = has_soft_ace

            # If the hand busts while holding a soft Ace, convert that Ace from 11 to 1
            if next_total > 21 and next_soft:
                next_total -= 10
                next_soft = False

            # Add weighted probability of busting from the resulting state
            bust_chance += prob * solve(next_total, next_soft)

        # Store result in the memo table before returning
        memo[state] = bust_chance
        return bust_chance

    return solve(start_total, start_soft)


def format_bust_hint(visible_cards):
    """Format the probability as a short string for the Tkinter UI."""
    percent = dealer_bust_probability(visible_cards) * 100
    return f"Dealer Bust Chance: {percent:.1f}%"


# test
if __name__ == "__main__":
    print(f"{format_bust_hint("2 spades")}")
    print(f"{format_bust_hint("6 hearts")}")
    print(f"{format_bust_hint("10 clubs")}")
    print(f"{format_bust_hint("A diamonds")}")
    print("------------------")
    print(f"{format_bust_hint(["10 spades", "6 hearts"])}")
    print(f"{format_bust_hint(["10 spades", "7 hearts"])}")
    print(f"{format_bust_hint(["A spades", "5 hearts"])}")