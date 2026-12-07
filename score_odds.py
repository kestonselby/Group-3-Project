from Deck import Deck
from Hand import Hand


def card_chances(unseen_cards):
    # Calculate the probability of drawing each card rank
    counts = {}
    for card in unseen_cards:
        rank = card.split()[0]
        counts[rank] = counts.get(rank, 0) + 1

    chances = {}
    for rank in counts:
        chances[rank] = counts[rank] / len(unseen_cards)
    return chances


def add_card(total, soft, rank):
    total += Deck.CARD_VALUES[rank]
    aces_as_11 = 1 if soft else 0

    if rank == "A":
        aces_as_11 += 1

    # Adjust Ace values to avoid busting
    while total > 21 and aces_as_11 > 0:
        total -= 10
        aces_as_11 -= 1

    return total, aces_as_11 > 0


def bust_chance(total, soft, hits_left, chances, memo):
    # Base cases
    if total > 21:
        return 1.0
    if hits_left == 0:
        return 0.0

    # Reuse previously calculated probabilities
    key = (total, soft, hits_left)
    if key in memo:
        return memo[key]

    chance = 0.0
    for rank in chances:
        new_total, new_soft = add_card(total, soft, rank)
        chance += chances[rank] * bust_chance(new_total, new_soft, hits_left - 1, chances, memo)

    # Store the result to avoid repeated calculations
    memo[key] = chance
    return chance


def get_odds(player_cards, unseen_cards, max_hits=3):
    hand = Hand("Odds")
    for card in player_cards:
        hand.add_card(card)

    total = hand.score()
    soft = hand.is_soft()

    chances = card_chances(unseen_cards)
    memo = {}
    results = []

    # Calculate the probability of busting within each number of hits
    for hits in range(1, max_hits + 1):
        results.append(round(bust_chance(total, soft, hits, chances, memo), 3))

    return {"score": total, "bust_chances": results}


# Test bust probabilities with different hands
if __name__ == "__main__":
    for cards in (["10 hearts", "6 clubs"], ["A hearts", "6 clubs"], ["5 hearts", "4 clubs"]):
        unseen = [card for card in Deck().deck if card not in cards]
        print(cards, "->", get_odds(cards, unseen))