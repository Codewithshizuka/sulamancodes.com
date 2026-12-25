"""
New Year ASCII Fireworks - Sulaiman Codes (original implementation)

Fireworks launch from the bottom of the stage, assemble into 3, 2, 1,
burst, then form HAPPY NEW YEAR 2027 while red/gold fireworks explode
behind the text. The bottom panel scrolls this file's own code.

Run:
    pip install pillow numpy
    python fireworks.py            # renders fireworks.mp4 (needs ffmpeg)
    python fireworks.py --frames   # renders PNG frames instead
"""
import math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
STAGE_H = 1180                 # animation: top ~61% of the frame
FPS, DURATION = 24, 24.0
CHARS = "*+x#%@o:."
GOLD = [(255, 226, 160), (255, 205, 110), (255, 180, 80), (255, 240, 200)]
RED = [(255, 70, 60), (255, 45, 45), (255, 110, 80)]
WHITE = [(255, 255, 255), (255, 246, 220)]
random.seed(2027)

def font(path, size):
    for p in [path, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONO_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---------- glyph sprites (tiny ASCII characters, pre-rendered) ----------
_glyphs = {}
def glyph(ch, color, size=15):
    key = (ch, color, size)
    if key not in _glyphs:
        img = Image.new("RGBA", (size + 4, size + 4), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((2, 0), ch, font=font(MONO_B, size),
                                 fill=color + (255,))
        _glyphs[key] = img
    return _glyphs[key]

def stamp(img, x, y, ch, color, size=15):
    g = glyph(ch, color, size)
    img.paste(g, (int(x) - size // 2, int(y) - size // 2), g)

def shade(color, f):
    f = round(max(0.0, min(1.0, f)) * 10) / 10
    return tuple(int(c * f) for c in color)

# ---------- text -> ASCII mask points ----------
def mask_points(lines, cx, cy, max_w, line_h, step=8, cap=3400):
    """Sample points inside big bold text; fireworks fly to these points."""
    size = 900
    while size > 40:
        f = font(SANS_B, size)
        widths = [ImageDraw.Draw(Image.new("L", (10, 10))).textlength(s, font=f)
                  for s in lines]
        if max(widths) <= max_w:
            break
        size -= 20
    f = font(SANS_B, size)
    total_h = line_h * len(lines)
    mask = Image.new("L", (W, STAGE_H), 0)
    d = ImageDraw.Draw(mask)
    y = cy - total_h // 2
    for s in lines:
        w = d.textlength(s, font=f)
        d.text((cx - w / 2, y), s, font=f, fill=255)
        y += line_h
    a = np.array(mask)
    ys, xs = np.nonzero(a[::step, ::step] > 90)
    pts = [(float(x * step), float(y * step)) for x, y in zip(xs, ys)]
    random.shuffle(pts)
    return pts[:cap]

NUMBERS = {n: mask_points([n], W // 2, 480, 540, 620, step=7, cap=3400)
           for n in "321"}
MESSAGE = mask_points(["HAPPY", "NEW YEAR", "2027"], W // 2, 580, 980, 255,
                      step=6, cap=5200)

# per-point character / colour / launch origin, fixed for stability
def decorate(pts):
    return [(x, y, random.choice(CHARS), random.choice(GOLD),
             W // 2 + random.uniform(-260, 260), random.uniform(0, 0.55))
            for x, y in pts]
NUM_PTS = {n: decorate(p) for n, p in NUMBERS.items()}
MSG_PTS = decorate(MESSAGE)

# ---------- fireworks bursts (analytic, dense, with trails) ----------
BURSTS = [  # (time, x, y, colour set, count, power)
    (9.0, 540, 430, GOLD, 900, 560), (9.7, 250, 560, RED, 650, 460),
    (10.4, 830, 540, GOLD, 650, 460), (11.1, 540, 330, WHITE, 800, 520),
    (13.5, 170, 380, RED, 500, 400), (15.0, 910, 360, GOLD, 500, 400),
    (16.5, 540, 240, RED, 600, 430), (18.0, 180, 700, GOLD, 450, 380),
    (19.5, 900, 700, RED, 450, 380), (21.0, 300, 350, GOLD, 700, 500),
    (21.6, 780, 350, RED, 700, 500), (22.2, 540, 260, WHITE, 900, 560),
]
_burst_cache = {}
def burst_particles(i):
    if i not in _burst_cache:
        rng = random.Random(9000 + i)
        _, _, _, colors, n, power = BURSTS[i]
        ps = []
        for _ in range(n):
            a = rng.uniform(0, math.tau)
            s = power * (0.06 + 0.94 * rng.random() ** 1.7)
            ps.append((math.cos(a) * s, math.sin(a) * s,
                       rng.choice(CHARS), rng.choice(colors),
                       rng.uniform(1.4, 2.6)))
        _burst_cache[i] = ps
    return _burst_cache[i]

def draw_bursts(img, t):
    for i, (t0, bx, by, _, _, _) in enumerate(BURSTS):
        age = t - t0
        if age < 0 or age > 2.8:
            continue
        for vx, vy, ch, color, life in burst_particles(i):
            if age > life:
                continue
            drag = 1 - math.exp(-1.6 * age)
            x = bx + vx * drag / 1.6
            y = by + vy * drag / 1.6 + 150 * age * age
            fade = max(0.0, 1 - age / life)
            for k in range(5):                      # smooth trail
                f = fade * (1 - k * 0.18)
                if f <= 0.05:
                    break
                stamp(img, x - vx * 0.016 * k, y - vy * 0.016 * k + 6 * k,
                      ch, shade(color, f), 15 if k == 0 else 12)

# ---------- assemble / hold / explode text made of fireworks ----------
def ease(u):
    return 1 - (1 - u) ** 3

def draw_text_fireworks(img, pts, local_t, assemble=1.7, hold_end=2.6,
                        explode=0.45, flicker=True):
    for x, y, ch, color, ox, delay in pts:
        if local_t < delay * 0.5:
            continue
        u = min(1.0, max(0.0, (local_t - delay) / assemble))
        if u < 1.0:                                  # launch + converge
            e = ease(u)
            px = ox + (x - ox) * e
            py = (STAGE_H - 30) + (y - (STAGE_H - 30)) * e - math.sin(e * math.pi) * 120
            stamp(img, px, py + 26, ".", shade(color, 0.45), 12)   # trail
            stamp(img, px, py + 13, ":", shade(color, 0.7), 12)
            stamp(img, px, py, ch, color, 15)
        elif local_t < hold_end:                     # hold, gentle flicker
            f = 0.82 + 0.18 * math.sin(local_t * 9 + x * 0.05 + y * 0.03) \
                if flicker else 1.0
            stamp(img, x, y, ch, shade(color, f), 15)
        else:                                        # explode outward
            v = (local_t - hold_end) / explode
            if v >= 1:
                continue
            dx, dy = x - W / 2, y - 520
            d = max(60.0, math.hypot(dx, dy))
            px = x + dx / d * 260 * v
            py = y + dy / d * 260 * v + 130 * v * v
            stamp(img, px, py, ch, shade(color, 1 - v), 15)

def draw_crown(img, t):
    """Red/gold arc of sparks crowning the message."""
    for i in range(90):
        a = math.pi * (i / 89)
        x = W / 2 + math.cos(a) * 455
        y = 560 - math.sin(a) * 400
        f = 0.55 + 0.45 * math.sin(t * 6 + i * 0.7)
        stamp(img, x, y, "*", shade(RED[0] if i % 3 else GOLD[1], f), 15)

def draw_reflection(img, t):
    rng = random.Random(77)
    for i in range(130):
        x = rng.uniform(60, W - 60)
        y = STAGE_H - 46 + rng.uniform(0, 34)
        w = rng.uniform(14, 54)
        f = 0.16 + 0.2 * abs(math.sin(t * 2.2 + i))
        d = ImageDraw.Draw(img)
        d.line([(x, y), (x + w, y)], fill=shade(GOLD[1], f), width=3)

# ---------- bottom code panel: this file, scrolling ----------
try:
    CODE_LINES = open(os.path.abspath(__file__), encoding="utf-8").read().splitlines()
except Exception:
    CODE_LINES = ["# fireworks.py"]
CODE_LINES = [l for l in CODE_LINES if l.strip()] or CODE_LINES

def draw_code_panel(img, t):
    d = ImageDraw.Draw(img)
    d.rectangle([0, STAGE_H, W, H], fill=(13, 17, 23))
    d.rectangle([0, STAGE_H, W, STAGE_H + 54], fill=(22, 27, 34))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([26 + i * 38, STAGE_H + 17, 46 + i * 38, STAGE_H + 37], fill=c)
    d.text((160, STAGE_H + 13), "fireworks.py", font=font(MONO, 26),
           fill=(201, 209, 217))
    f = font(MONO, 23)
    lh, visible = 31, (H - STAGE_H - 70) // 31
    start = int(t * 4.2) % max(1, len(CODE_LINES) - visible)
    for row in range(visible):
        idx = start + row
        if idx >= len(CODE_LINES):
            break
        line = CODE_LINES[idx][:72]
        y = STAGE_H + 66 + row * lh
        if row == visible // 2:
            d.rectangle([0, y - 3, W, y + lh - 4], fill=(31, 36, 44))
        d.text((22, y), f"{idx + 1:3d}", font=f, fill=(110, 118, 129))
        stripped = line.lstrip()
        color = (201, 209, 217)
        if stripped.startswith("#"):
            color = (139, 148, 158)
        elif stripped.startswith(("def ", "class ", "import", "from", "for ", "if ", "return")):
            color = (255, 123, 114)
        elif '"' in line or "'" in line:
            color = (165, 214, 255)
        d.text((92, y), line, font=f, fill=color)

def pill(img, text, cy, bg=(190, 30, 45)):
    d = ImageDraw.Draw(img)
    f = font(SANS_B, 40)
    w = d.textlength(text, font=f) + 64
    d.rounded_rectangle([(W - w) / 2, cy - 42, (W + w) / 2, cy + 42],
                        radius=42, fill=bg)
    d.text(((W - w) / 2 + 32, cy - 26), text, font=f, fill=(255, 255, 255))

# ---------- one frame ----------
def render_frame(t):
    img = Image.new("RGB", (W, H), (0, 0, 0))
    draw_bursts(img, t)
    if t < 9:                                        # 3 -> 2 -> 1
        n = "321"[int(t // 3)]
        draw_text_fireworks(img, NUM_PTS[n], t % 3)
    elif t >= 12:                                    # HAPPY NEW YEAR 2027
        draw_crown(img, t)
        draw_text_fireworks(img, MSG_PTS, t - 12, assemble=2.2,
                            hold_end=99, explode=1)
    draw_reflection(img, t)
    if t < 3:
        pill(img, "I coded New Year fireworks in Python", 92)
    if t >= 21:
        pill(img, "Get this code from my website - link in bio", STAGE_H - 92)
    draw_code_panel(img, t)
    return img

def main():
    frames = int(FPS * DURATION)
    if "--frames" in sys.argv:
        os.makedirs("frames", exist_ok=True)
        for i in range(frames):
            render_frame(i / FPS).save(f"frames/{i:04d}.png")
        print("frames written to frames/")
        return
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         "fireworks.mp4"], stdin=subprocess.PIPE)
    for i in range(frames):
        proc.stdin.write(render_frame(i / FPS).tobytes())
    proc.stdin.close(); proc.wait()
    print("fireworks.mp4 written")

if __name__ == "__main__":
    main()
