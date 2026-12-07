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
python main.py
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
