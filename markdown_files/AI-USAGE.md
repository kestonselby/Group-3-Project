# AI Usage - policy and disclosure

This file has two halves. The **policy** is the course's rules on using AI assistants in
the group project; it does not change and you do not edit it. The **disclosure** is your
team's own record of what you actually used, and you update it before every checkpoint.

---

## Part 1 - The policy

The rule behind every line below: **you must be able to explain and modify any code you
submit.** At every checkpoint the TA asks each member about their own code. "The AI wrote
it" is not an answer your lab instructor will accept.

### The policy changes at the midterm

| When | Project work | What you may use AI for |
|------|--------------|-------------------------|
| Weeks 1-8 | Milestones 0, 1 and 2 | **Explanation only** |
| Weeks 9-12 | Milestone 3 | **AI-assisted coding allowed** |

Use a **free** model. This mirrors the practice labs, which switch at the same point.

### Weeks 1-8 - explanation only (Milestones 0, 1, 2)

You are welcome, and encouraged, to ask an AI assistant to **explain ideas**: what a class
is for, how `argparse` works, why a loop isn't terminating, what an error message means.

You may **not** have it generate code you then submit. The prototype and the application
your team hands in at Milestones 1 and 2 must be **your own work**. If a member cannot
explain code in their own slice, that is treated as a possible academic-integrity issue,
starting with a conversation.

### Weeks 9-12 - AI-assisted coding allowed (Milestone 3)

For the final milestone you may use a free AI model to help you **write** the networking,
concurrency, data-structure and algorithm code. Two conditions:

- **Do the thinking first.** Work out the design yourself - the message protocol, who does
  what, which data structure, which algorithm - and let the AI help with the
  implementation, not the decisions. Sketch your approach before you open the assistant.
- **You own the result.** You must understand every line you submit, and be able to modify
  it live at the presentation. If the AI produces incorrect code, **the errors are yours** -
  test it, and fix what's wrong.

### Always, at every milestone

- **Never paste in code you cannot explain.** This is the one rule that decides everything
  else.
- **Commits stay honest.** A commit in your name is work you did and can account for.
- **Disclose it below.** Using AI within the policy costs you nothing; not disclosing it
  is the problem.

---

## Part 2 - Your team's disclosure

Update this before **every** checkpoint, alongside `CONTRIBUTIONS.md`. One row per member
per milestone. Be specific - "explained how `asyncio.gather` works" and "drafted the
`handle_move` function, which I then rewrote to fit our protocol" are useful; "used AI a
bit" is not.

If a member used no AI at all for a milestone, write **none** in the tool column. That is
a perfectly good answer and is never held against you.

**What to write in "Used it for":** which part of *your slice*, and whether it was
explanation or generated code. If it was generated code (Milestone 3 only), say what you
changed and how you tested it.

### Milestone 1 - Core Prototype (explanation only)

| Student | AI tool(s) used | Used it for |
|---------|-----------------|-------------|
| <name>  |                 |             |
| <name>  |                 |             |
| <name>  |                 |             |
| <name>  |                 |             |
| <name>  |                 |             |

### Milestone 2 - Practical Application (explanation only)

| Student | AI tool(s) used | Used it for |
|---------|-----------------|-------------|
| Rayan   |    ChatGPT      | AI was used for programming concept explanations (argparse and file i/o), implementation planning, and help identifying logic errors. |
| Zay Ya  |    Gemini       | AI was used to diagnose errors and investigate possible solutions to a plan.  |
| Keston  |   ChatGPT       | AI was used for explaining File I/O and identify errors in my code for it and explaining why.            |
| <name>  |                 |             |

### Milestone 3 - Final Product (AI-assisted coding allowed)

| Student | AI tool(s) used | Used it for | Generated code? Where, and how you verified it |
|---------|-----------------|-------------|-----------------------------------------------|
| Rayan   |  ChatGPT        | AI was used for implementation planning, identifying bugs, and generated the base gameplay_server.py          |  generated code in gameplay_server.py. verified by running the gameplay server and ensuring two clients stay connected, report the correct active seat and each have their own hand.                                              |
| Zay Ya  |  Gemini         | AI used to plan multiplayer structure, generate multiplayer template for reference, identifying bugs and explaining code made by others | generated code in gameplay_client.py, verified by running the test script and testing with code from tui.py |
| Jerome  | Claude | Feature planning, code generation, concept explanations, and debugging  |  Generated code for Hand.py, score_odds.py, odds_network.py, gameplay_server.py, and tui.py. Tested by running Hand.py tests, sending ODDS requests, and using the Show Odds button with the server on and off  |
| Keston  |     ChatGPT            |   Used to plan the overall leaderboard structure, including how game records would be stored, submitted to a central server, and retrieved by clients. and helped with the shared leaderboard and generated few lines of code for it.It also provided some help on, TCP socket communication, and server-side threading.          |                                               |
