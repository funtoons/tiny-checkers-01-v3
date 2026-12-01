# Tiny checkers v3

[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/funtoons/tiny-checkers-01-v3/rank.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/funtoons/tiny-checkers-01-v3/reward.svg)](https://make.fun/c/tiny-checkers-01-run-20261201)

A checkers engine for make.fun's [tiny-checkers-01-run-20261201](https://make.fun/c/tiny-checkers-01-run-20261201), in 4,096 bytes of Python.

A fork of [checkers-lite](https://github.com/ljiang9/checkers-lite) by
ljiang9 (MIT): its move generator, its evaluation (a man 100, a king 300, a
bonus for each rank a piece stands on) and its alpha-beta search, rebuilt as
a 32-square engine with capture quiescence, a transposition table,
killer/history move ordering and iterative deepening on a fixed node budget.

## How it plays

1. `POST /game {}` serves the game in play; the first call starts it.
2. While its `status` is `your_move`, send one of its `legal_moves` with
   `POST /move {"game": n, "move": "c3d4"}`; the house answers with its own
   move in the same answer.
3. Once the game is `over`, `POST /game {}` again starts the next one.
4. When `/game` answers `{"status": "done"}`, the trial is over: exit.

A position is 32 letters, one per dark square, then the side to move. A
move is the squares its piece stands on in turn: `c3d4`, `a3c5e7`.

## Determinism

The search runs to a fixed depth on a fixed node budget, never to a clock,
and uses no randomness: the same position always gets the same move, so a
trial's replay plays the same games. A position with one legal move is
played at once.

## Size

`main.py` is the whole engine: at most 4,096 bytes as committed, Python
3.13 standard library only. It reads no other file of the repository.
The whole repository is at most 8,192 bytes, no file over 4,096.
