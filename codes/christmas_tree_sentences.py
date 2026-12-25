"""
Christmas Tree Sentences - Sulaiman Codes
=========================================
A glowing Christmas tree made only of wishes: "Merry Christmas"
written in 26 languages. The sentences fly in from the sides,
settle onto the branches from the bottom up, then the whole tree
slowly rotates with a star, ornaments, twinkling lights and snow.

Original implementation inspired by the "Christmas tree of
sentences" concept by Arpita Tech AI (creative-code-reels).

Run it:
    pip install pygame
    python christmas_tree_sentences.py

Press ESC or close the window to quit. The 28-second timeline
(VS Code typing intro -> tree -> end card) then loops.
"""

import math
import random

import pygame

# ---------------------------------------------------------------- setup
WIDTH, HEIGHT = 540, 960          # window size (9:16, like the video)
FPS = 60
DURATION = 28.0                   # seconds, then it loops

# "Merry Christmas" in 26 languages.
WISHES = [
    "Merry Christmas",        # English
    "Feliz Navidad",          # Spanish
    "Joyeux Noël",            # French
    "Frohe Weihnachten",      # German
    "Buon Natale",            # Italian
    "Feliz Natal",            # Portuguese
    "Vrolijk Kerstfeest",     # Dutch
    "God Jul",                # Swedish / Norwegian
    "Glædelig Jul",           # Danish
    "Hyvää Joulua",           # Finnish
    "Wesołych Świąt",         # Polish
    "Veselé Vánoce",          # Czech
    "Boldog Karácsonyt",      # Hungarian
    "Crăciun Fericit",        # Romanian
    "Mutlu Noeller",          # Turkish
    "Selamat Natal",          # Indonesian
    "Maligayang Pasko",       # Filipino
    "Krismasi Njema",         # Swahili
    "Nadolig Llawen",         # Welsh
    "Nollaig Shona",          # Irish
    "Gleðileg Jól",           # Icelandic
    "Häid Jõule",             # Estonian
    "Priecīgus Ziemassvētkus",  # Latvian
    "Linksmų Kalėdų",         # Lithuanian
    "Sretan Božić",           # Croatian
    "Vesel Božič",            # Slovenian
]

# Palette (design units are for a 1080 x 1920 canvas, scaled to fit).
BG_TOP = (6, 18, 38)
BG_BOTTOM = (3, 32, 30)
TEXT_COLORS = [
    (168, 255, 190),   # mint green
    (255, 226, 140),   # warm gold
    (245, 255, 248),   # soft white
    (140, 255, 205),   # bright green
    (255, 196, 160),   # peach
]
LIGHT_COLORS = [(255, 84, 96), (255, 205, 84), (96, 220, 255),
                (255, 140, 220), (150, 255, 170)]

_font_cache = {}
_text_cache = {}
_glow_cache = {}
_bg_cache = {}


def font(size, bold=False, mono=False):
    key = (size, bold, mono)
    if key not in _font_cache:
        name = "dejavusansmono" if mono else "dejavusans"
        path = pygame.font.match_font(name, bold=bold)
        _font_cache[key] = (pygame.font.Font(path, size) if path
                            else pygame.font.SysFont(None, size, bold=bold))
    return _font_cache[key]


def text_surface(text, size, color, bold=False, mono=False, alpha=255):
    """Cached rendered text; alpha is quantised so the cache stays small."""
    alpha = max(0, min(255, int(alpha) // 16 * 16))
    key = (text, size, color, bold, mono, alpha)
    if key not in _text_cache:
        surf = font(size, bold, mono).render(text, True, color)
        if alpha < 255:
            surf = surf.copy()
            surf.set_alpha(alpha)
        _text_cache[key] = surf
    return _text_cache[key]


def glow_sprite(radius, color):
    radius = max(4, int(radius) // 8 * 8)
    key = (radius, color)
    if key not in _glow_cache:
        size = radius * 2
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        for r in range(radius, 0, -2):
            a = int(52 * (1 - r / radius) ** 2)
            pygame.draw.circle(surf, (*color, a), (radius, radius), r)
        _glow_cache[key] = surf
    return _glow_cache[key]


def background(w, h):
    if (w, h) not in _bg_cache:
        surf = pygame.Surface((w, h))
        for y in range(h):
            f = y / h
            surf.fill(tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * f)
                            for i in range(3)), (0, y, w, 1))
        # soft bokeh dots, fixed seed so every frame matches
        rng = random.Random(7)
        dots = pygame.Surface((w, h), pygame.SRCALPHA)
        for _ in range(70):
            x, y = rng.uniform(0, w), rng.uniform(0, h * 0.85)
            r = rng.uniform(2, 9) * w / 1080
            c = rng.choice([(255, 220, 150), (150, 255, 200), (170, 210, 255)])
            pygame.draw.circle(dots, (*c, rng.randint(18, 60)), (x, y), r)
        surf.blit(dots, (0, 0))
        _bg_cache[(w, h)] = surf
    return _bg_cache[(w, h)]


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


# ------------------------------------------------------------- tree data
ROWS = 13
ROW_COUNTS = [4, 4, 3, 3, 3, 3, 3, 2, 2, 2, 2, 1, 1]   # bottom -> top


def build_phrases():
    """One wish per branch spot, spread around the trunk (angle = depth)."""
    phrases = []
    n = 0
    for row in range(ROWS):
        count = ROW_COUNTS[row]
        for k in range(count):
            phrases.append({
                "text": WISHES[n % len(WISHES)],
                "row": row,
                "angle": (k / count) * math.tau + row * 0.85,
                "color": TEXT_COLORS[n % len(TEXT_COLORS)],
                "side": -1 if n % 2 == 0 else 1,
                "delay": 7.7 + row * 0.34 + k * 0.07,
            })
            n += 1
    return phrases


PHRASES = build_phrases()

_rng = random.Random(42)
SNOW = [(_rng.uniform(0, 1080), _rng.uniform(0, 1920),
         _rng.uniform(28, 85), _rng.uniform(2.2, 5.5),
         _rng.uniform(0, math.tau)) for _ in range(120)]
ORNAMENTS = [(_rng.uniform(0, math.tau), _rng.uniform(0.06, 0.94),
              LIGHT_COLORS[i % len(LIGHT_COLORS)], _rng.uniform(0, math.tau))
             for i in range(38)]
FOLIAGE = [(_rng.uniform(0, math.tau), _rng.random() ** 0.8,
            _rng.uniform(0.15, 1.0)) for _ in range(340)]


def cone(row_f):
    """(y, radius) of the tree cone at height fraction row_f (0=base)."""
    y = 1470 - row_f * 1056
    radius = 435 * (1 - row_f) + 48 * row_f
    return y, radius


# ---------------------------------------------------------------- scenes
CODE_LINES = [
    [("# christmas_tree_sentences.py", (106, 153, 85))],
    [("import", (197, 134, 192)), (" pygame, math", (212, 212, 212))],
    [],
    [("wishes", (156, 220, 254)), (" = [", (212, 212, 212))],
    [("    ", (212, 212, 212)), ('"Merry Christmas",', (206, 145, 120))],
    [("    ", (212, 212, 212)), ('"Feliz Navidad",', (206, 145, 120))],
    [("    ", (212, 212, 212)), ('"Joyeux Noël", ...]  ', (206, 145, 120)),
     ("# 26 langs", (106, 153, 85))],
    [],
    [("tree", (156, 220, 254)), (" = ", (212, 212, 212)),
     ("build_tree", (220, 220, 170)), ("(wishes)", (212, 212, 212))],
    [("for", (197, 134, 192)), (" wish ", (212, 212, 212)),
     ("in", (197, 134, 192)), (" wishes:", (212, 212, 212))],
    [("    wish.", (212, 212, 212)), ("fly_to_branch", (220, 220, 170)),
     ("()", (212, 212, 212))],
    [],
    [("star.", (212, 212, 212)), ("glow", (220, 220, 170)),
     ("(); snow.", (212, 212, 212)), ("fall", (220, 220, 170)),
     ("()", (212, 212, 212))],
    [("tree.", (212, 212, 212)), ("rotate", (220, 220, 170)),
     ("(); ", (212, 212, 212)), ("run", (220, 220, 170)),
     ("()", (212, 212, 212))],
]


def draw_vscode(surf, t, s):
    """First ~7 s: hook text over a VS Code window typing the code."""
    w, h = surf.get_size()
    surf.blit(background(w, h), (0, 0))

    # hook (two lines, inside the phone safe zone)
    hook = ["I coded a Christmas tree", "made of wishes"]
    for i, line in enumerate(hook):
        img = text_surface(line, int(63 * s), (255, 240, 200), bold=True)
        x = (w - img.get_width()) // 2
        y = int((210 + i * 84) * s)
        glow = glow_sprite(150 * s, (255, 190, 80))
        surf.blit(glow, (w // 2 - glow.get_width() // 2,
                         y + img.get_height() // 2 - glow.get_height() // 2))
        surf.blit(img, (x, y))
    sub = text_surface('"Merry Christmas" in 26 languages',
                       int(38 * s), (168, 255, 190), bold=True)
    surf.blit(sub, ((w - sub.get_width()) // 2, int(392 * s)))

    # editor window
    win = pygame.Rect(int(56 * s), int(470 * s), int(968 * s), int(1100 * s))
    pygame.draw.rect(surf, (30, 30, 34), win, border_radius=int(26 * s))
    pygame.draw.rect(surf, (70, 80, 95), win, max(1, int(3 * s)),
                     border_radius=int(26 * s))
    # title bar + traffic dots + tab
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        pygame.draw.circle(surf, c, (win.x + int((52 + i * 52) * s),
                                      win.y + int(46 * s)), int(17 * s))
    tab = pygame.Rect(win.x + int(210 * s), win.y + int(14 * s),
                      int(520 * s), int(64 * s))
    pygame.draw.rect(surf, (45, 45, 52), tab, border_radius=int(14 * s))
    tab_txt = text_surface("christmas_tree_sentences.py", int(31 * s),
                           (220, 225, 235), mono=True)
    surf.blit(tab_txt, (tab.x + int(26 * s), tab.y + int(15 * s)))
    # sidebar
    side = pygame.Rect(win.x, win.y + int(92 * s), int(92 * s),
                       win.height - int(92 * s))
    pygame.draw.rect(surf, (37, 37, 43), side)
    for i in range(5):
        pygame.draw.rect(surf, (110, 125, 145) if i == 0 else (80, 90, 105),
                         (side.x + int(26 * s),
                          side.y + int((36 + i * 86) * s),
                          int(40 * s), int(40 * s)),
                         border_radius=int(10 * s))

    # typing: reveal characters across all lines over ~5.6 s
    total = sum(sum(len(seg) for seg, _ in line) for line in CODE_LINES)
    shown = int(clamp((t - 0.5) / 5.6, 0, 1) * total)
    x0, y0, lh = win.x + int(150 * s), win.y + int(132 * s), int(61 * s)
    used = 0
    cursor = None
    for li, line in enumerate(CODE_LINES):
        num = text_surface(str(li + 1), int(30 * s), (110, 120, 135), mono=True)
        surf.blit(num, (win.x + int(112 * s) - num.get_width(),
                        y0 + li * lh))
        x = x0
        for seg, color in line:
            take = clamp(shown - used, 0, len(seg))
            if take:
                img = text_surface(seg[:take], int(32 * s), color, mono=True)
                surf.blit(img, (x, y0 + li * lh))
                x += img.get_width()
                cursor = (x, y0 + li * lh)
            used += len(seg)
    if cursor and int(t * 2) % 2 == 0 and t < 6.4:
        pygame.draw.rect(surf, (255, 226, 140),
                         (cursor[0] + int(4 * s), cursor[1] + int(4 * s),
                          int(5 * s), int(40 * s)))

    # terminal strip once typing finishes
    if t > 6.15:
        term = pygame.Rect(win.x + int(30 * s), win.bottom - int(118 * s),
                           win.width - int(60 * s), int(88 * s))
        pygame.draw.rect(surf, (18, 26, 22), term, border_radius=int(16 * s))
        msg = text_surface("> python christmas_tree_sentences.py",
                           int(33 * s), (140, 255, 170), mono=True)
        surf.blit(msg, (term.x + int(28 * s), term.y + int(24 * s)))


def draw_star(surf, cx, cy, r, t, s):
    pulse = 1 + 0.10 * math.sin(t * 3.2)
    glow = glow_sprite(r * 3.4 * pulse, (255, 205, 84))
    surf.blit(glow, (cx - glow.get_width() // 2, cy - glow.get_height() // 2))
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = r * pulse if i % 2 == 0 else r * 0.45 * pulse
        pts.append((cx + math.cos(ang) * rad, cy + math.sin(ang) * rad))
    pygame.draw.polygon(surf, (255, 214, 92), pts)
    pygame.draw.polygon(surf, (255, 244, 190), pts, max(1, int(3 * s)))


def draw_tree(surf, t, s):
    """From ~7 s: wishes fly in, form the tree, rotate, CTA at the end."""
    w, h = surf.get_size()
    surf.blit(background(w, h), (0, 0))
    cx = w / 2
    # tree drifts up a little when the end card arrives
    lift = ease_out((t - 23.8) / 0.9) * 52 * s
    rot = max(0.0, t - 8.2) * 0.34            # slow rotation (radians)

    # title
    a = clamp((t - 14.6) / 1.0, 0, 1)
    if a > 0:
        img = text_surface("Merry Christmas in 26 languages",
                           int(47 * s), (255, 240, 200), bold=True,
                           alpha=255 * a)
        surf.blit(img, ((w - img.get_width()) // 2, int(182 * s)))

    # translucent foliage cone (three tiers) behind the words
    cone_surf = pygame.Surface((w, h), pygame.SRCALPHA)
    for tier in range(3):
        f0, f1 = tier / 3.4, tier / 3.4 + 0.42
        y0, r0 = cone(f0)
        y1, r1 = cone(min(f1, 1.0))
        pygame.draw.polygon(
            cone_surf, (16, 92, 58, 54),
            [(cx - r0 * s, (y0) * s - lift), (cx + r0 * s, y0 * s - lift),
             (cx, (y1 - 90) * s - lift)])
    surf.blit(cone_surf, (0, 0))

    # trunk + ground glow
    pygame.draw.rect(surf, (96, 58, 34),
                     (cx - 34 * s, 1452 * s - lift, 68 * s, 150 * s),
                     border_radius=int(12 * s))
    glow = glow_sprite(430 * s, (60, 200, 130))
    surf.blit(glow, (cx - glow.get_width() // 2,
                     1620 * s - lift - glow.get_height() // 2))

    # gifts at the base
    for gx, gw, gh, body, ribbon in [
            (cx - 330 * s, 150, 110, (196, 44, 62), (255, 214, 92)),
            (cx + 185 * s, 170, 128, (36, 110, 170), (255, 240, 200)),
            (cx - 78 * s, 130, 92, (128, 62, 170), (255, 170, 210))]:
        gy = 1646 * s - lift - gh * s
        pygame.draw.rect(surf, body, (gx, gy, gw * s, gh * s),
                         border_radius=int(12 * s))
        pygame.draw.rect(surf, ribbon, (gx + gw * s / 2 - 11 * s, gy,
                                        22 * s, gh * s))
        pygame.draw.rect(surf, ribbon, (gx, gy, gw * s, 20 * s))

    # foliage needles inside the cone, appearing bottom-up with the words
    for ang0, f, spread in FOLIAGE:
        if t < 7.7 + f * 4.1:
            continue
        y, radius = cone(f)
        ang = ang0 + rot
        depth = (math.sin(ang) + 1) / 2
        x = cx + math.cos(ang) * radius * spread * s
        shade = int(70 + 110 * depth)
        pygame.draw.circle(surf, (18, shade, 62),
                           (x, y * s - lift + (spread - 0.5) * 34 * s),
                           max(1.5, (3.2 + 3.4 * depth) * s))

    # ---- the wish sentences (sorted back-to-front for depth)
    placed = []
    for p in PHRASES:
        row_f = p["row"] / (ROWS - 1)
        y, radius = cone(row_f)
        ang = p["angle"] + rot
        depth = (math.sin(ang) + 1) / 2       # 0 = back, 1 = front
        tx = cx + math.cos(ang) * radius * 0.76 * s
        ty = y * s - lift + math.sin(t * 1.6 + p["angle"] * 3) * 5 * s
        fly = ease_out((t - p["delay"]) / 1.7)
        if fly <= 0:
            continue
        sx = cx + p["side"] * (w * 0.72)
        sy = ty - 260 * s
        x = sx + (tx - sx) * fly
        ypos = sy + (ty - sy) * fly - math.sin(fly * math.pi) * 90 * s
        placed.append((depth, p, x, ypos, fly, row_f))
    placed.sort(key=lambda item: item[0])

    for depth, p, x, ypos, fly, row_f in placed:
        base = 43 - row_f * 13                # smaller near the top
        size = max(15, int(base * (0.62 + 0.46 * depth) * s))
        alpha = int((34 + 221 * depth) * clamp(fly * 1.6, 0, 1))
        img = text_surface(p["text"], size, p["color"], bold=True,
                           alpha=alpha)
        # keep the whole word on screen at the sides of the tree
        x = clamp(x, img.get_width() / 2 + 14 * s,
                  w - img.get_width() / 2 - 14 * s)
        if depth > 0.72 and fly >= 1:         # glow behind front words
            g = glow_sprite(img.get_width() * 0.42, (70, 220, 140))
            surf.blit(g, (x - g.get_width() // 2,
                          ypos - g.get_height() // 2))
        surf.blit(img, (x - img.get_width() / 2, ypos - img.get_height() / 2))

    # garland of twinkling lights spiralling up the cone
    if t > 12.6:
        fade = clamp((t - 12.6) / 1.2, 0, 1)
        for i in range(64):
            f = i / 63
            y, radius = cone(f)
            ang = f * math.tau * 3.2 + rot
            depth = (math.sin(ang) + 1) / 2
            if depth < 0.25:
                continue
            x = cx + math.cos(ang) * (radius + 14) * s
            tw = 0.55 + 0.45 * math.sin(t * 5 + i * 1.7)
            col = LIGHT_COLORS[i % len(LIGHT_COLORS)]
            r = (5 + 3.5 * tw) * s * (0.6 + 0.5 * depth)
            g = glow_sprite(r * 3.2, col)
            g = g.copy(); g.set_alpha(int(200 * fade * tw))
            surf.blit(g, (x - g.get_width() // 2,
                          y * s - lift - g.get_height() // 2))
            pygame.draw.circle(surf, col, (x, y * s - lift), max(2, r))

    # ornaments
    if t > 13.4:
        fade = clamp((t - 13.4) / 1.2, 0, 1)
        for ang0, f, col, phase in ORNAMENTS:
            y, radius = cone(f)
            ang = ang0 + rot
            depth = (math.sin(ang) + 1) / 2
            if depth < 0.3:
                continue
            x = cx + math.cos(ang) * radius * 0.88 * s
            r = (10 + 3 * math.sin(t * 2.4 + phase)) * s * (0.65 + 0.45 * depth)
            ball = pygame.Surface((int(r * 2 + 4), int(r * 2 + 4)),
                                  pygame.SRCALPHA)
            pygame.draw.circle(ball, (*col, int(255 * fade)),
                               (r + 2, r + 2), r)
            pygame.draw.circle(ball, (255, 255, 255, int(190 * fade)),
                               (r * 0.68, r * 0.62), max(2, r * 0.28))
            surf.blit(ball, (x - r - 2, y * s - lift - r - 2))

    # star on top (pops in once the tree is formed)
    pop = ease_out((t - 14.2) / 0.8)
    if pop > 0:
        draw_star(surf, cx, 358 * s - lift, 64 * s * pop, t, s)

    # snow over everything
    for x0, y0, speed, r, phase in SNOW:
        y = (y0 + max(0.0, t - 7.0) * speed) % 1980 - 30
        x = x0 + math.sin(t * 0.9 + phase) * 26
        pygame.draw.circle(surf, (240, 248, 255),
                           (x * s, y * s), max(1.5, r * s))

    # end card / call to action
    a = ease_out((t - 23.9) / 0.8)
    if a > 0:
        card = pygame.Rect(int(70 * s), int(1624 * s), int(940 * s),
                           int(204 * s))
        panel = pygame.Surface(card.size, pygame.SRCALPHA)
        pygame.draw.rect(panel, (8, 26, 30, int(232 * a)), panel.get_rect(),
                         border_radius=int(36 * s))
        pygame.draw.rect(panel, (255, 214, 92, int(255 * a)),
                         panel.get_rect(), max(1, int(4 * s)),
                         border_radius=int(36 * s))
        surf.blit(panel, card.topleft)
        line1 = text_surface("Get this code from my website",
                             int(46 * s), (255, 255, 255), bold=True,
                             alpha=255 * a)
        line2 = text_surface("link in bio", int(54 * s), (255, 214, 92),
                             bold=True, alpha=255 * a)
        surf.blit(line1, ((w - line1.get_width()) // 2,
                          card.y + int(34 * s)))
        surf.blit(line2, ((w - line2.get_width()) // 2,
                          card.y + int(104 * s)))


def draw_frame(surf, t):
    """Draw one frame of the 28 s timeline at time t (seconds)."""
    s = surf.get_width() / 1080.0
    if t < 7.0:
        draw_vscode(surf, t, s)
        if t > 6.55:                      # warm flash into the tree scene
            flash = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            flash.fill((255, 240, 200, int(255 * (t - 6.55) / 0.45)))
            surf.blit(flash, (0, 0))
    else:
        draw_tree(surf, t, s)
        if t < 7.45:                      # ...and fade back out of it
            flash = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
            flash.fill((255, 240, 200, int(255 * (1 - (t - 7.0) / 0.45))))
            surf.blit(flash, (0, 0))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Christmas Tree Sentences - Sulaiman Codes")
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
        t = ((pygame.time.get_ticks() - start) / 1000.0) % DURATION
        draw_frame(screen, t)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
