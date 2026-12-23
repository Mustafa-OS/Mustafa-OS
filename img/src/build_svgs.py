"""Builds the animated SVGs on the profile page, in dark and light versions.

    python3 img/src/build_svgs.py

Writes img/banner-*.svg, img/wins-*.svg and img/footer-*.svg. Pure SVG with CSS
and SMIL animation, so GitHub can show them as plain images.
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent

THEMES = {
    "dark": dict(bg="#0d1117", panel="#11161d", line="#262c36", text="#e6edf3",
                 muted="#8b949e", dot="#c9d1d9", accent="#ffa31a", tile="#161b22"),
    "light": dict(bg="#ffffff", panel="#f6f8fa", line="#d1d9e0", text="#1f2328",
                  muted="#59636e", dot="#1f2328", accent="#c26a00", tile="#ffffff"),
}
SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

PHRASES = [
    "I build AI products that do real work.",
    "7x hackathon winner.",
    "Voice agents, iPhone apps, robots and data tools.",
    "MEng Design Engineering at Imperial College London.",
]


def typing_line(x, y, size, colour, accent):
    """Types each phrase out and deletes it again, one character at a time."""
    type_s, hold_s, del_s, gap_s = 0.055, 2.4, 0.022, 0.5
    slots, t = [], 0.0
    for p in PHRASES:
        n = len(p)
        slots.append((t, n))
        t += n * type_s + hold_s + n * del_s + gap_s
    dur = t
    parts = []
    for (start, n), phrase in zip(slots, PHRASES):
        spans = []
        for j, ch in enumerate(phrase):
            on = start + (j + 1) * type_s
            off = start + n * type_s + hold_s + (n - j) * del_s
            spans.append(
                f'<tspan>{escape(ch) if ch != " " else "&#160;"}'
                f'<animate attributeName="display" values="none;inline;none" '
                f'keyTimes="0;{on / dur:.5f};{off / dur:.5f}" calcMode="discrete" '
                f'dur="{dur:.2f}s" repeatCount="indefinite"/></tspan>')
        # the cursor rides along at the end of whichever phrase is showing
        c_on, c_off = start, start + n * type_s + hold_s + n * del_s + gap_s * 0.6
        cursor = (f'<tspan fill="{accent}" class="blink">&#9611;'
                  f'<animate attributeName="display" values="none;inline;none" '
                  f'keyTimes="0;{c_on / dur:.5f};{min(c_off / dur, 0.99999):.5f}" '
                  f'calcMode="discrete" dur="{dur:.2f}s" repeatCount="indefinite"/></tspan>')
        parts.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" '
                     f'fill="{colour}" xml:space="preserve">{"".join(spans)}{cursor}</text>')
    return "\n".join(parts)


def banner(th):
    W, H = 1200, 300
    c = THEMES[th]
    dots = []
    # a halftone sphere on the right, lit from the top left; the light sweeps across it
    cx, cy, R, step = 965, 150, 122, 11
    for gy in range(-R, R + 1, step):
        for gx in range(-R, R + 1, step):
            d = math.hypot(gx, gy)
            if d > R:
                continue
            nz = math.sqrt(max(0.0, 1 - (d / R) ** 2))
            nx, ny = gx / R, gy / R
            lit = max(0.0, (-0.55 * nx - 0.6 * ny + 0.58 * nz))
            r = 0.9 + 3.2 * lit
            delay = -((gx + R) / (2 * R)) * 6.0
            dots.append(f'<circle cx="{cx + gx}" cy="{cy + gy}" r="{r:.2f}" '
                        f'style="animation-delay:{delay:.2f}s"/>')
    # a faint grid of dots behind it, fading out towards the text
    grid = []
    for gx in range(560, W - 20, 22):
        for gy in range(26, H - 20, 22):
            if math.hypot(gx - cx, gy - cy) < R + 14:
                continue
            grid.append(f'<circle cx="{gx}" cy="{gy}" r="1.1" '
                        f'style="animation-delay:{-((gx - 560) / 640) * 6 - gy / 300:.2f}s"/>')
    # Morse for "MS" in the corner, a nod to Dots &amp; Dashes
    morse = []
    mx = 64
    for mark in "-- ...":
        if mark == " ":
            mx += 14
            continue
        w = 18 if mark == "-" else 6
        morse.append(f'<rect x="{mx}" y="252" width="{w}" height="6" rx="3"/>')
        mx += w + 7

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Mustafa Suleman, product engineer">
<style>
  .sphere circle {{ fill: {c["dot"]}; animation: sweep 6s ease-in-out infinite; }}
  .grid circle {{ fill: {c["dot"]}; opacity: .10; animation: shimmer 6s ease-in-out infinite; }}
  .morse rect {{ fill: {c["accent"]}; animation: tap 2.4s steps(1) infinite; }}
  .morse rect:nth-child(2) {{ animation-delay: .2s }} .morse rect:nth-child(3) {{ animation-delay: .4s }}
  .morse rect:nth-child(4) {{ animation-delay: .6s }} .morse rect:nth-child(5) {{ animation-delay: .8s }}
  .rise {{ animation: rise .9s cubic-bezier(.2,.7,.2,1) both; }}
  .d1 {{ animation-delay: .1s }} .d2 {{ animation-delay: .25s }} .d3 {{ animation-delay: .4s }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes sweep {{ 0%, 100% {{ opacity: .22 }} 50% {{ opacity: .95 }} }}
  @keyframes shimmer {{ 0%, 100% {{ opacity: .06 }} 50% {{ opacity: .22 }} }}
  @keyframes tap {{ 0%, 70% {{ opacity: 1 }} 71%, 100% {{ opacity: .25 }} }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(10px) }} to {{ opacity: 1; transform: none }} }}
  @keyframes blink {{ 0%, 50% {{ opacity: 1 }} 51%, 100% {{ opacity: 0 }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} .sphere circle {{ opacity: .7 }} }}
</style>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="18" fill="{c["panel"]}" stroke="{c["line"]}"/>
<g class="grid">{"".join(grid)}</g>
<g class="sphere">{"".join(dots)}</g>
<g class="rise d1"><text x="64" y="84" font-family="{MONO}" font-size="15" letter-spacing="3" fill="{c["accent"]}">PRODUCT ENGINEER · LONDON</text></g>
<g class="rise d2"><text x="62" y="148" font-family="{SANS}" font-size="62" font-weight="700" letter-spacing="-1.5" fill="{c["text"]}">Mustafa Suleman</text></g>
<g class="rise d3">
<text x="64" y="186" font-family="{SANS}" font-size="20" fill="{c["muted"]}">MEng Design Engineering, Imperial College London</text>
<text x="64" y="226" font-family="{MONO}" font-size="18" fill="{c["accent"]}">&gt;</text>
{typing_line(86, 226, 18, c["text"], c["accent"])}
</g>
<g class="morse">{"".join(morse)}</g>
</svg>
'''


WINS = [
    ("1st", "OpenAI × Anima", "£7,500 + Pocket prize"),
    ("1st", "Buildathon London", "by MongoDB"),
    ("1st", "Fix London", "UCL Entrepreneurs"),
    ("1st", "kickoff()", "Craven Cottage · £700"),
    ("1st", "UK AI Agents Lab", "Modal track"),
    ("3rd", "Algosoup", "FDE Hackathon"),
    ("Top 5", "Tangem", "Build Night"),
]


def wins(th):
    c = THEMES[th]
    W, H, gap, top, pad = 1200, 176, 10, 44, 16
    tw = (W - gap * (len(WINS) - 1)) / len(WINS)
    tiles = []
    for i, (place, event, sub) in enumerate(WINS):
        x = i * (tw + gap)
        tiles.append(f'''<g class="tile" style="animation-delay:{0.08 * i:.2f}s">
  <rect x="{x + 0.5:.1f}" y="{top + 0.5}" width="{tw - 1:.1f}" height="{H - top - 1}" rx="14" fill="{c["tile"]}" stroke="{c["line"]}"/>
  <rect class="bar" x="{x + pad:.1f}" y="{top}" width="{tw - 2 * pad:.1f}" height="2" rx="1" fill="{c["accent"]}" style="animation-delay:{0.5 + 0.35 * i:.2f}s"/>
  <text x="{x + pad:.1f}" y="{top + 50}" font-family="{SANS}" font-size="28" font-weight="700" fill="{c["accent"]}">{escape(place)}</text>
  <text x="{x + pad:.1f}" y="{top + 82}" font-family="{SANS}" font-size="14" font-weight="600" fill="{c["text"]}">{escape(event)}</text>
  <text x="{x + pad:.1f}" y="{top + 106}" font-family="{SANS}" font-size="12" fill="{c["muted"]}">{escape(sub)}</text>
</g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="7x hackathon winner: 1st at OpenAI x Anima, Buildathon London by MongoDB, UCL Entrepreneurs Fix London, kickoff() at Craven Cottage and the UK AI Agents Lab Hack (Modal track); 3rd at the Algosoup FDE Hackathon; top 5 at Tangem Build Night">
<style>
  .tile {{ animation: rise .8s cubic-bezier(.2,.7,.2,1) both; }}
  .bar {{ transform-box: fill-box; transform-origin: left; animation: grow 1.2s cubic-bezier(.2,.7,.2,1) both, glow 4s ease-in-out 2s infinite; }}
  @keyframes rise {{ from {{ opacity: 0; transform: translateY(12px) }} to {{ opacity: 1; transform: none }} }}
  @keyframes grow {{ from {{ transform: scaleX(0) }} to {{ transform: scaleX(1) }} }}
  @keyframes glow {{ 0%, 100% {{ opacity: 1 }} 50% {{ opacity: .35 }} }}
  @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
</style>
<text x="2" y="20" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{c["accent"]}">7X HACKATHON WINNER</text>
{"".join(tiles)}
</svg>
'''


def footer(th):
    c = THEMES[th]
    W, H = 1200, 60
    dots = []
    for i, x in enumerate(range(10, W, 16)):
        y = 30 + 12 * math.sin(i / 5.5)
        dots.append(f'<circle cx="{x}" cy="{y:.1f}" r="1.8" style="animation-delay:{-i * 0.06:.2f}s"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" aria-hidden="true">
<style>
  circle {{ fill: {c["muted"]}; animation: wave 3.6s ease-in-out infinite; }}
  circle:nth-child(9n) {{ fill: {c["accent"]}; }}
  @keyframes wave {{ 0%, 100% {{ transform: translateY(-6px); opacity: .25 }} 50% {{ transform: translateY(6px); opacity: .9 }} }}
  @media (prefers-reduced-motion: reduce) {{ circle {{ animation: none; opacity: .5 }} }}
</style>
{"".join(dots)}
</svg>
'''


if __name__ == "__main__":
    for th in THEMES:
        (OUT / f"banner-{th}.svg").write_text(banner(th))
        (OUT / f"wins-{th}.svg").write_text(wins(th))
        (OUT / f"footer-{th}.svg").write_text(footer(th))
    print("written to", OUT)
