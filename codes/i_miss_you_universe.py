#!/usr/bin/env python3
"""
I Miss You Universe - original Sulaiman Codes animation (pygame).

First the code types itself in a VS Code look, then the screen opens into a
tiny universe: stars fly in and settle into a spiral galaxy, "I miss you"
phrases orbit the glowing core on tilted rings (inner rings turn faster),
and the camera zooms out to reveal the whole galaxy inside a heart
constellation.

Concept inspired by the creative-coding reels of Arpita Tech AI
(github.com/Argupta99/creative-code-reels). This code and animation are an
original recreation - no source was copied.

Run it:
    pip install pygame
    python3 i_miss_you_universe.py              -> play in a window
    python3 i_miss_you_universe.py --export     -> render the MP4 (needs ffmpeg)
    python3 i_miss_you_universe.py --stills     -> save proof still frames
"""
import math
import os
import random
import subprocess
import sys

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
import pygame

W, H, FPS, DUR = 1080, 1920, 24, 28.0
CODE_END = 7.0                     # seconds of VS Code typing
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
random.seed(20261224)

# "I miss you" around the world (Latin script so every word renders cleanly)
PHRASES = [
    "I miss you", "Te extrano", "Tu me manques", "Mi manchi",
    "Ich vermisse dich", "Seni ozledim", "Tum yaad aate ho",
    "Saudades de ti", "Ik mis je", "Jeg savner dig",
    "Saknar dig", "Kaipaan sinua", "Brak mi ciebie",
    "Chybis mi", "Mi-e dor de tine", "Hianyozol",
]

# palette: deep navy space, warm gold core, teal + rose accents (no purple)
BG_TOP, BG_BOT = (5, 8, 24), (10, 16, 38)
GOLD = (255, 201, 107)
ROSE = (255, 122, 158)
TEAL = (94, 234, 212)
WHITE = (245, 247, 255)
STAR_COLS = [WHITE, (255, 226, 170), (168, 240, 228), (255, 183, 205),
             (191, 219, 255)]

# ---------------------------------------------------------------- helpers
def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))

def lerp(a, b, p):
    return a + (b - a) * p

def smooth(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)

def ease_out(p):
    return 1 - (1 - clamp(p)) ** 3

def fade(t, t_in, t_out, edge=0.6):
    """0->1 after t_in, 1->0 before t_out."""
    return clamp(min((t - t_in) / edge, (t_out - t) / edge))

def mix(c1, c2, p):
    return tuple(int(lerp(a, b, p)) for a, b in zip(c1, c2))

# ---------------------------------------------------------------- fonts
_FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/",
              "/usr/share/fonts/truetype/liberation/",
              "C:/Windows/Fonts/", "/Library/Fonts/",
              os.path.expanduser("~/Library/Fonts/")]
_FONT_FILES = {
    "sans": ["DejaVuSans.ttf", "LiberationSans-Regular.ttf", "arial.ttf"],
    "sans_bold": ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf",
                  "arialbd.ttf"],
    "serif_it": ["DejaVuSerif-Italic.ttf", "LiberationSerif-Italic.ttf",
                 "georgiai.ttf"],
    "mono": ["LiberationMono-Regular.ttf", "DejaVuSansMono.ttf", "consola.ttf"],
}
_font_cache = {}

def font(kind, size):
    key = (kind, size)
    if key not in _font_cache:
        path = None
        for d in _FONT_DIRS:
            for name in _FONT_FILES[kind]:
                if os.path.exists(d + name):
                    path = d + name
                    break
            if path:
                break
        _font_cache[key] = (pygame.font.Font(path, size) if path
                            else pygame.font.SysFont(None, size))
    return _font_cache[key]

def text(surf, s, kind, size, col, cx, cy, alpha=255, anchor="center"):
    img = font(kind, size).render(s, True, col)
    if alpha < 255:
        img.set_alpha(int(alpha))
    r = img.get_rect()
    if anchor == "center":
        r.center = (cx, cy)
    elif anchor == "left":
        r.midleft = (cx, cy)
    else:
        r.midright = (cx, cy)
    surf.blit(img, r)
    return r

# ---------------------------------------------------------------- sprites
_glow_cache = {}

def glow(col, radius, strength=90):
    """Soft radial glow sprite (premultiplied for BLEND_ADD), cached."""
    strength = max(4, int(strength / 6) * 6)
    key = (col, radius, strength)
    if key not in _glow_cache:
        d = radius * 2
        s = pygame.Surface((d, d), pygame.SRCALPHA)
        for i in range(radius, 0, -2):
            f = strength / 255 * (1 - i / radius) ** 2
            pygame.draw.circle(
                s, tuple(int(c * f) for c in col) + (255,),
                (radius, radius), i)
        _glow_cache[key] = s
    return _glow_cache[key]

def blit_glow(surf, col, radius, x, y, alpha=255):
    g = glow(col, radius, strength=100 * alpha / 255)
    surf.blit(g, (x - radius, y - radius),
              special_flags=pygame.BLEND_ADD)

_bg = None

def background():
    global _bg
    if _bg is None:
        s = pygame.Surface((W, H))
        for y in range(H):                      # vertical gradient
            pygame.draw.line(s, mix(BG_TOP, BG_BOT, y / H), (0, y), (W, y))
        # nebula washes for depth
        for col, x, y, r in [(TEAL, 180, 420, 420), (ROSE, 920, 640, 380),
                             (GOLD, 540, 900, 520), ((70, 110, 220), 850, 1500, 460),
                             (TEAL, 140, 1620, 360)]:
            s.blit(glow(col, r, strength=22), (x - r, y - r),
                   special_flags=pygame.BLEND_ADD)
        _bg = s
    return _bg

# ---------------------------------------------------------------- universe data
# background starfield: 3 depth layers
BG_STARS = [(random.uniform(0, W), random.uniform(0, H),
             random.choice([1, 1, 2, 2, 3]), random.uniform(0, 6.28),
             random.choice(STAR_COLS), random.uniform(0.3, 1.0))
            for _ in range(420)]

# galaxy particles on 3 spiral arms
GALAXY = []
for i in range(1500):
    arm = i % 3
    r = 24 + 500 * (random.random() ** 0.80)          # denser near core
    ang = arm * 2.094 + r * 0.0062 + random.gauss(0, 0.075)
    GALAXY.append({
        "r": r, "ang": ang,
        "size": random.choice([2, 2, 3, 3, 3, 4, 5]),
        "col": random.choice(STAR_COLS),
        "tw": random.uniform(0, 6.28),
        "sx": random.uniform(-160, W + 160),          # fly-in start
        "sy": random.uniform(-160, H + 160),
        "delay": random.uniform(0, 1.1),
    })

# orbit rings of phrases: (radius x, squash, count, speed, phrase size)
RINGS = [(300, 0.52, 5, 0.30, 38), (395, 0.52, 6, 0.22, 36),
         (458, 0.52, 7, 0.16, 34)]
ORBIT_PHRASES = ["I miss you", "Te extrano", "Mi manchi", "Seni ozledim",
                 "Ik mis je", "Saknar dig", "Tu me manques",
                 "Tum yaad aate ho", "Jeg savner dig", "Kaipaan sinua"]
ORBITERS = []
for ri, (rx, sq, count, speed, size) in enumerate(RINGS):
    for k in range(count):
        ORBITERS.append({"ring": ri, "phase": k / count * 6.283 + ri * 0.7,
                         "phrase": ORBIT_PHRASES[(k + ri * 4) % len(ORBIT_PHRASES)],
                         "size": size})

_phrase_cache = {}

def phrase_img(s, size, col):
    key = (s, size, col)
    if key not in _phrase_cache:
        _phrase_cache[key] = font("sans_bold", size).render(s, True, col)
    return _phrase_cache[key]

# heart constellation points (parametric heart curve)
HEART = []
for i in range(150):
    a = i / 150 * 2 * math.pi
    x = 16 * math.sin(a) ** 3
    y = (13 * math.cos(a) - 5 * math.cos(2 * a)
         - 2 * math.cos(3 * a) - math.cos(4 * a))
    HEART.append((540 + x * 27.5, 905 - y * 27.5))

SHOOTING = [(9.5, 150, 300), (14.0, 880, 240), (20.5, 220, 1450)]
# soft foreground bokeh stars drifting past the camera (depth)
BOKEH = [(random.uniform(0, W), random.uniform(0, H), random.randint(16, 44),
          random.choice(STAR_COLS), random.uniform(4, 14),
          random.uniform(0, 6.28)) for _ in range(26)]

# ---------------------------------------------------------------- VS Code scene
# (segments of (text, colour)) - typed character by character
_KW, _STR, _FN, _VAR, _NUM, _CM = ((197, 134, 192), (206, 145, 120),
                                   (220, 220, 170), (156, 220, 254),
                                   (181, 206, 168), (106, 153, 85))
CODE = [
    [("import", _KW), (" pygame, math", _VAR)],
    [],
    [("phrases", _VAR), (" = [", WHITE), ('"I miss you"', _STR), (",", WHITE)],
    [("    ", WHITE), ('"Te extrano"', _STR), (", ", WHITE),
     ('"Tu me manques"', _STR), (",", WHITE)],
    [("    ", WHITE), ('"Mi manchi"', _STR), (", ", WHITE),
     ('"Tum yaad aate ho"', _STR), ("]", WHITE)],
    [],
    [("galaxy", _VAR), (" = ", WHITE), ("Spiral", _FN), ("(arms=", WHITE),
     ("3", _NUM), (", stars=", WHITE), ("1500", _NUM), (")", WHITE)],
    [("for", _KW), (" ring ", _VAR), ("in", _KW), (" orbit_rings:", WHITE)],
    [("    ring.", WHITE), ("fill", _FN), ("(phrases)  ", WHITE),
     ("# every dot", _CM)],
    [],
    [("heart", _VAR), (" = ", WHITE), ("constellation", _FN),
     ("(galaxy)", WHITE)],
    [("universe.", WHITE), ("assemble", _FN), ("()", WHITE)],
    [("print", _FN), ("(", WHITE), ('"every star says I miss you"', _STR),
     (")", WHITE)],
]
CODE_TOTAL = sum(len(seg[0]) for line in CODE for seg in line)

def draw_code_scene(surf, t):
    surf.blit(background(), (0, 0))
    for x, y, s, tw, col, depth in BG_STARS[::3]:
        a = 90 + 70 * math.sin(t * 2 + tw)
        pygame.draw.circle(surf, mix(BG_BOT, col, clamp(a / 255)),
                           (int(x), int(y)), s)
    # hook (TikTok safe zone: below the top UI, clear of side buttons)
    pill = pygame.Surface((900, 216), pygame.SRCALPHA)
    pygame.draw.rect(pill, (8, 12, 30, 215), pill.get_rect(), border_radius=42)
    pygame.draw.rect(pill, ROSE + (255,), pill.get_rect(), 3, border_radius=42)
    surf.blit(pill, (90, 150))
    text(surf, "I coded 'I miss you'", "sans_bold", 74, WHITE, 540, 222)
    text(surf, "in a universe", "sans_bold", 74, GOLD, 540, 306)

    # editor window
    win = pygame.Rect(60, 430, 960, 1080)
    pygame.draw.rect(surf, (30, 30, 42), win, border_radius=26)
    pygame.draw.rect(surf, (70, 74, 96), win, 2, border_radius=26)
    pygame.draw.rect(surf, (45, 45, 62), (60, 430, 960, 84),
                     border_top_left_radius=26, border_top_right_radius=26)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        pygame.draw.circle(surf, c, (118 + i * 52, 472), 15)
    tab = pygame.Rect(300, 444, 470, 58)
    pygame.draw.rect(surf, (30, 30, 42), tab, border_radius=12)
    text(surf, "i_miss_you_universe.py", "mono", 30, (210, 214, 230), 535, 474)

    # typing: all characters appear over the first ~5.6 s
    shown = int(CODE_TOTAL * clamp(t / 5.6))
    mono = font("mono", 33)
    char_w = mono.size("M")[0]
    y, used, cursor = 580, 0, None
    for ln, line in enumerate(CODE):
        text(surf, str(ln + 1), "mono", 30, (110, 114, 140), 128, y,
             anchor="right")
        x = 165
        for seg, col in line:
            take = clamp(shown - used, 0, len(seg))
            if take:
                img = mono.render(seg[:take], True, col)
                surf.blit(img, (x, y - img.get_height() // 2))
            if used + len(seg) >= shown and cursor is None:
                cursor = (x + take * char_w + 4, y)
            x += len(seg) * char_w
            used += len(seg)
        y += 62
    if cursor and int(t * 2.4) % 2 == 0:               # blinking cursor
        pygame.draw.rect(surf, GOLD, (cursor[0], cursor[1] - 20, 4, 42))

    # terminal strip + run line near the end of the typing
    term = pygame.Rect(60, 1380, 960, 130)
    pygame.draw.rect(surf, (18, 18, 28), term, border_radius=18)
    text(surf, "TERMINAL", "sans_bold", 24, (140, 146, 170), 100, 1412,
         anchor="left")
    if t > 5.7:
        cmd = "> python i_miss_you_universe.py"
        n = int(len(cmd) * clamp((t - 5.7) / 0.8))
        text(surf, cmd[:n], "mono", 32, TEAL, 100, 1466, anchor="left")
    text(surf, "Sulaiman Codes", "sans_bold", 34, (200, 206, 228), 540, 1620)

# ---------------------------------------------------------------- universe scene
def draw_universe(surf, t):
    surf.blit(background(), (0, 0))
    u = t - CODE_END                                    # universe clock
    zoom = lerp(1.0, 0.68, smooth((t - 18.0) / 5.0))   # zoom-out reveal
    cx, cy = 540, lerp(930, 905, smooth((t - 18.0) / 5.0))

    # parallax starfield
    for x, y, s, tw, col, depth in BG_STARS:
        a = (0.35 + 0.65 * depth) * (0.65 + 0.35 * math.sin(t * 2.2 + tw))
        pygame.draw.circle(surf, mix(BG_BOT, col, clamp(a)),
                           (int(x), int(y)), s)
    # shooting stars
    for t0, sx, sy in SHOOTING:
        p = (t - t0) / 0.9
        if 0 <= p <= 1:
            hx, hy = sx + p * 460, sy + p * 210
            for k in range(14):
                f = k / 14
                pygame.draw.circle(
                    surf, mix(BG_BOT, WHITE, (1 - f) * (1 - p) * 0.9),
                    (int(hx - f * 190), int(hy - f * 86)), max(1, 3 - k // 6))

    # core glow (the sun the phrases orbit)
    core_p = ease_out(u / 2.2)
    pulse = 1 + 0.05 * math.sin(t * 2.4)
    blit_glow(surf, GOLD, int(300 * zoom * pulse), cx, cy,
              alpha=int(235 * core_p))
    blit_glow(surf, ROSE, int(170 * zoom * pulse), cx, cy,
              alpha=int(200 * core_p))
    pygame.draw.circle(surf, mix(GOLD, WHITE, 0.55),
                       (cx, cy), max(2, int(42 * zoom * pulse * core_p)))

    # orbit phrases, back half first (depth: sin(angle) < 0 is behind)
    phrase_p = smooth((t - 10.0) / 2.4)
    orb = []
    for o in ORBITERS:
        rx, sq, _c, speed, _s = RINGS[o["ring"]]
        a = o["phase"] + u * speed
        orb.append((math.sin(a), o, a, rx, sq))
    orb.sort(key=lambda v: v[0])

    def draw_phrases(front):
        for depth, o, a, rx, sq in orb:
            if (depth > 0) != front or phrase_p <= 0:
                continue
            x = cx + math.cos(a) * rx * zoom
            y = cy + math.sin(a) * rx * sq * zoom
            scale = zoom * (0.78 + 0.34 * (depth * 0.5 + 0.5))
            col = mix((150, 170, 210), WHITE, depth * 0.5 + 0.5)
            img = phrase_img(o["phrase"], o["size"], col)
            w = max(8, int(img.get_width() * scale))
            h = max(4, int(img.get_height() * scale))
            img = pygame.transform.smoothscale(img, (w, h))
            tang = math.degrees(math.atan2(math.cos(a) * sq, -math.sin(a)))
            rot = -tang
            while rot > 90:
                rot -= 180
            while rot < -90:
                rot += 180
            img = pygame.transform.rotate(img, rot)
            img.set_alpha(int(255 * phrase_p * (0.55 + 0.45 * (depth * 0.5 + 0.5))))
            surf.blit(img, (x - img.get_width() / 2,
                            y - img.get_height() / 2))

    # faint orbit ring lines
    if phrase_p > 0:
        for rx, sq, _c, _sp, _s in RINGS:
            r = pygame.Rect(cx - rx * zoom, cy - rx * sq * zoom,
                            2 * rx * zoom, 2 * rx * sq * zoom)
            ring_s = pygame.Surface((W, H), pygame.SRCALPHA)
            pygame.draw.ellipse(ring_s, (170, 200, 255, int(52 * phrase_p)),
                                r, 2)
            surf.blit(ring_s, (0, 0))

    draw_phrases(front=False)

    # spiral galaxy: stars fly in, then keep slowly turning
    for g in GALAXY:
        p = ease_out((u - g["delay"]) / 3.4)
        if p <= 0:
            continue
        rot = u * 0.16 * (140 / (140 + g["r"]))         # inner turns faster
        a = g["ang"] + rot
        tx = cx + math.cos(a) * g["r"] * zoom
        ty = cy + math.sin(a) * g["r"] * 0.90 * zoom
        x, y = lerp(g["sx"], tx, p), lerp(g["sy"], ty, p)
        tw = 0.7 + 0.3 * math.sin(t * 3 + g["tw"])
        col = mix(BG_BOT, g["col"], clamp(p * tw))
        size = max(1, int(g["size"] * (0.5 + 0.5 * zoom) * (0.6 + 0.4 * p)))
        pygame.draw.circle(surf, col, (int(x), int(y)), size)
        if g["size"] >= 4 and p > 0.9:                  # sparkle crosses
            pygame.draw.line(surf, col, (x - 9, y), (x + 9, y), 1)
            pygame.draw.line(surf, col, (x, y - 9), (x, y + 9), 1)

    draw_phrases(front=True)

    # heart constellation draws itself around the galaxy
    heart_p = smooth((t - 19.0) / 4.6)
    if heart_p > 0:
        pulse_h = 1 + 0.018 * math.sin(t * 2.6) * smooth((t - 23.5) / 1.5)
        pts = [(540 + (x - 540) * pulse_h, 905 + (y - 905) * pulse_h)
               for x, y in HEART]
        n = int(len(pts) * heart_p)
        line_s = pygame.Surface((W, H), pygame.SRCALPHA)
        for i in range(1, n):
            pygame.draw.line(line_s, ROSE + (150,), pts[i - 1], pts[i], 3)
        if heart_p >= 1:
            pygame.draw.line(line_s, ROSE + (150,), pts[-1], pts[0], 3)
        surf.blit(line_s, (0, 0))
        for i in range(n):
            x, y = pts[i]
            tw = 0.75 + 0.25 * math.sin(t * 3.4 + i * 0.7)
            pygame.draw.circle(surf, mix(ROSE, WHITE, 0.45 * tw),
                               (int(x), int(y)), 4)
            if i % 6 == 0:
                blit_glow(surf, ROSE, 34, int(x), int(y), alpha=int(150 * tw))

    for x, y, r, col, drift, ph in BOKEH:
        bx = (x + t * drift) % (W + 120) - 60
        by = y + 18 * math.sin(t * 0.4 + ph)
        blit_glow(surf, col, r, int(bx), int(by),
                  alpha=int(52 + 30 * math.sin(t * 1.3 + ph)))
    a0 = fade(t, 8.0, 18.6, edge=1.0)
    if a0 > 0:
        text(surf, "A  U N I V E R S E  O F  W O R D S", "sans_bold", 34,
             mix(TEAL, WHITE, 0.35), 540, 238, alpha=230 * a0)
    # story lines, then the end card
    a1 = fade(t, 11.2, 15.2)
    if a1 > 0:
        text(surf, "Every star says the same thing...",
             "serif_it", 50, WHITE, 540, 1560, alpha=255 * a1)
    a2 = fade(t, 15.6, 19.4)
    if a2 > 0:
        text(surf, "'I miss you' - in every language",
             "serif_it", 50, mix(GOLD, WHITE, 0.3), 540, 1560, alpha=255 * a2)
    cta = smooth((t - 24.3) / 1.0)
    if cta > 0:
        text(surf, "I miss you", "serif_it", 118, WHITE, 540, 1420,
             alpha=255 * cta)
        pill = pygame.Surface((920, 104), pygame.SRCALPHA)
        pygame.draw.rect(pill, (8, 12, 30, int(225 * cta)),
                         pill.get_rect(), border_radius=52)
        pygame.draw.rect(pill, GOLD + (int(255 * cta),), pill.get_rect(), 3,
                         border_radius=52)
        surf.blit(pill, (80, 1520))
        text(surf, "Get this code from my website - link in bio",
             "sans_bold", 34, GOLD, 540, 1573, alpha=255 * cta)
        text(surf, "Sulaiman Codes", "sans_bold", 36, (205, 212, 235),
             540, 1690, alpha=255 * cta)

def draw_frame(surf, t):
    if t < CODE_END:
        draw_code_scene(surf, t)
    else:
        draw_universe(surf, t)
        flash = clamp(1 - (t - CODE_END) / 0.55)        # run-button flash
        if flash > 0:
            f = pygame.Surface((W, H), pygame.SRCALPHA)
            f.fill((255, 240, 210, int(210 * flash)))
            surf.blit(f, (0, 0))

# ---------------------------------------------------------------- runners
def play():
    pygame.init()
    screen = pygame.display.set_mode((540, 960))
    pygame.display.set_caption("I Miss You Universe - Sulaiman Codes")
    canvas = pygame.Surface((W, H))
    clock, start = pygame.time.Clock(), pygame.time.get_ticks()
    running = True
    while running:
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN
                                         and e.key == pygame.K_ESCAPE):
                running = False
        t = ((pygame.time.get_ticks() - start) / 1000.0) % (DUR + 1.5)
        draw_frame(canvas, min(t, DUR - 0.01))
        screen.blit(pygame.transform.smoothscale(canvas, (540, 960)), (0, 0))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

def export(path):
    pygame.init()
    canvas = pygame.Surface((W, H))
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
           "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
           "-crf", "18", "-preset", "medium", "-c:a", "aac", path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i in range(int(DUR * FPS)):
        draw_frame(canvas, i / FPS)
        proc.stdin.write(pygame.image.tostring(canvas, "RGB"))
    proc.stdin.close()
    proc.wait()
    pygame.quit()
    print("wrote", path)

def stills():
    pygame.init()
    canvas = pygame.Surface((W, H))
    for t in [2.0, 5.0, 6.8, 9.0, 12.5, 17.0, 21.5, 25.8]:
        draw_frame(canvas, t)
        p = os.path.join(OUT_DIR, f"still-{t:04.1f}s.png")
        pygame.image.save(canvas, p)
        print("wrote", p)
    pygame.quit()

if __name__ == "__main__":
    if "--export" in sys.argv:
        export(os.path.join(OUT_DIR, "video-i-miss-you-universe.mp4"))
    elif "--stills" in sys.argv:
        stills()
    else:
        play()
