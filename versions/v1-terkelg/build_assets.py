"""
Builds the dark/light SVG pieces for the terkelg-style README.
Edit the texts below and run:  python build_assets.py
"""
from pathlib import Path

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

THEMES = {
    "dark":  {"fg": "#e6edf3", "muted": "#7d8590", "accent": "#ff7b72", "accent2": "#79c0ff", "line": "#30363d"},
    "light": {"fg": "#1f2328", "muted": "#656d76", "accent": "#cf222e", "accent2": "#0969da", "line": "#d0d7de"},
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"

# Intro text. Segments in {a}...{/a} use the accent colour, {b}...{/b} the second accent.
LINES = [
    "I'm {a}Naoto{/a}. A Brazilian-Japanese",
    "computer science student at {b}Mackenzie{/b},",
    "breaking things in {a}cybersecurity{/a} and",
    "teaching machines to {b}learn{/b} (sometimes).",
]

LINKS = {"linkedin": "LinkedIn", "email": "Email", "discord": "Discord"}


def spans(line, t):
    out, color, buf = [], t["fg"], ""
    i = 0
    while i < len(line):
        for tag, c in (("{a}", t["accent"]), ("{b}", t["accent2"]), ("{/a}", None), ("{/b}", None)):
            if line.startswith(tag, i):
                if buf:
                    out.append(f'<tspan fill="{color}">{buf}</tspan>')
                    buf = ""
                color = c or t["fg"]
                i += len(tag)
                break
        else:
            buf += line[i]
            i += 1
    if buf:
        out.append(f'<tspan fill="{color}">{buf}</tspan>')
    return "".join(out)


def hero(t):
    w, h, size, lh = 880, 290, 40, 58
    rows = "\n".join(
        f'<text x="0" y="{50 + i * lh}" class="r" style="animation-delay:{0.15 + i * 0.18:.2f}s">{spans(l, t)}</text>'
        for i, l in enumerate(LINES)
    )
    rows = rows[: rows.rfind("</text>")] + f'<tspan class="cur" fill="{t["accent"]}">▍</tspan></text>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>
text{{font-family:{FONT};font-size:{size}px;font-weight:600;letter-spacing:-.5px}}
.r{{opacity:0;animation:up .7s cubic-bezier(.2,.7,.2,1) forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.cur{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{fill-opacity:0}}}}
.small{{font-size:15px;font-weight:400;fill:{t["muted"]};letter-spacing:0}}
</style>
{rows}
<line x1="0" y1="{h - 34}" x2="{w}" y2="{h - 34}" stroke="{t["line"]}"/>
<text x="0" y="{h - 8}" class="small">Brazil 🇧🇷🇯🇵 · CS @ UPM · pre-sales trainee · probably debugging right now</text>
</svg>"""


def link(label, t):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="110" height="20" viewBox="0 0 110 20">
<style>text{{font-family:{FONT};font-size:14px;font-weight:600}}</style>
<text x="0" y="15" fill="{t["accent2"]}">{label} ↗</text>
</svg>"""


SLOT = """<svg xmlns="http://www.w3.org/2000/svg" width="300" height="200" viewBox="0 0 300 200">
<style>text{{font-family:{font};text-anchor:middle}}
.f{{animation:pulse 2s ease-in-out infinite}}@keyframes pulse{{50%{{opacity:.35}}}}</style>
<rect x="2" y="2" width="296" height="196" rx="14" fill="none" stroke="#8b949e" stroke-width="2" stroke-dasharray="8 6"/>
<text x="150" y="92" font-size="44" class="f">🎞️</text>
<text x="150" y="132" font-size="15" fill="#8b949e">drop your funny GIF here</text>
</svg>""".format(font=FONT)

for name, t in THEMES.items():
    (OUT / f"hero-{name}.svg").write_text(hero(t))
    for key, label in LINKS.items():
        (OUT / f"link-{key}-{name}.svg").write_text(link(label, t))
(OUT / "gif-slot.svg").write_text(SLOT)
print("assets written to", OUT)
