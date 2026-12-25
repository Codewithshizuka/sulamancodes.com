"""
Sorry Teddy - Sulaiman Codes
============================
A teddy knitted from floating "sorry" words, holding a heart,
waving and bowing to say: I'm sorry, please forgive me?

Run:
    pip install pygame
    python sorry_teddy.py

Keys:  R = replay   S = save screenshot   Esc = quit

Inspired by the 'Sorry Teddy' concept by Arpita Tech AI
(github.com/Argupta99/creative-code-reels) - recreated from
scratch with original code, art and warm palette.
"""
import math
import os
import random
import sys

import pygame

W, H = 1080, 1920          # vertical 9:16 canvas
FPS = 30
DURATION = 28.0            # seconds, then it loops

# ---- warm palette (peach / cream / rose / cocoa) ----
CREAM = (255, 243, 226)
PEACH = (255, 214, 178)
ROSE = (232, 93, 117)
ROSE_D = (199, 62, 88)
PINK = (255, 182, 193)
FUR = (196, 138, 92)
FUR_D = (164, 106, 66)
FUR_L = (232, 190, 150)
MUZZLE = (250, 226, 196)
COCOA = (74, 44, 34)
WHITE = (255, 255, 255)

SORRY_PHRASES = ["I'm sorry", "Maaf kar do", "Perdon", "Pardon",
                 "Scusa", "Desculpa", "Gomen ne", "Mianhae"]

random.seed(7)
# particles that fly in and "knit" the teddy together
KNIT = []
for _ in range(150):
    ang = random.uniform(0, math.tau)
    rad = random.uniform(120, 430)
    KNIT.append({
        "sx": random.uniform(-80, W + 80), "sy": random.uniform(-80, H + 80),
        "tx": W / 2 + math.cos(ang) * rad * 0.82,
        "ty": 980 + math.sin(ang) * rad * 1.05,
        "word": random.choice(["sorry", "maaf", "perdon", "pardon"]),
        "delay": random.uniform(0, 0.55), "size": random.choice([26, 30, 34]),
    })
SPARKS = [{"x": random.uniform(40, W - 40), "y": random.uniform(120, H - 200),
           "r": random.uniform(3, 9), "ph": random.uniform(0, math.tau),
           "sp": random.uniform(14, 42)} for _ in range(70)]

_fonts = {}


def font(size, mono=False):
    key = (size, mono)
    if key not in _fonts:
        here = os.path.dirname(os.path.abspath(__file__))
        cal = os.path.join(here, "Calistoga-Regular.ttf")
        if not mono and os.path.exists(cal):
            _fonts[key] = pygame.font.Font(cal, size)
        elif mono:
            _fonts[key] = pygame.font.SysFont("consolas,dejavusansmono,monospace", size)
        else:
            _fonts[key] = pygame.font.SysFont("arial,helvetica,sans-serif", size, bold=True)
    return _fonts[key]


def clamp(v, a=0.0, b=1.0):
    return max(a, min(b, v))


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_back(t):
    t = clamp(t)
    return 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2


def lerp(a, b, t):
    return a + (b - a) * t


def text(surf, s, size, color, cx, cy, mono=False, alpha=255, anchor="center"):
    img = font(size, mono).render(s, True, color)
    if alpha < 255:
        img.set_alpha(alpha)
    r = img.get_rect()
    if anchor == "center":
        r.center = (cx, cy)
    elif anchor == "midleft":
        r.midleft = (cx, cy)
    surf.blit(img, r)
    return r


def heart_points(cx, cy, s):
    pts = []
    for i in range(48):
        a = i / 48 * math.tau
        x = 16 * math.sin(a) ** 3
        y = 13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)
        pts.append((cx + x * s, cy - y * s))
    return pts


def draw_heart(surf, cx, cy, s, color, alpha=255):
    layer = pygame.Surface((int(s * 40), int(s * 40)), pygame.SRCALPHA)
    pygame.draw.polygon(layer, color + (alpha,),
                        heart_points(s * 20, s * 19, s))
    # glossy highlight
    pygame.draw.ellipse(layer, (255, 255, 255, int(alpha * 0.45)),
                        (s * 9, s * 7, s * 8, s * 5))
    surf.blit(layer, (cx - s * 20, cy - s * 20))


def gradient_bg(top, bottom):
    bg = pygame.Surface((W, H))
    for y in range(H):
        t = y / H
        bg.fill(tuple(int(lerp(top[i], bottom[i], t)) for i in range(3)), (0, y, W, 1))
    return bg


_BG = None
_EDITOR_BG = None


def bg():
    global _BG
    if _BG is None:
        _BG = gradient_bg((255, 238, 219), (255, 201, 184))
        glow = pygame.Surface((W, H), pygame.SRCALPHA)
        for r, a in [(620, 26), (470, 34), (330, 42)]:
            pygame.draw.circle(glow, (255, 255, 255, a), (W // 2, 900), r)
        for cx, cy, r in [(120, 300, 150), (980, 520, 190), (90, 1500, 210), (1010, 1620, 160)]:
            pygame.draw.circle(glow, (255, 170, 170, 34), (cx, cy), r)
        _BG.blit(glow, (0, 0))
    return _BG


# ---------------------------------------------------------------- VS Code --
CODE_LINES = [
    [("import", (197, 134, 192)), (" pygame", (212, 212, 212))],
    [("teddy", (156, 220, 254)), (" = ", (212, 212, 212)), ("Teddy", (78, 201, 176)),
     ("(fur=", (212, 212, 212)), ('"soft"', (206, 145, 120)), (")", (212, 212, 212))],
    [("heart", (156, 220, 254)), (" = ", (212, 212, 212)), ("Heart", (78, 201, 176)),
     ("(color=", (212, 212, 212)), ('"rose"', (206, 145, 120)), (")", (212, 212, 212))],
    [("teddy", (156, 220, 254)), (".hold(heart)", (220, 220, 170))],
    [("for", (197, 134, 192)), (" word ", (212, 212, 212)), ("in", (197, 134, 192)),
     (" sorrys:", (212, 212, 212))],
    [("    teddy.knit(word)", (220, 220, 170))],
    [("teddy", (156, 220, 254)), (".wave()", (220, 220, 170))],
    [("teddy", (156, 220, 254)), (".bow()", (220, 220, 170))],
    [("print", (220, 220, 170)), ("(", (212, 212, 212)),
     ('"I\'m sorry, forgive me?"', (206, 145, 120)), (")", (212, 212, 212))],
]
TOTAL_CHARS = sum(len(s) for line in CODE_LINES for s, _ in line)


def draw_editor(surf, t):
    surf.blit(gradient_bg((43, 32, 48), (24, 18, 34)), (0, 0))
    for sp in SPARKS[:36]:
        a = int(70 + 60 * math.sin(t * 2 + sp["ph"]))
        pygame.draw.circle(surf, (255, 190, 170), (sp["x"], sp["y"]), sp["r"] * 0.6)
    # hook, word by word pop (top safe zone)
    words = [("I", WHITE), ("coded", (255, 205, 120)), ("a", WHITE),
             ("teddy", PINK), ("to", WHITE), ("say", WHITE), ("sorry", (255, 205, 120))]
    x, y = 84, 150
    for i, (w, c) in enumerate(words):
        if t < 0.25 + i * 0.28:
            break
        if i == 4:
            x, y = 84, 262
        img = font(96).render(w, True, c)
        pop = ease_back(clamp((t - 0.25 - i * 0.28) / 0.3))
        img = pygame.transform.smoothscale(
            img, (max(2, int(img.get_width() * pop)), max(2, int(img.get_height() * pop))))
        surf.blit(img, (x, y - img.get_height() // 2))
        x += font(96).size(w)[0] + 26
    draw_heart(surf, 930, 250, 2.6 + 0.25 * math.sin(t * 5), ROSE)

    # editor card
    card = pygame.Rect(56, 400, 968, 1180)
    shadow = pygame.Surface((W, H), pygame.SRCALPHA)
    pygame.draw.rect(shadow, (0, 0, 0, 110), card.move(0, 18), border_radius=34)
    surf.blit(shadow, (0, 0))
    pygame.draw.rect(surf, (30, 30, 38), card, border_radius=34)
    pygame.draw.rect(surf, (70, 66, 92), card, 3, border_radius=34)
    # title bar
    pygame.draw.rect(surf, (45, 45, 58), (56, 400, 968, 92),
                     border_top_left_radius=34, border_top_right_radius=34)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        pygame.draw.circle(surf, c, (112 + i * 52, 446), 17)
    pygame.draw.rect(surf, (30, 30, 38), (300, 414, 360, 64), border_radius=14)
    text(surf, "sorry_teddy.py", 36, (220, 220, 230), 480, 446, mono=True)
    # sidebar
    pygame.draw.rect(surf, (37, 37, 48), (56, 492, 92, 1088),
                     border_bottom_left_radius=34)
    for i in range(5):
        c = (255, 205, 120) if i == 0 else (130, 130, 150)
        pygame.draw.rect(surf, c, (84, 540 + i * 104, 36, 36), border_radius=9)
    # typed code
    shown = int(clamp((t - 0.7) / 5.0) * TOTAL_CHARS)
    cy, count, cursor = 580, 0, None
    for ln, line in enumerate(CODE_LINES):
        text(surf, str(ln + 1), 34, (110, 110, 135), 196, cy, mono=True)
        x = 250
        for seg, col in line:
            take = clamp(shown - count, 0, len(seg))
            if take > 0:
                img = font(40, mono=True).render(seg[:int(take)], True, col)
                surf.blit(img, (x, cy - img.get_height() // 2))
                x += font(40, mono=True).size(seg[:int(take)])[0]
            count += len(seg)
            if count >= shown and cursor is None:
                cursor = (x, cy)
        cy += 78
    if cursor and int(t * 2.4) % 2 == 0:
        pygame.draw.rect(surf, (255, 205, 120), (cursor[0] + 6, cursor[1] - 26, 5, 52))
    # terminal + run
    pygame.draw.rect(surf, (22, 22, 30), (170, 1330, 820, 210), border_radius=20)
    text(surf, "TERMINAL", 28, (140, 140, 165), 205, 1372, mono=True, anchor="midleft")
    if t > 5.9:
        text(surf, "> python sorry_teddy.py", 36, (140, 230, 160), 205, 1432,
             mono=True, anchor="midleft")
    if t > 6.45:
        text(surf, "knitting your teddy...", 36, (255, 205, 120), 205, 1492,
             mono=True, anchor="midleft")
    run_pulse = 1 + 0.06 * math.sin(t * 6) if t > 5.7 else 1
    rw, rh = int(250 * run_pulse), int(86 * run_pulse)
    pygame.draw.rect(surf, ROSE, (W // 2 - rw // 2, 1636 - rh // 2, rw, rh), border_radius=43)
    text(surf, "RUN  >", 44, WHITE, W // 2, 1638)
    text(surf, "wait for the teddy...", 44, (255, 225, 205), W // 2, 1785)


# ------------------------------------------------------------------ teddy --
def ellipse(surf, color, cx, cy, w, h, alpha=255):
    layer = pygame.Surface((int(w), int(h)), pygame.SRCALPHA)
    pygame.draw.ellipse(layer, color + (alpha,), (0, 0, w, h))
    surf.blit(layer, (cx - w / 2, cy - h / 2))


def draw_teddy(surf, t, scale, bow, wave):
    """Teddy centred ~(540, 980). bow/wave are 0..1 amounts."""
    bob = math.sin(t * 2.2) * 10
    cx = W / 2
    cy = 980 + bob + bow * 46
    s = scale
    # floor shadow
    ellipse(surf, (190, 110, 90), cx, cy + 648 * s, 640 * s, 92 * s, 90)
    # feet + pads
    for side in (-1, 1):
        ellipse(surf, FUR, cx + side * 238 * s, cy + 568 * s, 300 * s, 196 * s)
        ellipse(surf, MUZZLE, cx + side * 238 * s, cy + 578 * s, 168 * s, 112 * s)
        for toe in (-52, 0, 52):
            ellipse(surf, PINK, cx + side * 238 * s + toe * s,
                    cy + 526 * s, 40 * s, 34 * s)
    # body + belly
    ellipse(surf, FUR_D, cx, cy + 330 * s, 620 * s, 640 * s)
    ellipse(surf, FUR, cx, cy + 310 * s, 596 * s, 620 * s)
    ellipse(surf, MUZZLE, cx, cy + 392 * s, 372 * s, 430 * s)
    # left arm (holds heart) / right arm (waves)
    ellipse(surf, FUR, cx - 318 * s, cy + 300 * s, 190 * s, 360 * s)
    arm = pygame.Surface((220, 420), pygame.SRCALPHA)
    pygame.draw.ellipse(arm, FUR + (255,), (20, 60, 180, 350))
    pygame.draw.ellipse(arm, MUZZLE + (255,), (62, 66, 96, 96))
    ang = lerp(-132, -42 - 24 * math.sin(t * 9), wave)
    arm = pygame.transform.rotate(arm, ang)
    arm = pygame.transform.smoothscale(
        arm, (int(arm.get_width() * s), int(arm.get_height() * s)))
    arm_cy = lerp(cy + 340 * s, cy + 150 * s, wave)
    surf.blit(arm, (cx + 330 * s - arm.get_width() / 2,
                    arm_cy - arm.get_height() / 2))
    # head group (bows down)
    hy = cy - 150 * s + bow * 64 * s
    tilt = bow * 7
    head = pygame.Surface((900, 780), pygame.SRCALPHA)
    hx, hyy = 450, 400
    for side in (-1, 1):  # ears
        pygame.draw.circle(head, FUR_D, (hx + side * 268, hyy - 238), 138)
        pygame.draw.circle(head, FUR, (hx + side * 268, hyy - 238), 124)
        pygame.draw.circle(head, PINK, (hx + side * 268, hyy - 238), 72)
        pygame.draw.circle(head, (255, 205, 214), (hx + side * 268, hyy - 238), 46)
    pygame.draw.ellipse(head, FUR_D, (hx - 322, hyy - 292, 644, 584))
    pygame.draw.ellipse(head, FUR, (hx - 310, hyy - 300, 620, 568))
    light = pygame.Surface((620, 360), pygame.SRCALPHA)
    pygame.draw.ellipse(light, FUR_L + (36,), (0, 0, 620, 300))
    head.blit(light, (hx - 310, hyy - 300))  # soft light
    # bow on ear
    bx, by = hx + 322, hyy - 352
    for side in (-1, 1):
        pygame.draw.polygon(head, ROSE, [(bx, by), (bx + side * 108, by - 64),
                                         (bx + side * 108, by + 64)])
    pygame.draw.circle(head, ROSE_D, (bx, by), 30)
    # muzzle, nose, mouth
    pygame.draw.ellipse(head, MUZZLE, (hx - 168, hyy + 52, 336, 224))
    pygame.draw.ellipse(head, COCOA, (hx - 58, hyy + 84, 116, 76))
    pygame.draw.ellipse(head, (255, 255, 255), (hx - 34, hyy + 94, 38, 20))
    pygame.draw.arc(head, COCOA, (hx - 86, hyy + 118, 86, 84), math.pi * 1.05, math.pi * 1.95, 9)
    pygame.draw.arc(head, COCOA, (hx, hyy + 118, 86, 84), math.pi * 1.05, math.pi * 1.95, 9)
    # eyes (close softly while bowing)
    for side in (-1, 1):
        ex = hx + side * 148
        if bow > 0.55:
            pygame.draw.arc(head, COCOA, (ex - 44, hyy - 58, 88, 64),
                            math.pi * 1.08, math.pi * 1.92, 11)
        else:
            pygame.draw.ellipse(head, COCOA, (ex - 40, hyy - 96, 80, 104))
            pygame.draw.circle(head, WHITE, (ex - 14, hyy - 66), 17)
            pygame.draw.circle(head, WHITE, (ex + 14, hyy - 30), 9)
        pygame.draw.ellipse(head, (255, 150, 160, 150),
                            (hx + side * 238 - 62, hyy + 66, 124, 66))  # blush
    # stitch line on forehead
    for i in range(5):
        x0 = hx - 70 + i * 36
        pygame.draw.line(head, FUR_D, (x0, hyy - 252), (x0 + 20, hyy - 252), 7)
    head = pygame.transform.rotate(head, tilt)
    head = pygame.transform.smoothscale(
        head, (int(head.get_width() * s), int(head.get_height() * s)))
    surf.blit(head, (cx - head.get_width() / 2, hy - head.get_height() / 2))
    # neck bowtie
    for side in (-1, 1):
        pygame.draw.polygon(surf, ROSE, [(cx, cy + 158 * s),
                            (cx + side * 92 * s, cy + 112 * s),
                            (cx + side * 92 * s, cy + 204 * s)])
    pygame.draw.circle(surf, ROSE_D, (cx, cy + 158 * s), int(27 * s))
    # belly stitching
    for i in range(28):
        a = i / 28 * math.tau
        if i % 2 == 0:
            pygame.draw.circle(surf, FUR_D,
                               (cx + math.cos(a) * 168 * s, cy + 392 * s + math.sin(a) * 196 * s),
                               max(2, int(4 * s)))
    # heart held in front, pulsing
    pulse = 1 + 0.09 * math.sin(t * 5.2)
    draw_heart(surf, cx - 36 * s, cy + 336 * s, 7.6 * s * pulse, ROSE)
    ellipse(surf, FUR, cx - 196 * s, cy + 398 * s, 132 * s, 132 * s)  # paw over heart


def draw_phrases(surf, t, start):
    spots = [(196, 560), (884, 520), (168, 900), (912, 880),
             (212, 1240), (880, 1220), (540, 392), (198, 1542)]
    for i, phrase in enumerate(SORRY_PHRASES):
        appear = start + i * 0.55
        if t < appear:
            continue
        pop = ease_back(clamp((t - appear) / 0.45))
        float_y = math.sin(t * 1.8 + i * 1.3) * 14
        img = font(46).render(phrase, True, COCOA)
        pw, ph = img.get_width() + 56, 84
        pill = pygame.Surface((pw, ph), pygame.SRCALPHA)
        pygame.draw.rect(pill, (255, 255, 255, 225), (0, 0, pw, ph), border_radius=42)
        pygame.draw.rect(pill, ROSE + (255,), (0, 0, pw, ph), 4, border_radius=42)
        pill.blit(img, ((pw - img.get_width()) // 2, (ph - img.get_height()) // 2))
        pill = pygame.transform.smoothscale(
            pill, (max(2, int(pw * pop)), max(2, int(ph * pop))))
        cx, cy = spots[i]
        surf.blit(pill, (cx - pill.get_width() / 2, cy + float_y - pill.get_height() / 2))


def draw_teddy_scene(surf, t):
    surf.blit(bg(), (0, 0))
    for sp in SPARKS:
        y = (sp["y"] - t * sp["sp"]) % H
        a = 0.5 + 0.5 * math.sin(t * 3 + sp["ph"])
        if int(sp["ph"] * 10) % 3 == 0:
            draw_heart(surf, sp["x"], y, sp["r"] / 4.2, PINK, int(90 + 110 * a))
        else:
            pygame.draw.circle(surf, (255, 190, 120), (sp["x"], y), sp["r"] * (0.6 + a * 0.6))
    local = t - 7.0
    # knitting words fly in (7.0 - 10.6s)
    if local < 3.8:
        for p in KNIT:
            k = clamp((local - p["delay"] * 1.6) / 2.2)
            if k <= 0:
                continue
            e = ease_out(k)
            x = lerp(p["sx"], p["tx"], e) + math.sin(local * 4 + p["delay"] * 9) * 22 * (1 - e)
            y = lerp(p["sy"], p["ty"], e)
            alpha = int(255 * clamp(k * 3) * clamp((3.8 - local) / 0.7))
            text(surf, p["word"], p["size"], ROSE_D, x, y, alpha=alpha)
    scale = 0.55 + 0.45 * ease_back(clamp((local - 1.7) / 1.5))
    wave = clamp((t - 12.2) / 0.6) * clamp((18.4 - t) / 0.6)
    bow = clamp((t - 18.8) / 0.9) * clamp((22.6 - t) / 0.9)
    bow = bow * bow * (3 - 2 * bow)
    if local > 1.2:
        draw_teddy(surf, t, scale, bow, wave)
    # headline
    if t > 10.4:
        pop = ease_back(clamp((t - 10.4) / 0.6))
        img = font(128).render("I'm sorry", True, COCOA)
        img = pygame.transform.smoothscale(
            img, (int(img.get_width() * pop), int(img.get_height() * pop)))
        surf.blit(img, (W // 2 - img.get_width() // 2, 196 - img.get_height() // 2))
        draw_heart(surf, 168, 196, 2.4 + 0.3 * math.sin(t * 5), ROSE)
        draw_heart(surf, 912, 196, 2.4 + 0.3 * math.cos(t * 5), ROSE)
    if 18.6 < t < 24.6:
        text(surf, "please forgive me?", 66, ROSE_D, W // 2, 322)
    draw_phrases(surf, t, 11.2)
    # heart burst on the hug
    if 22.4 < t < 25.2:
        for i in range(26):
            a = i / 26 * math.tau
            d = (t - 22.4) * 300
            draw_heart(surf, W / 2 + math.cos(a) * d, 1180 + math.sin(a) * d * 0.8,
                       1.6, ROSE if i % 2 else PINK,
                       int(255 * clamp((25.2 - t) / 1.2)))
    # CTA card
    if t > 24.7:
        slide = ease_out(clamp((t - 24.7) / 0.7))
        card_y = int(lerp(H + 40, 1408, slide))
        card = pygame.Rect(90, card_y, 900, 356)
        sh = pygame.Surface((W, H), pygame.SRCALPHA)
        pygame.draw.rect(sh, (120, 50, 60, 90), card.move(0, 14), border_radius=44)
        surf.blit(sh, (0, 0))
        pygame.draw.rect(surf, WHITE, card, border_radius=44)
        pygame.draw.rect(surf, ROSE, card, 5, border_radius=44)
        text(surf, "Get this code FREE", 76, COCOA, W // 2, card_y + 84)
        pygame.draw.rect(surf, ROSE, (W // 2 - 330, card_y + 150, 660, 92), border_radius=46)
        text(surf, "Website link in bio", 54, WHITE, W // 2, card_y + 197)
        text(surf, "Watch the tutorial + subscribe", 42, (140, 100, 90),
             W // 2, card_y + 296)


def draw_frame(surf, t):
    t = t % DURATION
    if t < 7.0:
        draw_editor(surf, t)
    else:
        draw_teddy_scene(surf, t)
    if 6.8 < t < 7.5:  # soft flash into the teddy scene
        a = int(255 * (1 - abs(t - 7.15) / 0.35))
        flash = pygame.Surface((W, H), pygame.SRCALPHA)
        flash.fill((255, 246, 235, max(0, a)))
        surf.blit(flash, (0, 0))


def main():
    pygame.init()
    screen = pygame.display.set_mode((540, 960))
    pygame.display.set_caption("Sorry Teddy - Sulaiman Codes")
    canvas = pygame.Surface((W, H))
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    start = pygame.time.get_ticks()
                elif event.key == pygame.K_s:
                    pygame.image.save(canvas, "sorry_teddy_screenshot.png")
        t = (pygame.time.get_ticks() - start) / 1000.0
        draw_frame(canvas, t)
        screen.blit(pygame.transform.smoothscale(canvas, (540, 960)), (0, 0))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
