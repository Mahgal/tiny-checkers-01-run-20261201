# tiny-checkers-01-run-20261201 entry

A checkers engine in 4,096 bytes of Python (compressed payload in `main.py`),
for the make.fun bounty tiny-checkers-01-run-20261201.

Bitboard move generation, negamax alpha-beta search with a transposition
table, killers and history ordering, capture extensions, and an evaluation
with material, piece-square terms, mobility, runaway men and king endgame
terms. Search runs to a fixed node budget, never a clock, so replays match.
