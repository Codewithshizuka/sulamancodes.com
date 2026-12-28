#!/usr/bin/env python3
"""
New Year Rocket — SULAIMAN
Original Sulaiman Codes animation. This exact code renders the video:
  drag the match -> light the fuse -> rocket launch ->
  2026 explodes into 2027 -> fireworks write SULAIMAN in the sky.

Run:  python3 rocket_sulaiman.py            # renders rocket_sulaiman.mp4 (needs ffmpeg)
      python3 rocket_sulaiman.py --frame 22.5 frame.png
Requires: Pillow, numpy, ffmpeg on PATH.
"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS, DUR = 1080, 1920, 60, 28.0
NAME = "SULAIMAN"          # <-- change the name here
rng = np.random.default_rng(2027)

# ---------- fonts ----------
def font(size, kind="display"):
    paths = {
        "display": [os.path.expanduser("~/workspace/fonts/Calistoga-Regular.ttf"),
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
        "bold":    ["/usr/share/fonts/truetype/noto/NotoSans-Black.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
        "mono":    ["/usr/share/fonts/truetype/noto/NotoSansMono-Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"],
        "sans":    ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    }[kind]
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

# ---------- easing ----------
def clamp01(x): return np.clip(x, 0.0, 1.0)
def ease_io(x): x = clamp01(x); return x * x * (3 - 2 * x)
def ease_out(x): x = clamp01(x); return 1 - (1 - x) ** 3
def lerp(a, b, t): return a + (b - a) * t

# ---------- background ----------
def make_bg():
    top = np.array([4, 6, 26], float); mid = np.array([16, 10, 48], float)
    hor = np.array([58, 22, 62], float)
    g = np.zeros((H, 1, 3))
    for y in range(H):
        f = y / H
        g[y, 0] = lerp(top, mid, f / 0.62) if f < 0.62 else lerp(mid, hor, (f - 0.62) / 0.38)
    return Image.fromarray(np.repeat(g, W, axis=1).astype(np.uint8))

BG = make_bg()
STARS = [(rng.uniform(0, W), rng.uniform(0, 1500), rng.uniform(1, 3.2),
          rng.uniform(0, 6.28), rng.uniform(0.5, 2.2)) for _ in range(220)]
BUILDINGS = []
_x = -20
while _x < W + 40:
    bw = rng.uniform(60, 130); bh = rng.uniform(120, 380)
    wins = [(rng.uniform(8, bw - 14), rng.uniform(14, bh - 20)) for _ in range(int(bw * bh / 2600))]
    BUILDINGS.append((_x, bw, bh, wins)); _x += bw + rng.uniform(4, 18)

def _star_layer():
    im = Image.new("RGBA", (W, 1600), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for sx, sy, r, ph, sp in STARS:
        a = int(255 * (0.45 + 0.55 * abs(math.sin(ph))))
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 246, 220, a))
    return im
STAR_LAYER = _star_layer()

def _skyline_layer():
    im = Image.new("RGBA", (W, 920), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    base = 420
    for bx, bw, bh, wins in BUILDINGS:
        d.rectangle([bx, base - bh, bx + bw, base + 30], fill=(9, 8, 26, 255))
        for wx, wy in wins:
            if math.sin(wx * 12.9 + wy * 7.7) > -0.25:
                d.rectangle([bx + wx, base - bh + wy, bx + wx + 6, base - bh + wy + 9],
                            fill=(255, 196, 96, 255))
    d.rectangle([0, base + 26, W, 920], fill=(18, 11, 38, 255))
    for _ in range(260):
        gx, gy = rng.uniform(0, W), rng.uniform(base + 60, 900)
        d.ellipse([gx, gy, gx + 4, gy + 4], fill=(255, 190, 110, 160))
    d.rectangle([0, base + 26, W, base + 32], fill=(90, 52, 92, 255))
    return im
SKYLINE_LAYER = _skyline_layer()

def draw_sky(img, d, t, cam):
    """cam = camera rise in px (ground/skyline fall away, stars parallax)."""
    off = int(cam * 0.25) % 1600
    img.paste(STAR_LAYER, (0, off - 1600), STAR_LAYER)
    img.paste(STAR_LAYER, (0, off), STAR_LAYER)
    mx, my = 958, 138 + cam * 0.12
    d.ellipse([mx - 50, my - 50, mx + 50, my + 50], fill=(252, 240, 205))
    d.ellipse([mx - 22, my - 60, mx + 66, my + 40], fill=(10, 9, 40))
    base = 1460 + cam
    if base < H + 420:
        img.paste(SKYLINE_LAYER, (0, int(base - 420)), SKYLINE_LAYER)

# ---------- particle glow buffer (half res, trails) ----------
BW, BH = W // 2, H // 2
BUF = np.zeros((BH, BW, 3), np.float32)

def splat(xs, ys, cols, gain=1.0, big=False):
    xi = (np.asarray(xs) / 2).astype(int); yi = (np.asarray(ys) / 2).astype(int)
    cols = np.asarray(cols, np.float32)
    g = np.asarray(gain, np.float32)
    if g.ndim == 1:
        g = g[:, None]
    vals = cols * g
    offsets = [(0, 0), (1, 0), (0, 1), (1, 1)] if big else [(0, 0)]
    for dx, dy in offsets:
        xx, yy = xi + dx, yi + dy
        ok = (xx >= 0) & (xx < BW) & (yy >= 0) & (yy < BH)
        if ok.any():
            np.add.at(BUF, (yy[ok], xx[ok]), vals[ok])

def composite(img):
    glow = Image.fromarray(np.clip(BUF, 0, 255).astype(np.uint8))
    glow = glow.filter(ImageFilter.GaussianBlur(1.0)).resize((W, H), Image.BILINEAR)
    return ImageChops.add(img, glow)

# ---------- text -> particle targets ----------
def text_points(text, size, cx, cy, n):
    f = font(size, "bold")
    m = Image.new("L", (W, 420), 0); d = ImageDraw.Draw(m)
    bb = d.textbbox((0, 0), text, font=f)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], (420 - (bb[3] - bb[1])) / 2 - bb[1]),
           text, font=f, fill=255)
    ys, xs = np.nonzero(np.asarray(m) > 110)
    idx = rng.choice(len(xs), n, replace=len(xs) < n)
    return np.stack([xs[idx].astype(float), ys[idx].astype(float) - 210 + cy], axis=1)

N_YEAR, N_NAME = 4200, 5400
P2026 = text_points("2026", 300, W / 2, 820, N_YEAR)
P2027 = text_points("2027", 300, W / 2, 820, N_YEAR)
PNAME = text_points(NAME, 168, W / 2, 950, N_NAME)
CENTER = np.array([W / 2, 820.0])
year_start = CENTER + rng.normal(0, 26, (N_YEAR, 2))
year_burst_dir = rng.normal(0, 1, (N_YEAR, 2)); year_burst_dir /= np.linalg.norm(year_burst_dir, axis=1, keepdims=True)
year_burst_dist = rng.uniform(180, 560, N_YEAR)
_ang = rng.uniform(0, 6.283, N_NAME); _rad = rng.uniform(430, 700, N_NAME)
name_start = np.stack([W / 2 + np.cos(_ang) * _rad, 950 + np.sin(_ang) * _rad * 0.82], axis=1)
name_delay = rng.uniform(0, 0.55, N_NAME)
tw = rng.uniform(0, 6.28, max(N_YEAR, N_NAME))

def grad_cols(pts, c1, c2, c3=None):
    f = np.clip((pts[:, 0] - 60) / (W - 120), 0, 1)
    c1, c2 = np.array(c1, float), np.array(c2, float)
    if c3 is None:
        return c1[None] + (c2 - c1)[None] * f[:, None]
    c3 = np.array(c3, float); out = np.empty((len(pts), 3))
    lo = f < 0.5
    out[lo] = c1 + (c2 - c1) * (f[lo] * 2)[:, None]
    out[~lo] = c2 + (c3 - c2) * ((f[~lo] - 0.5) * 2)[:, None]
    return out

YEAR_COLS = grad_cols(P2027, (255, 150, 30), (255, 70, 110), (255, 190, 60))
NAME_COLS = grad_cols(PNAME, (255, 165, 35), (255, 215, 95), (255, 95, 150))

# ---------- firework bursts ----------
PALETTES = [[(255, 190, 80), (255, 240, 200)], [(255, 96, 120), (255, 180, 190)],
            [(110, 220, 255), (220, 250, 255)], [(190, 140, 255), (255, 210, 255)],
            [(120, 255, 180), (230, 255, 235)]]
BURSTS = [  # time, x, y, palette, n, speed
    (12.25, 540, 820, 0, 380, 660), (15.0, 250, 520, 1, 240, 520),
    (15.15, 830, 520, 2, 240, 520), (16.4, 540, 430, 3, 260, 560),
    (18.3, 200, 640, 2, 220, 500), (18.55, 880, 640, 1, 220, 500),
    (20.2, 540, 380, 0, 280, 580), (21.6, 170, 470, 4, 220, 500),
    (21.85, 910, 470, 3, 220, 500), (23.2, 330, 330, 1, 230, 520),
    (23.45, 750, 330, 2, 230, 520), (24.8, 540, 300, 0, 320, 640),
    (26.2, 220, 560, 3, 200, 480), (26.45, 860, 560, 4, 200, 480),
    (13.7, 180, 1180, 2, 200, 470), (14.0, 900, 1180, 1, 200, 470),
    (17.0, 170, 1220, 4, 200, 470), (17.3, 910, 1220, 3, 200, 470),
    (22.9, 540, 1400, 0, 220, 500), (25.6, 540, 1400, 1, 220, 500),
]
burst_state = {}
def step_bursts(t, dt):
    for i, (bt, bx, by, pal, n, spd) in enumerate(BURSTS):
        if t < bt or t > bt + 2.0:
            continue
        if i not in burst_state:
            ang = rng.uniform(0, 6.283, n); v = spd * np.sqrt(rng.uniform(0.08, 1, n))
            cols = np.array([PALETTES[pal][rng.integers(0, 2)] for _ in range(n)], float)
            burst_state[i] = [np.tile([bx, by], (n, 1)).astype(float),
                              np.stack([np.cos(ang) * v, np.sin(ang) * v], 1), cols]
        pos, vel, cols = burst_state[i]
        vel[:, 1] += 300 * dt; vel *= (1 - 1.15 * dt); pos += vel * dt
        fade = clamp01(1 - (t - bt) / 1.9)
        splat(pos[:, 0], pos[:, 1], cols, gain=0.8 * fade * fade + 0.04, big=True)

# ---------- rocket / match / smoke ----------
smoke = []  # x, y, r, born, vx
def draw_rocket(d, x, y, t, flame):
    """Rocket centred at (x, y); body ~230 tall."""
    wob = math.sin(t * 31) * (2.2 if flame > 0 else 0)
    x += wob
    if flame > 0:
        fl = (150 + 55 * math.sin(t * 47) + rng.uniform(-18, 18)) * flame
        for k, col in enumerate([(255, 120, 40), (255, 180, 60), (255, 240, 190)]):
            fw = (46 - k * 13) * flame
            d.polygon([(x - fw, y + 108), (x + fw, y + 108), (x, y + 108 + fl - k * 34)], fill=col)
    d.polygon([(x - 52, y + 112), (x - 96, y + 168), (x - 40, y + 150)], fill=(214, 48, 74))
    d.polygon([(x + 52, y + 112), (x + 96, y + 168), (x + 40, y + 150)], fill=(214, 48, 74))
    d.rounded_rectangle([x - 54, y - 60, x + 54, y + 116], 46, fill=(244, 246, 252))
    d.polygon([(x - 54, y - 52), (x + 54, y - 52), (x, y - 168)], fill=(232, 62, 92))
    d.rectangle([x - 54, y + 78, x + 54, y + 116], fill=(255, 176, 66))
    d.ellipse([x - 27, y - 22, x + 27, y + 32], fill=(38, 60, 110), outline=(255, 196, 84), width=6)
    d.ellipse([x - 14, y - 12, x + 2, y + 6], fill=(170, 220, 255))
    for i, sy in enumerate(range(-38, 70, 36)):
        d.ellipse([x - 40, y + sy, x - 30, y + sy + 10], fill=(255, 92, 120))
        d.ellipse([x + 30, y + sy, x + 40, y + sy + 10], fill=(110, 220, 255))
    return x, y + 116

def draw_match(d, x, y, t, lit):
    """Match held diagonally, head at (x, y)."""
    ex, ey = x - 155, y + 128
    d.line([ex, ey, x, y], fill=(222, 178, 120), width=17)
    d.line([ex, ey, x, y], fill=(240, 205, 155), width=8)
    d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(196, 44, 58))
    if lit:
        fl = 1 + 0.22 * math.sin(t * 39)
        for k, col in enumerate([(255, 116, 36), (255, 186, 64), (255, 246, 205)]):
            rw, rh = (34 - k * 9) * fl, (74 - k * 19) * fl
            d.ellipse([x - rw, y - rh - 8, x + rw, y + 14], fill=col)
        splat([x + rng.normal(0, 16) for _ in range(14)],
              [y - rng.uniform(0, 90) for _ in range(14)],
              [(255, 190, 90)] * 14, gain=0.8)

def pill(d, cx, cy, text, size=44, fg=(255, 255, 255), bg=(16, 12, 44)):
    f = font(size, "sans"); bb = d.textbbox((0, 0), text, font=f)
    tw_, th = bb[2] - bb[0], bb[3] - bb[1]
    d.rounded_rectangle([cx - tw_ / 2 - 34, cy - th / 2 - 22, cx + tw_ / 2 + 34, cy + th / 2 + 26],
                        44, fill=bg, outline=(255, 196, 84), width=3)
    d.text((cx - tw_ / 2 - bb[0], cy - th / 2 - bb[1]), text, font=f, fill=fg)

def centre_text(d, cx, cy, text, f, fill, stroke=0, stroke_fill=(10, 6, 30)):
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1]),
           text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)

# ---------- code typing scene ----------
CODE_LINES = [
    [("import ", (255, 123, 172)), ("fireworks", (130, 220, 255))],
    [("rocket", (255, 214, 120)), (" = fireworks.Rocket()", (235, 238, 255))],
    [("match.drag_to", (130, 220, 255)), ("(rocket.fuse)", (235, 238, 255))],
    [("rocket.launch", (130, 220, 255)), ("()", (235, 238, 255))],
    [("sky.explode", (130, 220, 255)), ("(", (235, 238, 255)),
     ('"2026"', (255, 176, 102)), (")  ", (235, 238, 255)),
     ("# bye bye", (120, 130, 165))],
    [("sky.write", (130, 220, 255)), ("(", (235, 238, 255)),
     ('"2027"', (255, 176, 102)), (")", (235, 238, 255))],
    [("sky.write", (130, 220, 255)), ("(", (235, 238, 255)),
     (f'"{NAME}"', (255, 176, 102)), (")", (235, 238, 255))],
    [("fireworks.celebrate", (130, 220, 255)), ("()", (235, 238, 255))],
]
TOTAL_CHARS = sum(len(s) for line in CODE_LINES for s, _ in line)

def code_scene(t):
    img = BG.copy(); d = ImageDraw.Draw(img, "RGBA")
    draw_sky(img, d, t, 0)
    d.rectangle([0, 0, W, H], fill=(4, 5, 20, 120))
    centre_text(d, W / 2, 215, "I coded a rocket that", font(76, "display"), (255, 255, 255), 2)
    centre_text(d, W / 2, 312, "writes his name in the sky", font(76, "display"), (255, 205, 105), 2)
    pill(d, W / 2, 425, "PYTHON  •  NEW YEAR 2027", 36, (255, 220, 150))
    # editor window
    d.rounded_rectangle([56, 540, W - 56, 1560], 30, fill=(17, 19, 38), outline=(70, 76, 130), width=3)
    d.rounded_rectangle([56, 540, W - 56, 636], 30, fill=(26, 29, 54))
    d.rectangle([56, 606, W - 56, 636], fill=(26, 29, 54))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([96 + i * 52, 572, 124 + i * 52, 600], fill=c)
    d.text((290, 566), "rocket_sulaiman.py", font=font(38, "mono"), fill=(200, 208, 240))
    shown = int(TOTAL_CHARS * clamp01((t - 0.35) / 3.9))
    f = font(41, "mono"); y = 700; count = 0; cursor = None
    for li, line in enumerate(CODE_LINES):
        d.text((96, y), str(li + 1), font=f, fill=(95, 102, 145))
        x = 168
        for s, col in line:
            take = max(0, min(len(s), shown - count)); count += len(s)
            if take:
                d.text((x, y), s[:take], font=f, fill=col)
                x += d.textlength(s[:take], font=f)
            if take < len(s) and cursor is None:
                cursor = (x, y)
        if cursor is None and count >= shown:
            cursor = (x, y)
        y += 96
    if cursor and int(t * 2) % 2 == 0:
        d.rectangle([cursor[0] + 4, cursor[1] + 4, cursor[0] + 30, cursor[1] + 50], fill=(255, 205, 105))
    pill(d, W / 2, 1705, "watch what happens next", 42, (235, 238, 255))
    return img

# ---------- main scene ----------
def scene(t, dt):
    # camera: rises with rocket 9.2-12.2, settles for sky show
    cam = 1500 * ease_io((t - 9.2) / 3.0)
    img = BG.copy(); d = ImageDraw.Draw(img, "RGBA")
    draw_sky(img, d, t, cam)
    ground_y = 1486 + cam

    # launch pad
    if ground_y < H + 200:
        d.polygon([(430, ground_y), (650, ground_y), (600, ground_y - 130), (480, ground_y - 130)],
                  fill=(40, 36, 74))
        d.rectangle([400, ground_y - 16, 680, ground_y + 4], fill=(74, 62, 120))

    # rocket position
    if t < 9.2:
        rx, ry = 540, 1220 + (math.sin(t * 55) * 2.5 if t > 8.4 else 0)
        flame = 0.35 * clamp01((t - 8.7) / 0.5)
    elif t < 12.25:
        f = ease_io((t - 9.2) / 3.05) ** 1.15
        rx, ry = 540 + math.sin(t * 9) * 14 * f, lerp(1220, 820, f)
        flame = 1.0
        if rng.random() < 0.9:
            smoke.append([rx + rng.normal(0, 30), ry + 190, rng.uniform(16, 34), t, rng.normal(0, 40)])
    else:
        rx = ry = -999; flame = 0
    # smoke (behind rocket, drifts down as camera rises)
    for s in smoke:
        age = t - s[3]
        if 0 <= age < 1.7:
            r = s[2] + age * 58; a = int(105 * clamp01(1 - age / 1.7))
            yy = s[1] + age * 190 + (cam - 1500 * ease_io((s[3] - 9.2) / 3.0))
            d.ellipse([s[0] - r, yy - r * 0.72, s[0] + r, yy + r * 0.72], fill=(190, 190, 215, a))
    if t < 12.25:
        draw_rocket(d, rx, ry, t, flame)
        if t > 8.7:  # launch sparks
            splat([rx + rng.normal(0, 90) for _ in range(46)],
                  [ry + 130 + rng.uniform(0, 260) for _ in range(46)],
                  [(255, 190, 90)] * 46, gain=0.9)

    # fuse + match (5.0-9.2)
    if 5.0 <= t < 9.3:
        fuse_pts = [(540 + 120 * math.sin(i / 26 * 2.4), 1336 + i * 5.4) for i in range(27)]
        d.line(fuse_pts, fill=(210, 170, 110), width=7)
        if t < 7.6:  # dragging the match in
            f = ease_io((t - 5.3) / 2.1)
            mx, my = lerp(215, 648, f), lerp(1000, 1462, f)
            # dashed drag path + cursor
            for i in range(16):
                pf = i / 15
                if pf < f:
                    px, py = lerp(215, 648, pf), lerp(1000, 1462, pf)
                    d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=(255, 220, 160, 170))
            draw_match(d, mx, my, t, lit=True)
            cxp, cyp = mx - 155, my + 128
            d.polygon([(cxp, cyp), (cxp + 16, cyp + 58), (cxp + 34, cyp + 40),
                       (cxp + 52, cyp + 76), (cxp + 72, cyp + 64), (cxp + 54, cyp + 30),
                       (cxp + 86, cyp + 30)], fill=(255, 255, 255), outline=(20, 16, 44))
            pill(d, W / 2, 360, "drag the match…", 48)
        else:  # fuse burning toward rocket
            f = clamp01((t - 7.6) / 1.15)
            i = int((1 - f) * 26)
            sx, sy = fuse_pts[max(0, i)]
            splat([sx + rng.normal(0, 22) for _ in range(40)],
                  [sy + rng.normal(0, 22) for _ in range(40)],
                  [(255, 200, 100)] * 40, gain=1.1)
            d.ellipse([sx - 15, sy - 15, sx + 15, sy + 15], fill=(255, 246, 205))
            draw_match(d, lerp(648, 300, ease_io((t - 7.6) / 0.8)),
                       lerp(1462, 1270, ease_io((t - 7.6) / 0.8)), t, lit=True)
            if t < 8.75:
                pill(d, W / 2, 360, "fuse lit!", 48, (255, 220, 150))

    step_bursts(t, dt)

    # year particles: 2026 forms, explodes, reforms as 2027
    if t >= 12.25:
        if t < 14.6:
            f = ease_io((t - 12.35) / 1.7)
            pos = year_start + (P2026 - year_start) * f[:, None] if False else \
                  year_start + (P2026 - year_start) * f
            gain = 0.55 + 0.45 * f
        elif t < 15.45:
            f = ease_out((t - 14.6) / 0.85)
            pos = P2026 + year_burst_dir * (year_burst_dist * f)[:, None]
            pos[:, 1] += 130 * f * f
            gain = 1.0 - 0.35 * f
        elif t < 17.9:
            burst_pos = P2026 + year_burst_dir * year_burst_dist[:, None]
            burst_pos[:, 1] += 130
            f = ease_io((t - 15.45) / 1.75)
            pos = burst_pos + (P2027 - burst_pos) * f
            gain = 0.65 + 0.45 * f
        else:
            f = ease_out((t - 17.9) / 1.1)
            pos = P2027 + year_burst_dir * (420 * f)
            pos[:, 1] -= 260 * f
            gain = max(0.0, 1.05 * (1 - f))
        if gain > 0.01:
            flick = 0.82 + 0.3 * np.sin(t * 7 + tw[:N_YEAR])
            splat(pos[:, 0], pos[:, 1], YEAR_COLS, gain=gain * 0.34, big=True)
            splat(pos[:, 0], pos[:, 1], YEAR_COLS * flick[:, None], gain=gain * 0.16, big=True)

    # name particles fly up and write SULAIMAN
    if t >= 18.1:
        f = ease_io((t - 18.1 - name_delay) / 2.3)
        pos = name_start + (PNAME - name_start) * f[:, None]
        pos[:, 0] += np.sin(f * 9 + tw[:N_NAME]) * 26 * (1 - f)
        pos[:, 1] += np.sin(t * 2.1 + PNAME[:, 0] / 130) * 5 * f  # gentle wave once formed
        flick = 0.85 + 0.3 * np.sin(t * 6 + tw[:N_NAME])
        splat(pos[:, 0], pos[:, 1], NAME_COLS, gain=0.03 + 0.30 * f, big=True)
        splat(pos[:, 0], pos[:, 1], NAME_COLS * flick[:, None], gain=(0.03 + 0.14 * f), big=True)

    img = composite(img); d = ImageDraw.Draw(img, "RGBA")
    if t >= 20.6:
        a = clamp01((t - 20.6) / 0.9)
        centre_text(d, W / 2, 640, "H A P P Y   N E W   Y E A R", font(58, "display"),
                    (255, 238, 205, int(255 * a)), 2)
        centre_text(d, W / 2, 1140, "2 0 2 7", font(64, "display"),
                    (255, 205, 105, int(255 * a)), 2)
    if t >= 25.2:
        a = clamp01((t - 25.2) / 0.7)
        pill(d, W / 2, 1620, "Get this code from my website", 46,
             (255, 255, 255), (16, 12, 44))
        pill(d, W / 2, 1745, "link in bio", 46, (255, 220, 150), (16, 12, 44))
    return img

def render_frame(t):
    """Simulate from 0 so particle trails are exact, return frame at t."""
    global BUF, smoke, burst_state
    BUF[:] = 0; smoke = []; burst_state = {}
    dt = 1 / FPS; img = None
    steps = max(1, int(round(t * FPS)))
    for i in range(steps + 1):
        tt = i * dt
        BUF *= 0.70
        if tt < 5.0:
            img = code_scene(tt)
        elif tt < 5.45:
            f = clamp01((tt - 5.0) / 0.45)
            img = Image.blend(code_scene(tt), scene(tt, dt), ease_io(f))
        else:
            img = scene(tt, dt)
    return img

def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "--frame":
        render_frame(float(sys.argv[2])).save(sys.argv[3]); return
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rocket_sulaiman.mp4")
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
         "-t", str(DUR), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out],
        stdin=subprocess.PIPE)
    # stream frames sequentially (same simulation as render_frame)
    global BUF, smoke, burst_state
    BUF[:] = 0; smoke = []; burst_state = {}
    dt = 1 / FPS
    for i in range(int(DUR * FPS)):
        t = i * dt; BUF *= 0.70
        if t < 5.0:
            img = code_scene(t)
        elif t < 5.45:
            img = Image.blend(code_scene(t), scene(t, dt), ease_io((t - 5.0) / 0.45))
        else:
            img = scene(t, dt)
        ff.stdin.write(np.asarray(img, np.uint8).tobytes())
        if i % 300 == 0:
            print(f"{t:.0f}s / {DUR:.0f}s", flush=True)
    ff.stdin.close(); ff.wait()
    print("saved", out)

if __name__ == "__main__":
    main()
