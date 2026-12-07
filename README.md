# Blackjack

## The application

Blackjack: The casino card game where the end goal is to get as close to 21 without getting over, players play against the dealer.

[`MILESTONES.md`](MILESTONES.md). Name one of the suggestions, or describe your own idea.>

## The team

| Full name       | GitHub username |
|-----------------|-----------------|
| Keston Selby    | @kestonselby    |
| Rayan Mredha    | @rxyanZ1        |
| Jerome Laylo    | @Jeromieee      |
| Zay Ya Aung     | @RylCraig       |

Note:  Be sure to [add all of the group members to as collaborators on this repository](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/repository-access-and-collaboration/inviting-collaborators-to-a-personal-repository).

<!-- Fill this in at Milestone 0. Teams of four: delete the fifth row.
     The GitHub username must be the one that authors your commits, so your work in the
     history can be matched to you - check yours with:  git log --format='%an <%ae>'
     Who owns which slice, and what each member contributed, go in CONTRIBUTIONS.md. -->

## Running it

```
Singleplayer: Start code with "python blackjack.py"
In a second terminal, run "python history_server.py" to be able to view the leaderboard
In a third terminal, run "python gameplay_server.py" to be able to view your own odds

Enter number depending on choices:
   1. Start the blackjack game
   2. Access settings for gameplay
      - Hole card 
      - Soft hand
      - Load save
         - Enter save number to restore save when game is started
   3. View recorded history
   4. View hint for practice
   5. Exit program

Once the window opens, selecting "New Game" starts the singleplayer blackjack gameplay until the user closes the window.
At any point during the game, "Shared Leaderboard" can be accessed to view the leaderboard (Requires history_server.py)
"Show odds" can be clicked during the game and will display your chance of busting if you decide to hit. (Requires gameplay_server.py)
"Save" appears when the user is in play, users are able to save their game and load it when blackjack.py is next run.


Multiplayer:
On first terminal, run server with "python gameplay_server.py"
On second terminal, run "python history_server.py" to be able to view the leaderboard
On third terminal, run "python blackjack.py" and proceed through to start the game.
On fourth terminal, either run "python blackjack.py" or "python tui.py".

The player who clicks "Multiplayer" is designated as host, and will wait for the second player to join.
The second player can click the same button to connect to the host, and will have to wait for the host to click on "Start Game"

Blackjack game proceeds as normal, Player 1 (Host) moves until their turn is over, and Player 2 can only act after.
"Show odds" can be clicked during the game and will display your chance of busting if you decide to hit.
```

## Design

<Leave this until Milestone 3. Then add, in about a page: how the pieces fit together
(server, client, engine, storage), and a short **Big-O note** for the algorithm your team
implemented - what it does, its complexity, and why that is fast enough here.>

### Practice Hint — Backtracking Algorithm (Rayan)

The hint tries unused cards from a practice pool to reach exactly 21. It undoes each draw after exploring that branch and stops when it finds a solution, busts, or reaches the draw limit.

**Big-O** — For `n` candidate cards, `k` allowed draws, and `h` starting cards, worst-case time is `O((h + k) * n^k)`, including hand scoring. Extra space is `O(h + k)`. The menu uses five candidates and allows up to three draws.

### Big-O: bust odds(Jerome)
The algorithm calculates the chance of busting within 1-3 hits and uses memoization to avoid repeated calculation.

Big-O - for n unseen, S subproblems, and R card ranks, time complexity is O(n + S * R). The probablity calculation uses O(S + R) extra space. Without memoization, time complexity is O(R^k) for k hits.

### Algorithm Strategy and Big-O (Keston) 

The leaderboard uses a greedy selection algorithm. On each iteration,
the algorithm searches the remaining records for the highest player
score, selects that record, and removes it from the remaining list.
It repeats this process until the leaderboard reaches its requested
size or there are no records left.

If n is the number of stored records and k is the requested leaderboard
size, the algorithm takes O(k*n) time because each selection may scan
the remaining records. In the worst case, when all n records are
selected, the time complexity is O(n^2). Its additional space complexity
is O(n) because it uses a list copy of the stored records.

### Running the Network Feature

1. Open a terminal in the project folder.
2. Start the server with `python history_server.py`.
3. Start the Blackjack application in another terminal.
4. Start a second Blackjack application in another terminal to test
   multiple clients.
5. Complete a game in either client and submit the result.
6. Request the shared leaderboard from either client


## Required Files

| File | What it is |
|------|------------|
| [`MILESTONES.md`](MILESTONES.md) | **the project requirements** - all four milestones, what's due when |
| [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) | who owns which slice, and which commit proves each member did each topic |
| [`AI-USAGE.md`](AI-USAGE.md) | the AI policy, and your team's disclosure |

> **This file is yours.** The sections above are part of your Milestone 0 write-up - fill
> them in together, and fill in the slices table in `CONTRIBUTIONS.md` at the same time.
> From Milestone 1 on, grow "The application" and "Running it" into a real README for your
> project, and keep the team table, the tech plan, and these pointers.
