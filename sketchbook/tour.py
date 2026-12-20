"""Trace a closed knight's tour with 60 of 64 edges in quarter-turn symmetry."""

from pathlib import Path
from random import Random

MOVES = ((2, 1), (2, -1), (1, -2), (-1, -2),
         (-2, -1), (-2, 1), (-1, 2), (1, 2))


def rotate(square):
    x, y = square
    return 7 - y, x


def orbit(square):
    """The four squares that a quarter-turn can map to one another."""
    a = rotate(square)
    b = rotate(a)
    return frozenset((square, a, b, rotate(b)))


def quarter(square, used=frozenset()):
    """Find a path from f5 to c5 using one square from each rotational orbit."""
    if square == (2, 3):
        return (square,) if len(used) == 60 else None
    used = used | orbit(square)
    x, y = square
    for dx, dy in MOVES:
        a, b = x + dx, y + dy
        if 0 <= a < 8 and 0 <= b < 8 and (a, b) not in used:
            tail = quarter((a, b), used)
            if tail:
                return (square,) + tail
    return None


def closed_tour():
    """Return 64 distinct (column, row) pairs starting at a8, with a8 at (0, 0)."""
    # Sixteen moves preserve square color, but a quarter-turn changes it.
    # Reverse alternate arms to connect their ends with four central jumps.
    arm = quarter((5, 3))
    if not arm:
        raise ValueError("No quarter path found")
    half = arm + tuple(rotate(p) for p in reversed(arm))
    path = half + tuple(rotate(rotate(p)) for p in half)
    start = path.index((0, 0))
    path = path[start:] + path[:start]

    if len(path) != 64 or len(set(path)) != 64:
        raise ValueError("The tour must visit each square once")
    for (x, y), (a, b) in zip(path, path[1:] + path[:1]):
        if (a - x, b - y) not in MOVES:
            raise ValueError("Illegal knight move")
    return path


def notation(square):
    x, y = square
    return f"{'abcdefgh'[x]}{8 - y}"


def render(path, *, still=False):
    """Draw the complete tour first. Motion is an optional layer above it."""
    cycle = path + path[:1]
    points = [(x * 40 + 20, y * 40 + 20) for x, y in cycle]
    line = " ".join(f"{x},{y}" for x, y in points)
    # All jumps have the same length, so a constant stroke speed stays in sync.
    frames = "\n".join(
        f"{i * 100 / 64}% {{ transform:translate({x}px,{y}px) }}"
        for i, (x, y) in enumerate(points)
    )
    labels = "\n".join(
        f'<text x="0" y="{i * 60 + 40}">{i+1:02} / 64 &#160; {notation(a)} → {notation(b)}</text>'
        for i, (a, b) in enumerate(zip(cycle, cycle[1:]))
    )
    nodes = "".join(f"M{x} {y}h.01" for x, y in points[:-1])
    rng = Random(64)
    stars = "".join(f"M{rng.randrange(1000)} {rng.randrange(400)}h.1" for _ in range(340))
    animation = "" if still else f"""
@media (prefers-reduced-motion:no-preference) {{
 .live {{display:block}}
 .still {{display:none}}
 .spark {{animation:visit 48s linear infinite}}
 .trail {{animation:draw 48s linear infinite}}
 .moves {{animation:advance 48s steps(64,end) infinite}}
}}
@keyframes visit {{
{frames}
}}
@keyframes draw {{from {{stroke-dashoffset:64}} to {{stroke-dashoffset:0}}}}
@keyframes advance {{to {{transform:translateY(-3840px)}}}}
"""
    if still:
        labels = ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 400" role="img">
<title>A closed knight’s tour</title>
<desc>One knight visits all 64 squares exactly once, then returns to a8 from b6.</desc>
<style>
text {{fill:#ffeed2;font-family:Consolas,monospace;font-size:30px}}
.live {{display:none}}
{animation}
</style>
<defs>
 <pattern id="board" patternUnits="userSpaceOnUse" width="80" height="80">
  <rect width="80" height="80" fill="#0c1120"/>
  <path d="M0 0h40v40H0zM40 40h40v40H40z" fill="#222938"/>
 </pattern>
 <clipPath id="window"><rect width="470" height="60"/></clipPath>
 <radialGradient id="halo">
  <stop stop-color="#ff9336"/><stop offset="1" stop-color="#ff7230" stop-opacity="0"/>
 </radialGradient>
</defs>
<rect width="1000" height="400" fill="#070b16"/>
<path stroke="#ffeed2" stroke-width="1.6" stroke-linecap="round" opacity=".62" d="{stars}"/>
<g transform="translate(745 200)" stroke="#ffcb99" stroke-width=".85" fill="none" opacity=".68">
 <circle r="243"/><circle r="236" stroke-dasharray="3 8"/>
 <ellipse rx="362" ry="105" transform="rotate(-26)"/>
 <ellipse rx="368" ry="112" transform="rotate(-26)" stroke-dasharray="6 7"/>
</g>
<path fill="#ffeed2" d="M460 40q1 19 17 20q-16 1-17 20q-1-19-17-20q16-1 17-20Z"/>
<text x="48" y="113" style="font-size:24px;letter-spacing:4px;fill:#ff9a55">CHESS / PYTHON</text>
<text x="44" y="196" style="font:66px Georgia,serif;letter-spacing:-2px">A knight’s tour<tspan fill="#ff8739">.</tspan></text>
<path d="M48 231H451" stroke="#a87956" stroke-width="1.4"/>
<g transform="translate(48 253)" clip-path="url(#window)">
 <text class="still" y="40">64 squares · 1 orbit</text>
 <g class="live moves">{labels}</g>
</g>
<g transform="translate(585 40)">
 <rect x="-8" y="-8" width="336" height="336" fill="#070b16" stroke="#bb976e"/>
 <rect width="320" height="320" fill="url(#board)"/>
 <polyline points="{line}" fill="none" stroke="#b6a58f" stroke-width="1.7"/>
 <polyline class="live trail" points="{line}" fill="none" pathLength="64"
  stroke-dasharray="64 64" stroke="#ff8739" stroke-width="2.8"/>
 <path d="{nodes}" stroke="#ffeed2" stroke-width="7.5" stroke-linecap="round"/>
 <g class="live spark">
  <circle r="29" fill="url(#halo)"/>
  <circle r="10" fill="#ff8739" stroke="#fff6dc" stroke-width="2"/>
  <path d="M0-17Q1-1 17 0Q1 1 0 17Q-1 1-17 0Q-1-1 0-17Z" fill="#fff6dc"/>
 </g>
</g>
</svg>
"""


if __name__ == "__main__":
    output = Path(__file__).resolve().parents[1] / "assets"
    tour = closed_tour()
    for name, still in [("tour.svg", False), ("tour-still.svg", True)]:
        (output / name).write_text(render(tour, still=still), encoding="utf-8", newline="\n")
