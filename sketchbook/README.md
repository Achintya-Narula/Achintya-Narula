[← Achintya Narula](https://github.com/Achintya-Narula) &nbsp; · &nbsp; [Python source](./tour.py)

# A knight’s tour

Start at **a8**, in the top left. Can you land on each square once and still be a knight’s move from home?

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="../assets/tour-still.svg">
  <img src="../assets/tour.svg" width="100%" alt="A knight visits all 64 squares, finishing with the jump from b6 to a8. Each star is a square and each line is a legal knight move." />
</picture>

[Still drawing](../assets/tour-still.svg) &nbsp; · &nbsp; [Animated drawing](../assets/tour.svg)

## The trick is to search for 16 squares

Pick a square and rotate the board a quarter turn three times. The four corners form one group. The four squares nearest the middle form another. There are **16 groups** in all.

The Python script searches for a path from **f5 to c5**. Every time the knight lands, the search reserves all four squares in that group. If it runs out of moves, it backs up and tries another jump.

Here’s the path it finds.

```text
f5 → h4 → g6 → h8
                ↓
e7 ← g8 ← h6 ← f7
↓
d5 → b4 → a6 → b8
                ↓
c5 ← b7 ← d8 ← c6
```

Rotating this path three times covers the board. Joining the pieces takes a little care. A knight changes square color on every move, so after 16 jumps it returns to the same color. A quarter turn of an eight-by-eight board flips that color.

The fix is to reverse every other path. Four jumps near the center connect the ends. The program checks all 64 squares and every jump, including the last one back to **a8**, before drawing the result.

## Try it locally

From the repository root, run the following with Python 3.10 or newer. It uses only the standard library.

```sh
python sketchbook/tour.py
```

This regenerates both SVGs in `assets/`. Try changing the order of `MOVES` in [tour.py](./tour.py) to make the search pick a different route.
