"""
Animated "boot sequence" terminal GIF for a GitHub README (guilyx style).

    pip install pillow
    python make_terminal_gif.py        ->  assets/promo/terminal.gif

Edit the CONFIG block and re-run whenever your info changes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

# ============================ CONFIG ============================
USER, HOST = "naoto", "mackcoder"
OUTPUT = "assets/promo/terminal.gif"

# 1) Boot log: (status, text). status: "OK", "WARN", "INFO" or "" for a plain line.
BOOT = [
    ("", "mackcoder BIOS v2026.12  -  Brazil / Japan edition"),
    ("", "Memory check .............................. 16384 MB  OK"),
    ("OK", "Mounted /home/naoto"),
    ("OK", "Started python3.service, java.service, gcc.service"),
    ("OK", "Started keras.service  (deep learning runtime)"),
    ("OK", "Started graph-theory.service  (dijkstra, kruskal)"),
    ("OK", "Loaded model anti-cheat/cs2.h5"),
    ("OK", "Reached target cybersecurity.target"),
    ("WARN", "coffee.level below 20% - consider a refill"),
    ("OK", "Mackenzie CS kernel ready"),
]

# 2) Big banner shown after boot (ANSI Shadow font)
BANNER = [
    "███╗   ██╗ █████╗  ██████╗ ████████╗ ██████╗ ",
    "████╗  ██║██╔══██╗██╔═══██╗╚══██╔══╝██╔═══██╗",
    "██╔██╗ ██║███████║██║   ██║   ██║   ██║   ██║",
    "██║╚██╗██║██╔══██║██║   ██║   ██║   ██║   ██║",
    "██║ ╚████║██║  ██║╚██████╔╝   ██║   ╚██████╔╝",
    "╚═╝  ╚═══╝╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝ ",
]
BANNER_SUB = [("Naoto Ushizaki", "text"), ("  ·  ", "dim"), ("CS @ Mackenzie", "accent"),
              ("  ·  ", "dim"), ("Cybersecurity · ML · DL", "key")]

# 3) Commands typed after the banner. Output lines are lists of (text, colour) segments.
SCENES = [
    {"cmd": "cat stack.txt", "out": [
        [("languages ", "key"), ("Python · Java · C · C++ · Go · Dart", "text")],
        [("ml        ", "key"), ("Keras · scikit-learn", "text")],
        [("backend   ", "key"), ("Spring Boot · gRPC · Flutter", "text")],
        [("infra     ", "key"), ("Docker · MPI · Linux · OPA", "text")],
        [("theory    ", "key"), ("graphs · automata · compilers", "text")],
    ]},
    {"cmd": "ls ~/projects", "out": [
        [("anti-cheat/   ", "accent"), ("AI anti-cheat for Counter-Strike 2 (final project)", "dim")],
        [("lykie/        ", "accent"), ("graph-based indie game recommender", "dim")],
        [("mpi-cluster/  ", "accent"), ("distributed chest X-ray analysis, MPI + Docker", "dim")],
        [("compiler/     ", "accent"), ("lexer + recursive-descent parser in C", "dim")],
    ]},
    {"cmd": "./status --now", "out": [
        [("● ", "green"), ("online", "green"), (" — studying, building, breaking things (safely)", "text")],
    ]},
]

WIDTH, HEIGHT = 1100, 600
FONT_SIZE, LINE_H = 19, 27
PAD_X, PAD_TOP = 30, 66
# ---- Colours (RGB). Black & white theme; swap in any colours you like. ----
COLORS = {
    "bg": (10, 10, 10),        # window background
    "bar": (24, 24, 24),       # title bar
    "text": (235, 235, 235),   # normal text
    "dim": (130, 130, 130),    # secondary text
    "accent": (255, 255, 255), # folder names, "CS @ Mackenzie"
    "key": (200, 200, 200),    # "languages", "ml"...
    "green": (255, 255, 255),  # [ OK ], status dot
    "warn": (160, 160, 160),   # [WARN]
    "prompt": (255, 255, 255), # naoto@mackcoder
    "path": (170, 170, 170),   # the ~ in the prompt
}
BANNER_COLORS = [(255, 255, 255)] * 6     # one colour per banner row (6 rows)
WINDOW_DOTS = [(90, 90, 90)] * 3          # the 3 buttons on the title bar
# Colourful version: BANNER_COLORS = [(0,170,80),(120,200,60),(235,200,40),(70,140,230),(90,110,220),(200,30,70)]
#                    WINDOW_DOTS  = [(255,95,87),(254,188,46),(40,200,64)]
TYPE_MS, BOOT_MS, LINE_MS = 50, 140, 110
PAUSE_SCENE, FINAL_HOLD = 1300, 3600
# ================================================================

FONT_PATHS = ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/Library/Fonts/Menlo.ttc",
              "/System/Library/Fonts/Menlo.ttc", "C:/Windows/Fonts/consola.ttf"]
font = next((ImageFont.truetype(p, FONT_SIZE) for p in FONT_PATHS if os.path.exists(p)), ImageFont.load_default())
CHAR_W = font.getlength("M")


def base():
    img = Image.new("RGB", (WIDTH, HEIGHT), COLORS["bg"])
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, WIDTH, 42], fill=COLORS["bar"])
    for i, c in enumerate(WINDOW_DOTS):
        x = 22 + i * 24
        d.ellipse([x - 7, 14, x + 7, 28], fill=c)
    title = f"{USER}@{HOST}: ~"
    d.text(((WIDTH - font.getlength(title)) / 2, 10), title, font=font, fill=COLORS["dim"])
    return img, d


def draw_line(d, y, segs, f=font):
    x = PAD_X
    for text, color in segs:
        fill = color if isinstance(color, tuple) else COLORS[color]
        d.text((x, y), text, font=f, fill=fill)
        x += f.getlength(text)
    return x


def prompt(cmd):
    return [(f"{USER}@{HOST}", "prompt"), (":", "text"), ("~", "path"), ("$ ", "text"), (cmd, "text")]


def boot_line(status, text):
    if not status:
        return [(text, "dim")]
    col = {"OK": "green", "WARN": "warn", "INFO": "accent"}[status]
    return [("[ ", "text"), (f"{status:^4}", col), (" ] ", "text"), (text, "text")]


def render(lines, cursor=False, cursor_on=True):
    img, d = base()
    max_lines = (HEIGHT - PAD_TOP - 10) // LINE_H
    vis = lines[-max_lines:]
    for i, segs in enumerate(vis):
        y = PAD_TOP + i * LINE_H
        x = draw_line(d, y, segs)
        if cursor and cursor_on and i == len(vis) - 1:
            d.rectangle([x + 2, y + 2, x + CHAR_W, y + FONT_SIZE + 3], fill=COLORS["text"])
    return img


def draw_block_text(d, x0, y0, rows, cw=17, ch=24):
    """Draws the ANSI Shadow banner with real rectangles/lines, so it stays crisp."""
    for r, row in enumerate(rows):
        col = BANNER_COLORS[r % len(BANNER_COLORS)]
        shadow = tuple(int(v * 0.55) for v in col)
        for c, chh in enumerate(row):
            x, y = x0 + c * cw, y0 + r * ch
            cx, cy = x + cw / 2, y + ch / 2
            if chh == "█":
                d.rectangle([x, y, x + cw, y + ch], fill=col)
                continue
            segs = {
                "═": [((x, cy), (x + cw, cy))],
                "║": [((cx, y), (cx, y + ch))],
                "╗": [((x, cy), (cx, cy)), ((cx, cy), (cx, y + ch))],
                "╔": [((x + cw, cy), (cx, cy)), ((cx, cy), (cx, y + ch))],
                "╝": [((x, cy), (cx, cy)), ((cx, cy), (cx, y))],
                "╚": [((x + cw, cy), (cx, cy)), ((cx, cy), (cx, y))],
            }.get(chh, [])
            for (ax, ay), (bx, by) in segs:  # double line = two parallel strokes
                for off in (-3, 3):
                    if ay == by:
                        d.line([(ax, ay + off), (bx, by + off)], fill=shadow, width=2)
                    else:
                        d.line([(ax + off, ay), (bx + off, by)], fill=shadow, width=2)
    return len(rows[0]) * cw, len(rows) * ch


def render_banner(n_rows, sub=True):
    img, d = base()
    cw, ch = 17, 24
    bw = len(BANNER[0]) * cw
    x0, y0 = (WIDTH - bw) / 2, 140
    draw_block_text(d, x0, y0, BANNER[:n_rows], cw, ch)
    if sub:
        sw = sum(font.getlength(t) for t, _ in BANNER_SUB)
        x = (WIDTH - sw) / 2
        for t, c in BANNER_SUB:
            d.text((x, y0 + len(BANNER) * ch + 40), t, font=font, fill=COLORS[c])
            x += font.getlength(t)
    return img


def progress(pct):
    n = 34
    full = int(n * pct)
    return [("loading profile ", "dim"), ("[", "text"), ("#" * full, "green"), ("." * (n - full), "dim"),
            ("]", "text"), (f" {int(pct * 100):3d}%", "text")]


frames, durations = [], []


def add(img, ms):
    frames.append(img)
    durations.append(ms)


# --- boot ---
log = []
for on in (True, False, True):
    add(render([[("", "text")]], cursor=True, cursor_on=on), 250)
for status, text in BOOT:
    log.append(boot_line(status, text))
    add(render(log), BOOT_MS if status != "WARN" else 600)
for p in range(0, 101, 10):
    add(render(log + [[]] + [progress(p / 100)]), 70)
add(render(log + [[]] + [progress(1)] + [[("Welcome back, Naoto.", "accent")]]), 1100)

# --- banner ---
for k in range(1, len(BANNER) + 1):
    add(render_banner(k, sub=False), 90)
add(render_banner(len(BANNER)), 2200)

# --- commands ---
history = []
for scene in SCENES:
    cmd = scene["cmd"]
    for on in (True, False):
        add(render(history + [prompt("")], cursor=True, cursor_on=on), 260)
    for i in range(1, len(cmd) + 1):
        add(render(history + [prompt(cmd[:i])], cursor=True), TYPE_MS)
    add(render(history + [prompt(cmd)], cursor=True), 300)
    history.append(prompt(cmd))
    for line in scene["out"]:
        history.append(line)
        add(render(history), LINE_MS)
    history.append([])
    durations[-1] = PAUSE_SCENE

for on in (True, False, True, False):
    add(render(history + [prompt("")], cursor=True, cursor_on=on), FINAL_HOLD // 4)

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
pal = [f.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for f in frames]
pal[0].save(OUTPUT, save_all=True, append_images=pal[1:], duration=durations, loop=0, optimize=True)
print(f"Saved {OUTPUT}  ({len(frames)} frames, {sum(durations) / 1000:.1f}s, {os.path.getsize(OUTPUT) / 1024:.0f} KB)")
