"""
neofetch-style profile card (Andrew6rant style) generated from your GitHub avatar.

  python neofetch.py                 # downloads github.com/<USER>.png
  python neofetch.py --avatar me.jpg # use a local picture instead

Writes dark_mode.svg and light_mode.svg. If GITHUB_TOKEN is set (the GitHub
Action does this for you) it also fills in repos / stars / commits / followers.
"""
import argparse
import calendar
import datetime as dt
import io
import json
import os
import urllib.request
from xml.sax.saxutils import escape

from PIL import Image, ImageOps, ImageEnhance

# ============================== CONFIG ==============================
USER = "mackcoder"
TITLE = "naoto@ushizaki"
ASCII_COLS, ASCII_ROWS = 36, 25          # size of the ASCII portrait
RAMP = " .'`,:;!|ijkm%HM@"        # sparse -> dense

SECTIONS = [
    (None, [
        ("OS", "Windows, Linux"),
        ("Uptime", "{uptime}"),                       # filled in automatically
        ("Host", "Universidade Presbiteriana Mackenzie"),
        ("Kernel", "Computer Science Undergrad"),
        ("Job", "Pre-sales Trainee @ NetBr"),
        ("IDE", "VSCode"),
        ("", ""),
        ("Languages.Programming", "Python, Java, C, C++, Go, Dart"),
        ("Languages.Computer", "SQL, Rego, YAML, JSON"),
        ("Languages.Real", "Portuguese, English"),
        ("", ""),
        ("Focus.Security", "Cybersecurity, Identity (DID, IAM)"),
        ("Focus.AI", "Machine Learning, Deep Learning"),
    ]),
    ("Contact", [
        ("Email.Uni", "10437445@mackenzista.com.br"),
        ("LinkedIn", "naoto-ushizaki"),
        ("Discord", "170891125"),
    ]),
    ("GitHub Stats", [
        ("Repos", "{repos}"), ("Stars", "{stars}"),
        ("Commits (1y)", "{commits}"), ("Followers", "{followers}"),
    ]),
]

THEMES = {
    "dark_mode":  dict(bg="#161b22", fg="#c9d1d9", key="#ffa657", value="#a5d6ff", dots="#616e7f", art="#c9d1d9"),
    "light_mode": dict(bg="#f6f8fa", fg="#24292f", key="#953800", value="#0a3069", dots="#c2cfde", art="#24292f"),
}
WIDTH, LINE_H, FONT_SIZE = 985, 20, 16
TEXT_X, LINE_W = 390, 58      # where the info column starts / its width in characters
# ====================================================================


def api(url, token=None, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "neofetch-readme"})
    if token:
        req.add_header("Authorization", f"bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch_stats(token):
    stats = {"repos": "?", "stars": "?", "commits": "?", "followers": "?", "uptime": "?"}
    try:
        u = api(f"https://api.github.com/users/{USER}", token)
        stats["followers"] = u["followers"]
        stats["uptime"] = uptime(dt.datetime.fromisoformat(u["created_at"].replace("Z", "+00:00")))
    except Exception as e:
        print("user lookup failed:", e)
    if not token:
        return stats
    q = """query($login:String!){user(login:$login){
      repositories(ownerAffiliations:OWNER,first:100,isFork:false){totalCount nodes{stargazerCount}}
      contributionsCollection{totalCommitContributions restrictedContributionsCount}}}"""
    try:
        d = api("https://api.github.com/graphql", token,
                json.dumps({"query": q, "variables": {"login": USER}}).encode())["data"]["user"]
        stats["repos"] = d["repositories"]["totalCount"]
        stats["stars"] = sum(n["stargazerCount"] for n in d["repositories"]["nodes"])
        c = d["contributionsCollection"]
        stats["commits"] = c["totalCommitContributions"] + c["restrictedContributionsCount"]
    except Exception as e:
        print("graphql failed:", e)
    return stats


def uptime(since):
    now = dt.datetime.now(dt.timezone.utc)
    y, m, d = now.year - since.year, now.month - since.month, now.day - since.day
    if d < 0:
        m -= 1
        prev = now.month - 1 or 12
        d += calendar.monthrange(now.year if now.month > 1 else now.year - 1, prev)[1]
    if m < 0:
        y, m = y - 1, m + 12
    return f"{y} years, {m} months, {d} days (on GitHub)"


def load_avatar(path):
    if path:
        return Image.open(path)
    with urllib.request.urlopen(f"https://github.com/{USER}.png?size=400", timeout=30) as r:
        return Image.open(io.BytesIO(r.read()))


def to_ascii(img, invert):
    img = img.convert("L")
    img = ImageOps.autocontrast(ImageEnhance.Contrast(img).enhance(1.3), cutoff=2)
    # a character cell is ~0.55em wide and LINE_H tall: crop the photo to that shape first
    cell_w = FONT_SIZE * 0.6
    img = ImageOps.fit(img, (round(ASCII_COLS * cell_w), ASCII_ROWS * LINE_H))
    img = img.resize((ASCII_COLS, ASCII_ROWS), Image.LANCZOS)
    # dark background: bright pixels get dense characters; light background: the opposite
    ramp = RAMP[::-1] if invert else RAMP
    rows = []
    for y in range(ASCII_ROWS):
        rows.append("".join(ramp[int(img.getpixel((x, y)) / 256 * len(ramp))] for x in range(ASCII_COLS)))
    return rows


def dotted(key, value):
    parts = key.split(".")
    keys = '<tspan class="cc">.</tspan>'.join(f'<tspan class="key">{escape(p)}</tspan>' for p in parts)
    n = max(1, LINE_W - len(key) - len(value) - 4)
    return (f'<tspan class="cc">. </tspan>{keys}:<tspan class="cc"> {"." * n} </tspan>'
            f'<tspan class="value">{escape(value)}</tspan>')


def header(title):
    return f'{escape(title)} <tspan class="cc">-{"—" * (LINE_W - len(title) - 2)}-</tspan>'


def render(theme, art, stats):
    t = THEMES[theme]
    lines = [header(TITLE)]
    for name, rows in SECTIONS:
        if name:
            lines += ["", header("- " + name)]
        for k, v in rows:
            lines.append(dotted(k, v.format(**stats)) if k else '<tspan class="cc">. </tspan>')
    height = max(len(lines), len(art)) * LINE_H + 30
    tl = "\n".join(f'<tspan x="15" y="{30 + i * LINE_H}">{escape(r)}</tspan>' for i, r in enumerate(art))
    info = "\n".join(
        f'<text x="{TEXT_X}" y="{30 + i * LINE_H}" class="ln" style="animation-delay:{i * 0.06:.2f}s">{l}</text>'
        for i, l in enumerate(lines) if l)
    return f"""<?xml version='1.0' encoding='UTF-8'?>
<svg xmlns="http://www.w3.org/2000/svg" font-family="ConsolasFallback,Consolas,'DejaVu Sans Mono',monospace" width="{WIDTH}px" height="{height}px" font-size="{FONT_SIZE}px">
<style>
@font-face {{ src: local('Consolas'), local('Consolas Bold'); font-family: 'ConsolasFallback'; font-display: swap; size-adjust: 109%; }}
.key {{fill: {t["key"]};}} .value {{fill: {t["value"]};}} .cc {{fill: {t["dots"]};}}
text, tspan {{white-space: pre;}}
.ln {{opacity: 0; animation: in .35s ease-out forwards;}}
@keyframes in {{ from {{opacity: 0; transform: translateX(-6px);}} to {{opacity: 1; transform: none;}} }}
.art {{animation: glow 6s ease-in-out infinite;}}
@keyframes glow {{ 50% {{opacity: .75;}} }}
@media (prefers-reduced-motion: reduce) {{ .ln, .art {{animation: none; opacity: 1;}} }}
</style>
<rect width="{WIDTH}px" height="{height}px" fill="{t["bg"]}" rx="15"/>
<text x="15" y="30" fill="{t["art"]}" class="art">
{tl}
</text>
<g fill="{t["fg"]}">
{info}
</g>
</svg>
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--avatar", help="local image instead of your GitHub avatar")
    args = ap.parse_args()
    img = load_avatar(args.avatar)
    stats = fetch_stats(os.environ.get("GITHUB_TOKEN"))
    for theme in THEMES:
        art = to_ascii(img, invert=(theme == "light_mode"))
        with open(f"{theme}.svg", "w", encoding="utf-8") as f:
            f.write(render(theme, art, stats))
        print("wrote", f"{theme}.svg")
