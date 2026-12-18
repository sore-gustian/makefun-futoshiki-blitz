# Futoshiki Blitz Solver

A Python solver for batches of Futoshiki puzzles: Latin-square grids
with inequality clues between neighbouring cells, solved by
constraint propagation before any guessing starts.

Entry for the make.fun bounty: https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

[![make.fun](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/sore-gustian/makefun-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/sore-gustian/makefun-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Run `python3 main.py`; it reads the one file in `/input` and writes
the solved grids to the matching `.out` file in `/output`, one grid
after another in input order.

Each cell keeps its possible values as a bitmask. A work queue holds
the cells whose masks just shrank, so propagation only revisits
cells that can still change something. A settled cell removes its
value from its row and column. An inequality trims both ends even
while both cells are open: the smaller cell must stay below the
larger cell's biggest remaining value, and the larger cell must
stay above the smaller cell's smallest, so bounds travel through
empty cells instead of waiting for them to fill.

After propagation settles, any value that fits in only one cell of
a row or column is placed there, which settles more cells and feeds
the queue again. Only when deduction runs out does the solver
branch, on the open cell with the fewest values left, copying the
masks so a wrong guess is abandoned by simply dropping the copy.
Peer lists, units and bound masks are built once per grid size and
shared across the batch.
