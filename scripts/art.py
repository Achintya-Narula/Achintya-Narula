"""Self-contained plates for the profile. All coordinates are SVG user units."""

from math import cos, radians, sin
from random import Random
from xml.sax.saxutils import escape


INK = "#ffeed2"
VOID = "#070b16"
COPPER = "#ff8739"
BRASS = "#bb976e"
PERIOD = '<tspan fill="#ff8739">.</tspan>'

STYLE = """
text{font-family:Consolas,SFMono-Regular,monospace;fill:#ffeed2}
.display{font-family:Georgia,"Times New Roman",serif}
.label{fill:#ff9a55;letter-spacing:.9px}
.moving{display:none}
.wire{stroke:#bb976e;fill:none;stroke-width:1}
.draft{stroke:#ffeed2;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@keyframes glow{0%,100%{opacity:.56}55%{opacity:1}}
@media(prefers-reduced-motion:no-preference){
 .still{display:none}.moving{display:inline}
 .sketch{stroke-dasharray:1;animation:draw 1.3s ease-in-out both}
 .twinkle{animation:glow 4s ease-in-out infinite}
}
@media(prefers-reduced-motion:reduce){
 .moving{display:none}.still{display:inline}*{animation:none;filter:none}
}
"""

# Apply a stepped displacement only to narrow accents. The main ink stays crisp.
BOIL = """<filter id="boil" x="-5%" y="-15%" width="110%" height="130%">
<feTurbulence type="fractalNoise" baseFrequency=".11" numOctaves="1" seed="4" result="grain">
<animate attributeName="seed" calcMode="discrete" values="4;2;7;5;3;8" dur="1s" repeatCount="indefinite"/>
</feTurbulence>
<feDisplacementMap in="SourceGraphic" in2="grain" scale="1.5" xChannelSelector="R" yChannelSelector="G"/>
</filter>"""


def plate(title, width, height, body, defs="", css=""):
    if BOIL in defs:
        css += '@media(prefers-reduced-motion:no-preference){.ink{filter:url(#boil)}}'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}"
 viewBox="0 0 {width} {height}" role="img" aria-labelledby="title">
<title id="title">{escape(title)}</title>
<style>{STYLE}{css}</style>
<defs>{defs}</defs>
<rect class="paper" width="{width}" height="{height}" fill="{VOID}"/>
{body}
</svg>
"""


def star(x, y, scale, color=COPPER):
    return (f'<path transform="translate({x} {y}) scale({scale})" fill="{color}" '
            'd="M0-1Q.06-.09 .85 0Q.06 .09 0 1Q-.06 .09-.85 0Q-.06-.09 0-1Z"/>')


def ticks(count, radius, major=6):
    """A circular set of graduated marks."""
    parts = []
    for i in range(count):
        angle = radians(360 * i / count)
        end = radius + (7 if i % major == 0 else 2.5)
        a, b = sin(angle), cos(angle)
        parts.append(f'M{a*radius:.2f} {b*radius:.2f}L{a*end:.2f} {b*end:.2f}')
    return f'<path class="wire" opacity=".68" d="{"".join(parts)}"/>'


def divider(number, title, start):
    css = """@media(prefers-color-scheme:light){
    .paper{fill:#f6efe2}.display{fill:#1a1612}.label{fill:#77452a}.rule{stroke:#a87956}
    }"""
    body = f"""
<text class="label" x="22" y="49" font-size="24">0{number} //</text>
<text class="display" x="118" y="51" font-size="41">{escape(title)}{PERIOD}</text>
<g stroke="{BRASS}" class="rule ink" fill="none">
 <path d="M{start} 39H924m-30 4h30M965 39h16m-16 4h9"/>
 <path d="M{start} 35l4 4-4 4-4-4Z"/>
</g>
<g class="twinkle">{star(945, 39, 17)}</g>"""
    return plate(f"0{number} // {title}", 1000, 78, body, BOIL, css)


def orbit():
    # Back and front copies use the same clock and path. Split along the local
    # major axis, away from the centre, where the clipping planes exactly meet.
    defs = BOIL + """
<clipPath id="far"><rect x="-140" y="-140" width="280" height="140"/></clipPath>
<clipPath id="near"><rect x="-140" width="280" height="140"/></clipPath>
<radialGradient id="corona">
 <stop offset=".43" stop-color="#ff8739" stop-opacity=".7"/>
 <stop offset=".53" stop-color="#ff8739" stop-opacity=".23"/>
 <stop offset="1" stop-color="#070b16" stop-opacity="0"/>
</radialGradient>
<mask id="limb" maskUnits="userSpaceOnUse" x="-130" y="-130" width="260" height="260">
 <circle r="76" fill="white"/><circle r="51" fill="black"/>
</mask>
<g id="knight">
 <circle r="15" fill="#0c1120" stroke="#ff8739" stroke-width="1.3"/>
 <path fill="#ffeed2" d="M-7 7Q-6 3-2 0L-6 2L-9-1L-5-6L-5-11L-1-8Q8-8 7 7ZM-8 8H8V10H-8Z"/>
 <path fill="none" stroke="#070b16" d="M0-6Q6-4 5 6M-4-4h1.8"/>
</g>
<g id="moon">
 <circle r="7" fill="#ff9a55" stroke="#070b16" stroke-width="2"/>
 <circle cx="2" cy="1" r="4.9" fill="#222938"/>
</g>"""
    rng = Random(41)
    sky = "".join(f'M{rng.randrange(-136,137)} {rng.randrange(-136,137)}h.1'
                  for _ in range(260))
    body = f"""<g transform="translate(140 140)">
<path d="{sky}" stroke="{INK}" stroke-linecap="round" opacity=".7"/>
<circle r="110" fill="url(#corona)"/>
<g class="wire" opacity=".52">
 <circle r="110"/><circle r="106" stroke-dasharray="2 5"/>
 <path d="M0-130V130M-130 0H130M-87-87L87 87M-87 87L87-87" stroke-dasharray="3 6"/>
</g>
{ticks(144, 113, 12)}
<g class="moving">
 <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="80s" repeatCount="indefinite"/>
 <path d="M-3-126H3L0-119Z M-3 126H3L0 119Z" fill="{COPPER}"/>
</g>
<g class="twinkle">{star(-99, -84, 10)}{star(99, 84, 8, INK)}{star(56,-87,6,INK)}</g>"""
    # Individual short circular cuts suggest a copperplate hatch around the rim.
    body += '<g mask="url(#limb)" fill="none">'
    for i in range(26):
        radius = round(51 + .93 * i, 2)
        body += (f'<circle r="{radius}" stroke="{INK if i%4==0 else COPPER}" '
                 f'stroke-dasharray="{rng.randint(4,95)} {rng.randint(4,35)}" '
                 f'stroke-dashoffset="{i*7}" opacity="{.96-i*.032:.2f}"/>')
    body += '</g>'

    def layer(side):
        path = "M-117 0A117 36 0 1 1 117 0A117 36 0 1 1-117 0Z"
        ring = f"""<g transform="rotate(-23)" clip-path="url(#{side})">
<ellipse rx="117" ry="36" fill="none" stroke="{COPPER}"/>
<ellipse rx="124" ry="39" class="wire" stroke-dasharray="2 5" opacity=".7"/>"""
        for icon, delay, x in (("knight", 0, -117), ("moon", -8, 117)):
            ring += f"""
<g class="moving">
 <animateMotion path="{path}" begin="{delay}s" dur="16s" repeatCount="indefinite"/>
 <use href="#{icon}" transform="rotate(23)"/>
</g>
<use class="still" href="#{icon}" transform="translate({x} 0) rotate(23)"/>"""
        return ring + "</g>"

    body += layer("far") + f"""
<circle r="53" fill="{VOID}" stroke="{INK}" stroke-width="1.6"/>
<circle r="49.5" class="ink" stroke="{COPPER}" fill="none" stroke-width=".8"/>
<text x="-4" text-anchor="middle" y="19" class="display" font-size="63">A{PERIOD}</text>
""" + layer("near") + "</g>"
    return plate("A knight and a moon orbit Achintya’s monogram.", 280, 280, body, defs)


def process():
    # Lens, exploded layers, load trace and verification seal.
    stages = (
        ("QUESTION", "Find the limit", "M-2-5a22 22 0 1 1-44 0a22 22 0 1 1 44 0M-8 11L11 30M-34-5h20m-10-10v20", 16),
        ("ARCHITECT", "Set the rules", "M-35-13L0-30L35-13L0 4ZM-35 0L0 17L35 0M-35 13L0 30L35 13M0 4V30", 0),
        ("STRESS-TEST", "Race or replay", "M-36 4H-23L-16-13L-6 25L5-30L16 13L23 4H36", 0),
        ("VERIFY", "Check the result", "M0-29L26-18V1Q25 18 0 31Q-25 18-26 1V-18ZM-13 0L-3 10L14-9", 0),
    )
    body = '<path class="wire" opacity=".4" d="M25 69H975M25 73H975" stroke-dasharray="1 6"/>'
    for i, (name, caption, icon, offset) in enumerate(stages):
        x = 125 + 250 * i
        body += f"""
<g transform="translate({x} 71)" text-anchor="middle">
 {ticks(48, 49)}
 <circle r="44" class="wire"/><circle r="40" fill="{VOID}" stroke="#222938"/>
 <path d="{icon}" transform="translate({offset} 0)" class="draft" opacity=".47"/>
 <path d="{icon}" transform="translate({offset} 0)" class="draft sketch" pathLength="1"
 style="animation-delay:{i*.88:.2f}s"/>
 <text y="89" class="label" font-size="21">0{i+1} {name}</text>
 <text y="126" class="display" font-size="29">{caption}</text>
</g>"""
        if i != 3:
            path = f'M{x+62} 71h38q16 0 16-17V36q0-17 16-17h56'
            body += f"""
<path d="{path}" class="wire" stroke-dasharray="5 4"/>
<path d="M{x+182} 14l7 5-7 5" stroke="{COPPER}" fill="none"/>
<g class="moving">{star(0, 0, 8)}
 <animateMotion path="{path}" dur="5.4s" begin="-{5.4-1.8*i:.1f}s" repeatCount="indefinite"
 calcMode="linear" keyPoints="0;1;1" keyTimes="0;.333;1"/>
 <animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.27;.333;1" dur="5.4s"
 begin="-{5.4-1.8*i:.1f}s" repeatCount="indefinite"/>
</g>"""
    return plate("Question, architect, stress-test and verify.", 1000, 224, body)


def metrics():
    values = (
        ("CAMPUSQUEUE", "3 / 17", "Booked / waiting"),
        ("CHURN", "0.8486", "Test ROC-AUC"),
        ("CHURN", "+23.55 pp", "Recall gain"),
        ("WAREHOUSE", "0", "Duplicate keys"),
        ("TRACKER", "22", "Automated tests"),
    )
    body = ""
    for i, (source, value, label) in enumerate(values):
        x = 100 + i * 200
        body += f"""
<g transform="translate({x} 0)" text-anchor="middle">
 <rect x="-96" y="5" width="192" height="152" fill="#0c1120" stroke="#a87956" stroke-opacity=".7"/>
 <path d="M-96 20V5h15M81 157h15v-15" stroke="{BRASS}" fill="none"/>
 <path d="M-68 24H-13M13 24H68" class="wire" opacity=".7"/>
 <g class="twinkle" style="animation-delay:-{i*.7:.1f}s">{star(0,24,10)}</g>
 <text y="54" class="label" font-size="18">{source}</text>
 <text y="101" class="display" font-size="{37 if i==2 else 46}">{value}</text>
 <text y="135" class="display" font-size="22">{label}</text>
</g>"""
    return plate("CampusQueue, 3 confirmed and 17 waiting. Customer Churn, 0.8486 test ROC-AUC "
                 "and a 23.55 percentage point recall gain. Sales Warehouse, no duplicate keys. "
                 "Placement Tracker, 22 automated tests.", 1000, 162, body)


def stack():
    groups = (
        ("Backend & Data", "Java 17 · Spring Boot · PostgreSQL", "SQL Server · T-SQL · Docker"),
        ("ML & Analytics", "Python · scikit-learn · XGBoost", "pandas · SHAP · Power BI"),
        ("Web & Full-Stack", "TypeScript · React · Next.js", "Node.js · Express · REST APIs"),
        ("AI Workflow", "Anthropic API · Local context", "Prompt design · Input validation"),
    )
    body = f"""<path d="M500 18V282M22 150H978" class="wire" opacity=".54"/>
<circle cx="500" cy="150" r="16" fill="{VOID}" stroke="{BRASS}"/>{star(500,150,10)}"""
    for i, (name, first, second) in enumerate(groups):
        tilt = -32 - 25*i
        body += f"""
<g transform="translate({32 + 500 * (i%2)} {47 + 150 * (i//2)})">
 <g class="wire" transform="translate(18 -11) rotate({tilt})">
  <circle r="14"/><ellipse rx="22" ry="7"/>
  <circle cx="-19" cy="3.5" r="2.6" fill="{INK}" stroke="none"/>
 </g>
 <g class="twinkle">{star(18, -11, 10)}</g>
 <text x="54" class="display" font-size="32">{escape(name)}{PERIOD}</text>
 <text y="39" font-size="21">{first}</text>
 <text y="72" font-size="21">{second}</text>
</g>"""
    return plate("Tools and techniques used in selected projects", 1000, 300, body)


def assets():
    headings = (
        ("about", "About", 266),
        ("process", "Engineering Process", 520),
        ("impact", "Proof & Metrics", 440),
        ("work", "Selected Work", 412),
        ("stack", "Stack", 252),
        ("path", "Experience & Recognition", 627),
        ("live", "Live Telemetry", 430),
    )
    files = {f"h-{slug}.svg": divider(i, title, start)
             for i, (slug, title, start) in enumerate(headings, 1)}
    files.update({"orbit.svg": orbit(), "process.svg": process(),
                  "metrics.svg": metrics(), "stack.svg": stack()})
    return files
