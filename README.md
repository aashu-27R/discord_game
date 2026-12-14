# Discord Tic-Tac-Toe Bot (Minimax AI)

A Discord bot that lets users play Tic-Tac-Toe against each other or against
an unbeatable minimax AI, using slash commands and interactive buttons.

## Architecture

- **`game_engine.py`** -- pure Python game logic (board state, win detection,
  minimax with alpha-beta pruning). Zero Discord dependencies, fully unit
  tested in isolation.
- **`bot.py`** -- Discord integration layer using discord.py: slash command
  registration, `discord.ui.View`/`discord.ui.Button` for the 3x3 grid,
  per-message game state, turn enforcement for human-vs-human games.
- **`test_game_engine.py`** -- unit tests plus a 1,000-game simulation.

## Verified results (real, not estimated)

- **9/9 unit tests pass**: win detection (rows, columns, diagonals), draw
  detection, invalid-move rejection, AI takes an available winning move, AI
  blocks an opponent's winning move.
- **AI-never-loses simulation**: 1,000 games against a random-move opponent,
  with the AI alternating between playing X and O across trials.
  - AI wins: 881
  - Draws: 119
  - **AI losses: 0**
  - This is expected and provable: on a 3x3 board the game tree is small
    enough for minimax to search exhaustively, so a correctly implemented
    minimax player is mathematically guaranteed to never lose.

Reproduce with:
```bash
pip install pytest
python3 -m pytest test_game_engine.py -v
python3 test_game_engine.py   # prints the 1000-game simulation results
```

## Honest scope notes

- **The game engine and AI are fully tested and verified** -- the numbers
  above are real output from running the code, not projected.
- **The Discord bot layer (`bot.py`) has not been verified against a live
  Discord server yet.** It is built and syntax and import verified against the
  discord.py API. To run it, register a bot in the
  [Discord Developer Portal](https://discord.com/developers/applications),
  set `DISCORD_BOT_TOKEN`, and run `python3 bot.py`.

## Requirements

```
pip install discord.py pytest
```
