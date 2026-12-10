"""
Self-hosted replacement for github-readme-stats (its public server was shut down).
Run by .github/workflows/stats.yml every day; writes stats/<card>-<theme>.svg:

    stats-dark.svg       top-langs-dark.svg
    stats-dracula.svg    top-langs-dracula.svg
    stats-tokyonight.svg top-langs-tokyonight.svg

Locally:  GITHUB_TOKEN=<token> python stats/make_stats.py
"""
import json
import os
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "mackcoder"
OUT = Path(__file__).parent
LANGS_COUNT = 6
EXCLUDE_LANGS = {"Makefile", "Dockerfile", "CMake", "Batchfile"}

THEMES = {  # bg, border, title, text, icon
    "dark":       ("#0d0e12", "#30363d", "#79c0ff", "#c9d1d9", "#f0b46e"),
    "dracula":    ("#282a36", "#44475a", "#ff6e96", "#f8f8f2", "#79dafa"),
    "tokyonight": ("#1a1b27", "#2a2e42", "#70a5fd", "#38bdae", "#bf91f3"),
}
FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',Sans-Serif"

QUERY = """query($login:String!,$after:String){user(login:$login){
  name followers{totalCount}
  contributionsCollection{totalCommitContributions restrictedContributionsCount}
  pullRequests{totalCount} issues{totalCount}
  repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE]){totalCount}
  repositories(ownerAffiliations:OWNER,isFork:false,first:100,after:$after){
    pageInfo{hasNextPage endCursor}
    nodes{stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){
      edges{size node{name color}}}}}}}"""


def gql(token, after=None):
    body = json.dumps({"query": QUERY, "variables": {"login": USER, "after": after}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
                                 headers={"Authorization": f"bearer {token}", "User-Agent": "readme-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def collect(token):
    user, repos, after = None, [], None
    while True:
        u = gql(token, after)
        user = user or u
        page = u["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        after = page["pageInfo"]["endCursor"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            if n in EXCLUDE_LANGS:
                continue
            size, color = langs.get(n, (0, e["node"]["color"] or "#888"))
            langs[n] = (size + e["size"], color)
    c = user["contributionsCollection"]
    return {
        "name": user["name"] or USER,
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": c["totalCommitContributions"] + c["restrictedContributionsCount"],
        "prs": user["pullRequests"]["totalCount"],
        "issues": user["issues"]["totalCount"],
        "contributed": user["repositoriesContributedTo"]["totalCount"],
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0])[:LANGS_COUNT],
    }


def card(w, h, theme, title, body):
    bg, border, tc, _, _ = THEMES[theme]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<style>
.t{{font:600 18px {FONT};fill:{tc}}} .l{{font:600 14px {FONT};fill:{THEMES[theme][3]}}}
.r{{opacity:0;animation:in .4s ease-out forwards}}
@keyframes in{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
.bar{{transform-box:fill-box;transform:scaleX(0);animation:grow .9s ease-out forwards}}
@keyframes grow{{to{{transform:scaleX(1)}}}}
</style>
<rect x=".5" y=".5" rx="6" width="{w - 1}" height="{h - 1}" fill="{bg}" stroke="{border}"/>
<text x="25" y="35" class="t">{escape(title)}</text>
{body}
</svg>"""


def stats_svg(s, theme):
    icon = THEMES[theme][4]
    rows = [("Total Stars", s["stars"]), ("Commits (last year)", s["commits"]), ("Total PRs", s["prs"]),
            ("Total Issues", s["issues"]), ("Contributed to", s["contributed"])]
    body = "\n".join(
        f'<g transform="translate(25,{65 + i * 25})"><g class="r" style="animation-delay:{0.15 * i:.2f}s">'
        f'<circle cx="5" cy="-5" r="4" fill="{icon}"/>'
        f'<text x="18" y="0" class="l">{label}:</text>'
        f'<text x="230" y="0" class="l" style="font-weight:700">{value}</text></g></g>'
        for i, (label, value) in enumerate(rows))
    return card(340, 195, theme, f"{s['name']}'s GitHub Stats", body)


def langs_svg(s, theme):
    total = sum(size for _, (size, _) in s["langs"]) or 1
    w, bar_w = 300, 250
    # stacked bar
    x, segs = 25, []
    for name, (size, color) in s["langs"]:
        sw = bar_w * size / total
        segs.append(f'<rect x="{x:.1f}" y="52" width="{sw:.1f}" height="8" fill="{color}"/>')
        x += sw
    bar = f'<g class="bar"><clipPath id="c"><rect x="25" y="52" width="{bar_w}" height="8" rx="4"/></clipPath><g clip-path="url(#c)">{"".join(segs)}</g></g>'
    items = []
    for i, (name, (size, color)) in enumerate(s["langs"]):
        cx, cy = 25 + (i % 2) * 140, 88 + (i // 2) * 25
        items.append(f'<g class="r" style="animation-delay:{0.3 + 0.1 * i:.2f}s">'
                     f'<circle cx="{cx + 5}" cy="{cy - 5}" r="5" fill="{color}"/>'
                     f'<text x="{cx + 16}" y="{cy}" class="l" style="font-weight:400;font-size:12px">'
                     f'{escape(name)} {100 * size / total:.1f}%</text></g>')
    h = 88 + ((len(s["langs"]) + 1) // 2) * 25
    return card(w, max(h, 165), theme, "Most Used Languages", bar + "\n" + "\n".join(items))


if __name__ == "__main__":
    token = os.environ.get("GITHUB_TOKEN")
    if os.environ.get("DEMO"):
        s = {"name": "Naoto Ushizaki", "stars": 14, "commits": 312, "prs": 9, "issues": 4, "contributed": 6,
             "langs": [("Python", (500, "#3572A5")), ("Java", (300, "#b07219")), ("C++", (200, "#f34b7d")),
                       ("C", (120, "#555555")), ("Go", (60, "#00ADD8")), ("Dart", (40, "#00B4AB"))]}
    else:
        if not token:
            raise SystemExit("Set GITHUB_TOKEN (the workflow does this for you).")
        s = collect(token)
    for theme in THEMES:
        (OUT / f"stats-{theme}.svg").write_text(stats_svg(s, theme), encoding="utf-8")
        (OUT / f"top-langs-{theme}.svg").write_text(langs_svg(s, theme), encoding="utf-8")
    print("cards written to", OUT)
