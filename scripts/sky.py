"""Portable SVG illustrations. All visible data is public, UTC and dated."""
from datetime import timedelta
from math import cos, exp, pi, sin
from random import Random
from xml.sax.saxutils import escape

INK = "#070b16"
SKY = "#0c1120"
SLATE = "#222938"
MILK = "#ffeed2"
FIRE = "#ff8739"
AMBER = "#ff9a55"
BRASS = "#bb976e"


def label(x, y, value, size=20, color=MILK, anchor="start", attrs=""):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" {attrs}>{escape(str(value))}</text>')


def canvas(title, h, body, css=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 {h}" role="img">
<title>{escape(title)}</title>
<style>
text{{font-family:Consolas,SFMono-Regular,monospace}}
.book{{font-family:Georgia,serif;letter-spacing:-3px}}
@keyframes glow{{to{{opacity:.4}}}}
@keyframes show{{from{{opacity:.55}}to{{opacity:1}}}}
@media(prefers-reduced-motion:no-preference){{
 .beacon{{animation:glow 2.9s ease-in-out infinite alternate}}
 .enter{{animation:show .55s both;animation-delay:var(--d,0s)}}
 {css}
}}
@media(prefers-reduced-motion:reduce){{.motion{{display:none}}}}
</style>
<rect width="1080" height="{h}" fill="{INK}"/>
{body}
</svg>
"""


def stars(rng, count, height):
    specks = "".join(f"M{rng.randrange(1080)} {rng.randrange(height)}h.2" for _ in range(count))
    return f'<path stroke="{MILK}" stroke-width="1.3" stroke-linecap="round" opacity=".61" d="{specks}"/>'


def orbit(weeks, cx, cy):
    """Smooth weekly bins. Close the polar spline across the year boundary."""
    scale = max(1, max(weeks))
    weights = [exp(-0.5 * (k/1.22)**2) for k in range(-4, 5)]
    smooth = [sum(weeks[(i+k-4) % 52]*w for k, w in enumerate(weights)) /
              sum(weights) / scale for i in range(52)]
    a = []
    for i, v in enumerate(smooth):
        angle = 2*pi*i/52 - pi/2
        r = 107 + 32*v
        a.append((cx+r*cos(angle), cy+r*sin(angle)))
    out = []
    for i, (x, y) in enumerate(a):
        u, v = a[i-1]
        j, k = a[(i+1) % 52]
        q, t = a[(i+2) % 52]
        d = (f'M{x:.1f} {y:.1f}C{x+(j-u)/6:.1f} {y+(k-v)/6:.1f} '
             f'{j-(q-x)/6:.1f} {k-(t-y)/6:.1f} {j:.1f} {k:.1f}')
        out.append(f'<path d="{d}" stroke="{FIRE}" stroke-width="{1+6*smooth[i]:.1f}" '
                   f'opacity="{.38+.62*weeks[i]/scale:.2f}"/>')
    if max(weeks):
        i = max(range(52), key=lambda k: (weeks[k], k))
        x, y = a[i]
        out.append(f'<g transform="translate({x:.1f} {y:.1f})" stroke="{MILK}">'
                   '<circle r="10"/><circle r="3" fill="#ff8739"/>'
                   '<path d="M0-17V-6M0 6V17M-17 0H-6M6 0H17"/></g>')
    return "".join(out)


def horizon(rng):
    # An edge-on disk, a lensed far side, then a swath of fine foreground arcs.
    strokes = []
    for i in range(125):
        r = rng.uniform(90, 130)
        a = rng.randrange(-20, 16)
        shift = int((r-90)/2)
        wing = rng.randrange(228, 366)
        if i < 80:
            d = (f'M-{wing} {a}C-96 {a-15} -{int(r)} -{int(r)} 0 -{int(r)}'
                 f'S99 {a-21} {wing} {a}')
        else:
            d = (f'M-{wing} {a}Q-83 {a+shift*2+27} {wing} {a}'
                 f'Q0 {a-shift*2-26} -{wing} {a}')
        c = MILK if (r < 99 or i % 6 == 0) else FIRE
        strokes.append(f'<path d="{d}" stroke="{c}" opacity="{rng.uniform(.15,.79):.2f}" '
                       f'stroke-width="{rng.uniform(.35,1.6):.1f}"/>')
    return f"""<g transform="translate(778 164) rotate(-12)" fill="none">
<circle r="97" stroke="{FIRE}" stroke-width="22" opacity=".5" filter="url(#fog)"/>
<circle r="93" fill="{INK}" stroke="{AMBER}" stroke-width="3"/>
<circle r="90" stroke="{MILK}" opacity=".83"/>
<ellipse rx="269" ry="17" stroke="{FIRE}" stroke-width="22" filter="url(#fog)"/>
{''.join(strokes)}
<path d="M-285 2Q-155 36 284 3Q-124 33-285 2" fill="{MILK}"/>
<ellipse rx="319" ry="31" stroke="{AMBER}" stroke-dasharray="39 62 11 19" class="flow"/>
</g>"""


def header(data, today):
    rng = Random(590)
    weeks = data["commits"]
    peak = max(weeks)
    best = max(range(52), key=lambda i: (weeks[i], i))
    date = data.get("calendar_end", today) - timedelta(days=363 - 7*best)
    total = sum(weeks)
    noun = lambda n: "COMMIT" if n == 1 else "COMMITS"
    note = f"PEAK · {peak} {noun(peak)} · WK OF {date:%d %b}" if peak else "NO PUBLIC COMMITS"
    stamp = "PREVIEW · SAMPLE ONLY" if data["fake"] else f"{today:%d %b %Y} UTC".upper()
    css = """
    @keyframes drift{to{stroke-dashoffset:-262}}
    .flow{animation:drift 33s linear infinite}
    @keyframes trace{0%{stroke-dashoffset:440;fill-opacity:.38}100%{stroke-dashoffset:0;fill-opacity:1}}
    .name{animation:trace 1.8s ease-out}
    @keyframes titles{0%,27%{transform:translateY(0)}34%,60%{transform:translateY(-44px)}
    67%,93%{transform:translateY(-88px)}100%{transform:translateY(-132px)}}
    .roll{animation:titles 16s infinite}
    """
    captions = "".join(label(46, y, s, 22, AMBER, attrs='letter-spacing="2"')
                       for y,s in zip([288,332,376,420],
                       ["BACKEND ENGINEERING","APPLIED MACHINE LEARNING","DATA ENGINEERING","BACKEND ENGINEERING"]))
    title = f"""<g font-size="110" fill="{MILK}" stroke="{MILK}" stroke-width=".65" stroke-dasharray="440" class="name">
<text x="38" y="143" class="book">Achintya</text>
<text x="38" y="246" class="book">Narula<tspan stroke="none" fill="{FIRE}">.</tspan></text></g>"""
    art = f"""<defs>
<filter id="fog" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="tooth"><feTurbulence baseFrequency=".72" numOctaves="2" seed="42" stitchTiles="stitch"/></filter>
<clipPath id="subtitle"><rect y="260" width="500" height="36"/></clipPath>
<linearGradient id="shade"><stop stop-color="white" offset=".4"/><stop stop-color="black" offset=".57"/></linearGradient>
<mask id="fade"><rect width="1080" height="326" fill="url(#shade)"/></mask>
<path id="nova" d="M0-16Q1-1 13 0Q1 1 0 16Q-1 1-13 0Q-1-1 0-16Z" fill="{MILK}"/>
</defs>
{stars(rng,328,318)}
<g fill="none" stroke="{BRASS}" opacity=".6" transform="translate(778 164)">
<ellipse rx="238" ry="138" transform="rotate(-26)" stroke-dasharray="3 8"/>
<ellipse rx="292" ry="178" transform="rotate(-29)"/>
<circle r="169" stroke-dasharray="1 6" stroke-width="3"/></g>
{horizon(rng)}
<g fill="none">{orbit(weeks,778,164)}</g>
<rect width="1080" height="326" fill="{INK}" mask="url(#fade)"/>
<rect x="0" y="0" width="1080" height="326" filter="url(#tooth)" opacity=".05"/>
<g class="beacon"><use href="#nova" x="534" y="73"/><use href="#nova" x="995" y="220"/></g>
<path d="M24 48V23H49 M1031 23H1056V48 M24 282V307H49 M1031 307H1056V282" fill="none" stroke="{BRASS}"/>
{title}
<g clip-path="url(#subtitle)"><g class="roll">{captions}</g></g>
{label(1016,293,note.upper(),17,MILK,"end")}
<rect y="326" width="1080" height="58" fill="{SKY}"/>
<path d="M0 326H1080" stroke="{BRASS}" opacity=".65"/>
{label(36,362,"52-WEEK ORBIT",21,AMBER)}
{label(278,362,f"{total} PUBLIC {noun(total)}",20)}
{label(579,362,f'{data["streak"]}D STREAK',20)}
{label(1045,362,stamp,20,AMBER,"end")}"""
    return canvas("Achintya Narula. " + stamp + f". {total} public commits over 52 weeks.",384,art,css)


def short(value, cap):
    text = " ".join(str(value).split())
    text = "".join(c for c in text if c.isprintable())
    return text if len(text)<=cap else text[:cap-1]+"…"


def dashboard(data, today):
    """Use a group per week rather than 371 separate animation clocks."""
    names = ["Contribution map","Language mix","Public activity","Past year"]
    out=[]
    for i, name in enumerate(names):
        x,y= (i%2)*540, (i//2)*286
        out.append(f'<rect x="{x+1}" y="{y+1}" width="538" height="284" fill="{SKY}" stroke="{SLATE}"/>')
        out.append(label(x+26,y+48,name,35,MILK,attrs='style="font-family:Georgia,serif"'))
        out.append(f'<circle cx="{x+505}" cy="{y+36}" r="5" fill="{FIRE}" class="beacon"/>')
        out.append(f'<path d="M{x+1} {y+1}h538" stroke="{FIRE}" opacity=".8" stroke-width="2" stroke-dasharray="66 472" class="scan"/>')
    cols=data['calendar']
    maximum=max(1,max(map(max,cols)))
    for i,col in enumerate(cols):
        out.append(f'<g transform="translate({32+9*i} 92)" class="enter" style="--d:{i*.025:.3f}s">')
        for j,n in enumerate(col):
            if n<0:
                continue
            if n:
                v=n/maximum
                out.append(f'<circle cy="{j*17}" r="{2+2.3*v:.1f}" fill="{MILK if v>.72 else FIRE}"/>')
            else:
                out.append(f'<circle cy="{j*17}" r="1.9" fill="#465165"/>')
        out.append('</g>')
    out.append(f'<rect class="motion radar" x="27" y="72" width="2" height="139" fill="{AMBER}" opacity=".42"/>')
    out.append(label(29,248,"LESS",16,BRASS))
    for i,c in enumerate(["#465165","#a87956",FIRE,MILK]):
        out.append(f'<circle cx="{89+i*14}" cy="243" r="{2+i*.6}" fill="{c}"/>')
    out.append(label(147,248,"MORE",16,BRASS))
    out.append(label(510,248,"53 WEEKS",17,BRASS,"end"))
    colors=[FIRE,MILK,BRASS,AMBER,"#a87956"]
    total=data["language_total"]
    for i,(name,count) in enumerate(data["languages"][:5]):
        pct=100*count/total if total else 0
        radius=78-i*12
        out.append(f'<g transform="translate(650 158) rotate(-90)" stroke-width="7" fill="none">'
                   f'<circle r="{radius}" stroke="{SLATE}"/><circle class="gauge" r="{radius}" '
                   f'stroke="{colors[i]}" pathLength="100" stroke-dasharray="{pct:.3f} 100"/></g>')
        y=96+i*32
        out.append(label(764,y,short(name,14),20,colors[i]))
        out.append(label(1051,y,f"{pct:.1f}%",20,colors[i],"end"))
    out.append(label(650,167,"{ }",25,AMBER,"middle"))
    if not total:
        out.append(label(755,142,"No language data",19))
    out.append(label(1050,263,'PUBLIC SOURCE BYTES',16,BRASS,"end"))
    events=data["events"][:5]
    for i,(repo,message,stamp) in enumerate(events):
        y=382+37*i
        name = repo.split("/")[-1]
        out.append(f'<g class="enter" style="--d:{.14*i:.2f}s">')
        out.append(label(28,y,stamp[5:10],17,AMBER))
        out.append(label(95,y,short(name,15)+" · "+short(message,20),17))
        out.append("</g>")
    if not events:
        out.append(label(29,411,"No recent public pushes or PRs.",19,BRASS))
    out.append(f'<rect class="motion" x="288" y="317" width="9" height="18" fill="{FIRE}">'
               '<animate attributeName="opacity" values="1;0" dur="1.8s" calcMode="discrete" repeatCount="indefinite"/></rect>')
    values=[("CONTRIBUTIONS","contributions"),("DAY STREAK","streak"),("PUBLIC REPOS","repos"),("STARS","stars")]
    for i,(title,field) in enumerate(values):
        x=570+250*(i%2)
        y=402+90*(i//2)
        out.append(label(x,y,data[field],44,AMBER,attrs='style="font-family:Georgia,serif"'))
        out.append(label(x,y+26,title,17,MILK))
    footer="SAMPLE DATA · PREVIEW ONLY" if data["fake"] else f"PUBLIC ACTIVITY  /  {today:%d %b %Y} UTC".upper()
    out.append(label(24,608,footer,19,AMBER))
    suffix = "" if data["followers"] == 1 else "S"
    out.append(label(1052,608,f'{data["followers"]} FOLLOWER{suffix}',19,BRASS,"end"))
    css="""
    @keyframes ray{from{transform:translateX(0)}to{transform:translateX(480px)}}
    @keyframes roll{to{stroke-dashoffset:-538}}
    @keyframes meter{from{opacity:.55;stroke-width:2}to{opacity:1;stroke-width:7}}
    .radar{animation:ray 12s linear infinite alternate}
    .scan{animation:roll 19s linear infinite}
    .gauge{animation:meter 1.6s ease-out}
    """
    return canvas(footer,628,"".join(out),css)
