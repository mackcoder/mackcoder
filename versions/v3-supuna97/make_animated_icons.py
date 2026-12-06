"""
Turns static devicon SVGs into animated "draw the outline, then fill" SVGs
(the same effect as techstack-generator), so they can live inside your own repo
and never break when an external site goes down.

Usage:
    npm pack devicon && tar xzf devicon-*.tgz      # gets package/icons/...
    python make_animated_icons.py package/icons assets/icons python java go ...
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
SHAPES = {"path", "circle", "rect", "polygon", "ellipse", "polyline", "line"}

# Some icons only ship a "plain" variant, or need a different file.
PREFERRED = ["original", "plain", "original-wordmark", "plain-wordmark"]
DARK_ICONS = {"github"}  # add other all-black logos here

CSS = """
.d{{stroke-width:{sw};stroke-dasharray:1 1;stroke-dashoffset:1;fill-opacity:0;
stroke-linejoin:round;animation:draw {dur}s ease-in-out infinite both}}
@keyframes draw{{
0%{{stroke-dashoffset:1;fill-opacity:0}}
38%{{stroke-dashoffset:0;fill-opacity:0}}
52%,86%{{stroke-dashoffset:0;fill-opacity:1;stroke-opacity:1}}
94%{{stroke-dashoffset:0;fill-opacity:0;stroke-opacity:.4}}
100%{{stroke-dashoffset:1;fill-opacity:0;stroke-opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.d{{animation:none;stroke-dashoffset:0;fill-opacity:1}}}}
"""


def local(tag):
    return tag.split("}")[-1]


def style_get(el, key):
    m = re.search(rf"(?:^|;)\s*{key}\s*:\s*([^;]+)", el.get("style", ""))
    return m.group(1).strip() if m else None


def own_paint(el, key):
    return style_get(el, key) or el.get(key)


def class_fills(root):
    """Map CSS class -> fill from <style> blocks (some devicons use classes)."""
    out = {}
    for st in root.iter(f"{{{SVG}}}style"):
        for cls, body in re.findall(r"\.([\w-]+)\s*\{([^}]*)\}", st.text or ""):
            m = re.search(r"fill\s*:\s*([^;]+)", body)
            if m:
                out[cls] = m.group(1).strip()
    return out


def animate(src: Path, dst: Path, duration=5.0):
    tree = ET.parse(src)
    root = tree.getroot()
    vb = [float(v) for v in root.get("viewBox", "0 0 128 128").replace(",", " ").split()]
    sw = round(max(vb[2], vb[3]) / 128 * 0.9, 3)
    cls_fill = class_fills(root)
    counter = [0]

    def walk(el, inherited_fill, inherited_stroke):
        fill = own_paint(el, "fill")
        for c in (el.get("class") or "").split():
            fill = fill or cls_fill.get(c)
        fill = fill or inherited_fill
        stroke = own_paint(el, "stroke") or inherited_stroke
        if local(el.tag) in {"defs", "clipPath", "mask", "linearGradient", "radialGradient", "style", "title"}:
            return
        if local(el.tag) in SHAPES:
            paint = fill if fill and fill != "none" else (stroke or "#888")
            el.set("pathLength", "1")
            el.set("class", ((el.get("class") or "") + " d").strip())
            # draw outline in the shape's own colour
            style = el.get("style", "")
            style = re.sub(r"(?:^|;)\s*stroke(-width)?\s*:[^;]*", "", style)
            delay = min(counter[0] * 0.06, 1.2)
            el.set("style", f"{style};stroke:{paint};animation-delay:{delay:.2f}s".lstrip(";"))
            if fill is None:
                el.set("fill", "#000")
            counter[0] += 1
        for child in el:
            walk(child, fill, stroke)

    walk(root, None, None)
    style = ET.Element(f"{{{SVG}}}style")
    style.text = CSS.format(sw=sw, dur=duration)
    if src.stem.split("-")[0] in DARK_ICONS:
        # black logos vanish on GitHub's dark theme: put a white disc behind them
        cx, cy = vb[0] + vb[2] / 2, vb[1] + vb[3] / 2
        disc = ET.Element(f"{{{SVG}}}circle", cx=str(cx), cy=str(cy), r=str(min(vb[2], vb[3]) * 0.45), fill="#ffffff")
        root.insert(0, disc)
    root.insert(0, style)
    root.attrib.pop("width", None)
    root.attrib.pop("height", None)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tree.write(dst, encoding="unicode")
    return counter[0]


def find_icon(icons_dir: Path, name: str) -> Path:
    for variant in PREFERRED:
        p = icons_dir / name / f"{name}-{variant}.svg"
        if p.exists():
            return p
    raise FileNotFoundError(name)


if __name__ == "__main__":
    icons_dir, out_dir, *names = sys.argv[1:]
    for n in names:
        src = find_icon(Path(icons_dir), n)
        k = animate(src, Path(out_dir) / f"{n}.svg")
        print(f"{n:14s} {src.name:32s} {k} shapes")
