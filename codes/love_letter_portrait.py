"""
Love Letter Portrait - Sulaiman Codes
=====================================
An envelope opens and hundreds of "I love you" phrases (12 languages)
fly out and settle into a girl's portrait. The portrait first appears
in warm monochrome, then colour sweeps across it from the heart.

Run it:
    pip install pygame
    python love_letter_portrait.py

Optional (used to render the video frames):
    python love_letter_portrait.py --render frames_folder
    python love_letter_portrait.py --still 14.5 still.png

Inspired by Arpita Tech AI's creative-code-reels "Love Letter Portrait"
concept (github.com/Argupta99/creative-code-reels). This is an original
implementation written for Sulaiman Codes.
"""

import argparse
import math
import os
import random
import sys

# Headless rendering (video export) needs the dummy video driver set
# before pygame is imported.
if "--render" in sys.argv or "--still" in sys.argv:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

W, H = 1080, 1920
FPS = 30
DURATION = 21.0          # seconds of animation (after the code-typing intro)
SEED = 20261224

# "I love you" in 12 languages.
PHRASES = [
    "I love you",            # English
    "Je t'aime",             # French
    "Te amo",                # Spanish
    "Ti amo",                # Italian
    "Ich liebe dich",        # German
    "Eu te amo",             # Portuguese
    "Seni seviyorum",        # Turkish
    "Я тебя люблю",          # Russian
    "मैं तुमसे प्यार करती हूँ",  # Hindi
    "আমি তোমাকে ভালোবাসি",    # Bengali
    "사랑해",                  # Korean
    "愛してる",                # Japanese
]

# ---------------------------------------------------------------- fonts
# Candidate font files per script (first existing wins); falls back to a
# system serif so the file still runs anywhere.
FONT_FILES = {
    "latin": ["/usr/share/fonts/truetype/noto/NotoSerifDisplay-SemiBold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"],
    "cyrillic": ["/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"],
    "devanagari": ["/usr/share/fonts/truetype/noto/NotoSerifDevanagari-Bold.ttf",
                   "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf"],
    "bengali": ["/usr/share/fonts/truetype/noto/NotoSerifBengali-Bold.ttf",
                "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"],
    "cjk": ["/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
            "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc"],
}
SERIF_FILES = ["/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf",
               "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
SERIF_ITALIC_FILES = ["/usr/share/fonts/truetype/noto/NotoSerifDisplay-Italic.ttf",
                      "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
                      "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
SANS_FILES = ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def script_of(text):
    for ch in text:
        o = ord(ch)
        if 0x0900 <= o <= 0x097F:
            return "devanagari"
        if 0x0980 <= o <= 0x09FF:
            return "bengali"
        if 0x0400 <= o <= 0x04FF:
            return "cyrillic"
        if o >= 0x2E80:
            return "cjk"
    return "latin"


def load_font(paths, size, sys_names=("Georgia", "Times New Roman", "serif")):
    for p in paths:
        if os.path.exists(p):
            return pygame.font.Font(p, size)
    for name in sys_names:
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.Font(None, size)


class Fonts:
    def __init__(self):
        sizes = {"latin": 26, "cyrillic": 25, "devanagari": 23,
                 "bengali": 23, "cjk": 25}
        self.phrase = {s: load_font(FONT_FILES[s], sizes[s])
                       for s in FONT_FILES}
        self.title = load_font(SERIF_ITALIC_FILES, 54)
        self.subtitle = load_font(SANS_FILES, 30,
                                  ("Segoe UI", "Arial", "sans-serif"))
        self.letter = load_font(SERIF_ITALIC_FILES, 64)
        self.cta_big = load_font(SERIF_FILES, 66)
        self.cta_small = load_font(SANS_FILES, 34,
                                   ("Segoe UI", "Arial", "sans-serif"))
        self.badge = load_font(SANS_FILES, 30,
                               ("Segoe UI", "Arial", "sans-serif"))

    def for_text(self, text):
        return self.phrase[script_of(text)]


# ---------------------------------------------------------------- helpers
def clamp01(v):
    return 0.0 if v < 0.0 else 1.0 if v > 1.0 else v


def smooth(v):
    v = clamp01(v)
    return v * v * (3.0 - 2.0 * v)


def ease_out_cubic(v):
    v = clamp01(v)
    return 1.0 - (1.0 - v) ** 3


def ease_in_out(v):
    v = clamp01(v)
    return 0.5 - 0.5 * math.cos(math.pi * v)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_color(c1, c2, t):
    return tuple(int(round(lerp(c1[i], c2[i], t))) for i in range(3))


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


# ---------------------------------------------------------------- portrait
# The portrait is defined purely by shapes. Every phrase whose centre
# lands inside a shape takes that shape's colour, so the words
# themselves paint the girl: hair, face, lips, dress.
def region_at(x, y, rng):
    """Return (colour, mono_value) for a point, or None for background."""
    # lips
    if in_ellipse(x, y, 540, 908, 64, 25):
        return (226, 52, 96), 128
    # eyes
    if in_ellipse(x, y, 446, 736, 54, 18) or in_ellipse(x, y, 634, 736, 54, 18):
        return (58, 30, 34), 52
    # brows
    if in_ellipse(x, y, 446, 684, 60, 13) or in_ellipse(x, y, 634, 684, 60, 13):
        return (74, 38, 40), 66
    # blush
    if in_ellipse(x, y, 418, 838, 74, 36) or in_ellipse(x, y, 662, 838, 74, 36):
        return (238, 148, 152), 196
    # nose shadow
    if in_ellipse(x, y, 540, 828, 17, 56):
        return (222, 158, 138), 184
    # fringe over the forehead
    if y < 584 and in_ellipse(x, y, 540, 422, 302, 158):
        return hair_color(x, y, rng), 106
    # face (light falls from the left)
    if in_ellipse(x, y, 540, 736, 286, 342):
        t = clamp01((x - 320) / 440.0)
        shade = clamp01((y - 480) / 560.0) * 0.25
        base = lerp_color((253, 234, 210), (246, 208, 182), t)
        base = lerp_color(base, (238, 190, 166), shade)
        return base, int(lerp(250, 216, t))
    # side hair falling over the shoulders
    if in_ellipse(x, y, 296, 852, 106, 452) or in_ellipse(x, y, 784, 852, 106, 452):
        return hair_color(x, y, rng), 102
    # neck
    if 486 <= x <= 594 and 1004 <= y <= 1196:
        return (232, 176, 150), 196
    # dress / shoulders
    if 1178 < y < 1702 and abs(x - 540) < 288 + (y - 1178) * 0.34:
        t = clamp01((y - 1180) / 520.0)
        base = lerp_color((214, 66, 112), (152, 36, 86), t)
        if y < 1262:  # rose-gold neckline band
            base = lerp_color(base, (232, 176, 118), 0.55)
        return base, int(lerp(172, 128, t))
    # back hair mass
    if in_ellipse(x, y, 540, 796, 412, 556):
        return hair_color(x, y, rng), 98
    return None


def hair_color(x, y, rng):
    # deep burgundy-brown with soft rose-gold strands
    strand = 0.5 + 0.5 * math.sin(x * 0.055 + y * 0.012)
    base = lerp_color((96, 38, 54), (146, 66, 76), strand)
    if rng.random() < 0.16:
        base = lerp_color(base, (224, 164, 110), 0.55)
    return base


class Word:
    __slots__ = ("text", "x", "y", "w", "color", "mono", "delay",
                 "seed", "sprite_color", "sprite_mono", "_rot_cache")

    def __init__(self, text, x, y, w, color, mono, delay, seed):
        self.text = text
        self.x, self.y, self.w = x, y, w
        self.color, self.mono = color, mono
        self.delay, self.seed = delay, seed
        self.sprite_color = None
        self.sprite_mono = None
        self._rot_cache = {}

    def build_sprites(self, fonts):
        font = fonts.for_text(self.text)
        self.sprite_color = font.render(self.text, True, self.color)
        m = self.mono
        self.sprite_mono = font.render(self.text, True,
                                       (m, int(m * 0.94), int(m * 0.90)))

    def rotated(self, sprite, angle):
        key = (id(sprite), int(round(angle / 4.0)))
        hit = self._rot_cache.get(key)
        if hit is None:
            hit = pygame.transform.rotate(sprite, key[1] * 4.0)
            if len(self._rot_cache) > 24:
                self._rot_cache.clear()
            self._rot_cache[key] = hit
        return hit


def build_words(fonts):
    rng = random.Random(SEED)
    words = []
    last = None
    row = 0
    y = 292.0
    while y <= 1640:
        x = 96.0 - (row % 3) * 34.0
        while x < W - 80:
            text = rng.choice(PHRASES)
            if text == last:
                text = rng.choice(PHRASES)
            last = text
            font = fonts.for_text(text)
            w = font.size(text)[0]
            cx, cy = x + w / 2.0, y
            hit = region_at(cx, cy, rng)
            # keep the silhouette crisp: the phrase must mostly sit
            # inside the portrait, not spill into the background
            if hit and region_at(cx - w * 0.22, cy, rng) \
                    and region_at(cx + w * 0.22, cy, rng):
                color, mono = hit
                # hair/face first, dress last: the portrait grows down
                delay = 1.7 + clamp01((cy - 292) / 1350.0) * 2.9 \
                    + rng.uniform(0.0, 0.55)
                words.append(Word(text, cx, cy, w, color, mono,
                                  delay, rng.uniform(0, math.tau)))
            x += w + 10
        y += 30.0
        row += 1
    for wd in words:
        wd.build_sprites(fonts)
    return words


# ---------------------------------------------------------------- scenery
def make_background():
    bg = pygame.Surface((W, H))
    top, mid, bot = (26, 8, 18), (44, 13, 30), (18, 5, 14)
    for yy in range(H):
        t = yy / H
        c = lerp_color(top, mid, t * 2) if t < 0.5 \
            else lerp_color(mid, bot, (t - 0.5) * 2)
        pygame.draw.line(bg, c, (0, yy), (W, yy))
    # warm halo behind the portrait
    halo = pygame.Surface((W, H), pygame.SRCALPHA)
    for r in range(560, 0, -14):
        a = int(52 * (1 - r / 560) ** 1.6)
        pygame.draw.circle(halo, (255, 166, 140, a), (540, 860), r)
    bg.blit(halo, (0, 0))
    # faint oversized script words in the dark (depth, not decoration)
    rng = random.Random(7)
    faint_font = load_font(SERIF_ITALIC_FILES, 92)
    for text, fx, fy in [("amour", -30, 240), ("amor", 760, 430),
                         ("Liebe", -40, 1420), ("sevgi", 800, 1560),
                         ("amore", 700, 120)]:
        s = faint_font.render(text, True, (255, 190, 170))
        s.set_alpha(16)
        bg.blit(s, (fx, fy))
    # dust stars
    for _ in range(240):
        sx, sy = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.choice((1, 1, 1, 2))
        a = rng.randint(28, 110)
        star = pygame.Surface((r * 2 + 1, r * 2 + 1), pygame.SRCALPHA)
        pygame.draw.circle(star, (255, 226, 205, a), (r, r), r)
        bg.blit(star, (sx, sy))
    # vignette
    vig = pygame.Surface((W, H), pygame.SRCALPHA)
    for i in range(90):
        a = int(120 * (i / 90) ** 2)
        pygame.draw.rect(vig, (0, 0, 0, a), (i, i, W - 2 * i, H - 2 * i), 1)
    bg.blit(vig, (0, 0))
    return bg


def draw_envelope(surf, fonts, t):
    """Envelope centre stage: flap opens, letter rises, then it sinks
    away as the words take over. Returns the mouth point words fly from."""
    open_t = smooth((t - 0.55) / 1.15)          # flap opening
    sink = smooth((t - 3.4) / 2.6)              # envelope leaving
    cx = 540
    cy = 1130 + sink * 620
    ew, eh = 660, 430
    alpha = int(255 * (1 - sink))
    if alpha <= 0:
        return (540, 1010)
    env = pygame.Surface((W, H), pygame.SRCALPHA)
    x0, y0 = cx - ew // 2, cy - eh // 2
    # glow
    for r in range(430, 0, -16):
        a = int(46 * (1 - r / 430) ** 1.5 * (0.35 + 0.65 * open_t))
        pygame.draw.circle(env, (255, 170, 145, a), (cx, cy - 60), r)
    # flap folds up and back; once half open it sits BEHIND the letter
    tip_y = lerp(cy + 66, y0 - 310, ease_in_out(open_t))
    flap_col = lerp_color((232, 202, 172), (196, 158, 130), open_t)

    def draw_flap():
        if open_t < 0.98:
            pygame.draw.polygon(env, flap_col + (255,),
                                [(x0 + 4, y0 + 6), (x0 + ew - 4, y0 + 6),
                                 (cx, tip_y)])
            pygame.draw.line(env, (186, 146, 114, 255), (x0 + 4, y0 + 6),
                             (cx, tip_y), 3)
            pygame.draw.line(env, (186, 146, 114, 255),
                             (x0 + ew - 4, y0 + 6), (cx, tip_y), 3)

    if open_t > 0.45:
        draw_flap()
    # soft shadow under the envelope
    pygame.draw.ellipse(env, (0, 0, 0, 110),
                        (x0 + 30, y0 + eh - 26, ew - 60, 64))
    # letter rising out of the envelope
    rise = smooth((t - 0.95) / 1.2)
    lw, lh = 560, 430
    lx, ly = cx - lw // 2, y0 + 26 - rise * 345
    pygame.draw.rect(env, (250, 240, 224, 255), (lx, ly, lw, lh),
                     border_radius=10)
    pygame.draw.rect(env, (216, 188, 158, 255), (lx, ly, lw, lh), 3,
                     border_radius=10)
    # letter lines + "for you"
    for i in range(5):
        yy = ly + 150 + i * 44
        pygame.draw.line(env, (198, 160, 150, 200),
                         (lx + 56, yy), (lx + lw - 56 - (i % 2) * 90, yy), 5)
    txt = fonts.letter.render("for you", True, (150, 44, 74))
    env.blit(txt, txt.get_rect(center=(cx, ly + 82)))
    # envelope body
    pygame.draw.rect(env, (246, 228, 202, 255), (x0, y0, ew, eh),
                     border_radius=14)
    # side folds
    pygame.draw.polygon(env, (226, 192, 162, 255),
                        [(x0, y0 + eh), (x0, y0 + 40), (cx, cy + 70)])
    pygame.draw.polygon(env, (226, 192, 162, 255),
                        [(x0 + ew, y0 + eh), (x0 + ew, y0 + 40), (cx, cy + 70)])
    pygame.draw.polygon(env, (240, 214, 186, 255),
                        [(x0, y0 + eh), (x0 + ew, y0 + eh), (cx, cy + 46)])
    pygame.draw.rect(env, (206, 172, 140, 255), (x0, y0, ew, eh), 3,
                     border_radius=14)
    if open_t <= 0.45:
        draw_flap()
    # wax seal heart (fades as the flap opens)
    seal_a = int(255 * (1 - smooth((t - 0.45) / 0.5)))
    if seal_a > 0:
        seal = pygame.Surface((150, 150), pygame.SRCALPHA)
        pygame.draw.circle(seal, (168, 30, 64, seal_a), (75, 75), 58)
        pygame.draw.circle(seal, (196, 52, 88, seal_a), (75, 75), 48)
        heart = [(75, 104), (44, 72), (52, 50), (75, 62), (98, 50),
                 (106, 72)]
        pygame.draw.polygon(seal, (250, 224, 210, seal_a), heart)
        env.blit(seal, (cx - 75, cy + 66 - 75))
    env.set_alpha(alpha)
    surf.blit(env, (0, 0))
    return (540, y0 - 40 - rise * 120)


def draw_silhouette(surf, alpha):
    """Soft filled shapes under the words. They fade in as the phrases
    settle so the portrait silhouette reads clearly, while the words
    themselves carry all the detail and colour."""
    if alpha <= 0:
        return
    layer = pygame.Surface((W, H), pygame.SRCALPHA)
    hair = (32, 15, 27, alpha)
    face = (172, 114, 106, alpha)
    dress = (78, 28, 56, alpha)
    pygame.draw.ellipse(layer, hair, (540 - 424, 796 - 568, 848, 1136))
    pygame.draw.polygon(layer, dress,
                        [(252, 1232), (828, 1232), (978, 1696), (102, 1696)])
    pygame.draw.ellipse(layer, dress, (540 - 306, 1170, 612, 180))
    pygame.draw.ellipse(layer, hair, (296 - 114, 852 - 462, 228, 924))
    pygame.draw.ellipse(layer, hair, (784 - 114, 852 - 462, 228, 924))
    pygame.draw.rect(layer, face, (486, 1004, 108, 192))
    pygame.draw.ellipse(layer, face, (540 - 294, 736 - 350, 588, 700))
    pygame.draw.ellipse(layer, hair, (282 - 52, 860 - 430, 104, 860))
    pygame.draw.ellipse(layer, hair, (798 - 52, 860 - 430, 104, 860))
    pygame.draw.ellipse(layer, hair, (540 - 312, 422 - 168, 624, 336))
    # rose-gold rim light so the shape lifts off the background
    surf.blit(layer, (0, 0))


def draw_features(surf, alpha):
    """Delicate rose-gold line work over the words so the face reads:
    brows, lashes, nose, lips, earrings, necklace."""
    if alpha <= 0:
        return
    layer = pygame.Surface((W, H), pygame.SRCALPHA)
    ink = (64, 26, 34, alpha)
    gold = (238, 190, 124, alpha)
    for cx in (436, 644):
        pygame.draw.arc(layer, ink, (cx - 76, 654, 152, 60),
                        math.radians(18), math.radians(162), 11)   # brow
        pygame.draw.arc(layer, ink, (cx - 68, 712, 136, 50),
                        math.radians(195), math.radians(345), 9)  # lash line
        for k in range(-2, 3):                                    # lashes
            a = math.radians(270 + k * 26)
            x1 = cx + 64 * math.cos(a)
            y1 = 738 + 23 * math.sin(a)
            pygame.draw.line(layer, ink, (x1, y1),
                             (x1 + 13 * math.cos(a), y1 + 16 * math.sin(a)), 6)
    pygame.draw.line(layer, (196, 128, 112, alpha), (540, 772), (528, 852), 5)
    pygame.draw.arc(layer, (196, 128, 112, alpha), (516, 838, 48, 30),
                    math.radians(200), math.radians(340), 5)      # nose tip
    pygame.draw.arc(layer, (150, 30, 60, alpha), (476, 884, 128, 52),
                    math.radians(15), math.radians(165), 6)       # lower lip
    pygame.draw.arc(layer, (150, 30, 60, alpha), (488, 880, 104, 40),
                    math.radians(195), math.radians(345), 5)      # upper lip
    pygame.draw.ellipse(layer, (206, 44, 88, int(alpha * 0.78)),
                        (486, 891, 108, 36))
    for ex in (298, 782):                                         # earrings
        pygame.draw.circle(layer, gold, (ex, 978), 8)
        pygame.draw.circle(layer, gold, (ex, 1006), 6)
    pygame.draw.arc(layer, gold, (452, 1130, 176, 150),
                    math.radians(25), math.radians(155), 5)       # necklace
    pygame.draw.circle(layer, gold, (540, 1268), 11)              # pendant
    surf.blit(layer, (0, 0))


def draw_petals(surf, t, strength):
    if strength <= 0:
        return
    rng = random.Random(99)
    layer = pygame.Surface((W, H), pygame.SRCALPHA)
    for i in range(34):
        speed = rng.uniform(26, 58)
        x0 = rng.uniform(-40, W + 40)
        y = (rng.uniform(0, H) + t * speed) % (H + 120) - 60
        x = x0 + math.sin(t * 0.7 + i * 1.7) * 46
        size = rng.uniform(9, 20)
        petal = pygame.Surface((int(size * 2), int(size * 2)),
                               pygame.SRCALPHA)
        col = (246, 168, 182, int(120 * strength))
        pygame.draw.ellipse(petal, col, (0, size * 0.45, size * 2, size))
        petal = pygame.transform.rotate(petal, (t * 24 + i * 47) % 360)
        layer.blit(petal, (x, y))
    surf.blit(layer, (0, 0))


def draw_sparkles(surf, t, strength):
    if strength <= 0:
        return
    rng = random.Random(31)
    layer = pygame.Surface((W, H), pygame.SRCALPHA)
    for i in range(46):
        x = rng.uniform(70, W - 70)
        y = rng.uniform(180, 1560)
        tw = 0.5 + 0.5 * math.sin(t * 2.4 + i * 2.39)
        a = int(130 * tw * strength)
        r = 3 + 6 * tw
        pygame.draw.circle(layer, (255, 244, 218, a), (int(x), int(y)), 3)
    surf.blit(layer, (0, 0))


# ---------------------------------------------------------------- scene
class Scene:
    def __init__(self):
        pygame.font.init()
        self.fonts = Fonts()
        self.bg = make_background()
        self.words = build_words(self.fonts)

    def draw(self, surf, t):
        surf.blit(self.bg, (0, 0))
        mouth = draw_envelope(surf, self.fonts, t)
        draw_silhouette(surf, int(235 * smooth((t - 4.6) / 4.6)))

        # colour sweep radius (from the heart outward)
        sweep = smooth((t - 10.2) / 3.4)
        sweep_r = sweep * 1250.0
        settle_glow = smooth((t - 8.6) / 2.0)

        for wd in self.words:
            fly = clamp01((t - wd.delay) / 3.6)
            if fly <= 0:
                continue
            e = ease_in_out(fly)
            # quadratic bezier: envelope mouth -> control -> portrait slot
            cxp = (mouth[0] + wd.x) / 2 + math.sin(wd.seed) * 190
            cyp = min(mouth[1], wd.y) - 260 - (wd.seed % 1.0) * 160
            x = (1 - e) ** 2 * mouth[0] + 2 * (1 - e) * e * cxp + e ** 2 * wd.x
            y = (1 - e) ** 2 * mouth[1] + 2 * (1 - e) * e * cyp + e ** 2 * wd.y
            # gentle breathing float once settled
            if fly >= 1.0:
                y += math.sin(t * 1.15 + wd.seed) * 3.2
                x += math.cos(t * 0.9 + wd.seed) * 2.0
            angle = math.sin(wd.seed * 3.0) * 26 * (1 - e) ** 2
            fade = int(255 * clamp01(fly / 0.12))

            mono = wd.rotated(wd.sprite_mono, angle) if angle else wd.sprite_mono
            mono.set_alpha(fade)
            surf.blit(mono, mono.get_rect(center=(x, y)))

            # colour version fades in as the sweep passes this word
            dist = math.hypot(wd.x - 540, wd.y - 920)
            ca = clamp01((sweep_r - dist) / 260.0) if fly >= 1.0 else 0.0
            if ca > 0:
                col = wd.sprite_color
                col.set_alpha(int(255 * ca))
                surf.blit(col, col.get_rect(center=(x, y)))

        draw_features(surf, int(245 * smooth((t - 9.2) / 2.2)))
        draw_sparkles(surf, t, settle_glow)
        draw_petals(surf, t, smooth((t - 11.0) / 2.5))

        # title
        title_a = smooth((t - 13.6) / 1.4)
        if title_a > 0:
            title = self.fonts.title.render(
                "Every word found its way to you.", True, (252, 232, 218))
            title.set_alpha(int(255 * title_a))
            surf.blit(title, title.get_rect(center=(540, 1712)))
            sub = self.fonts.subtitle.render(
                "“I LOVE YOU”  ·  IN 12 LANGUAGES", True, (238, 184, 158))
            sub.set_alpha(int(235 * title_a))
            surf.blit(sub, sub.get_rect(center=(540, 1792)))

        # end CTA card
        cta = smooth((t - 17.6) / 1.1)
        if cta > 0:
            dim = pygame.Surface((W, H), pygame.SRCALPHA)
            dim.fill((10, 3, 10, int(168 * cta)))
            surf.blit(dim, (0, 0))
            card = pygame.Surface((W, H), pygame.SRCALPHA)
            cw, ch = 880, 560
            cx0, cy0 = 540 - cw // 2, 700
            pygame.draw.rect(card, (34, 14, 28, 242), (cx0, cy0, cw, ch),
                             border_radius=36)
            pygame.draw.rect(card, (232, 176, 118, 255), (cx0, cy0, cw, ch),
                             3, border_radius=36)
            badge = self.fonts.badge.render("SULAIMAN  CODES", True,
                                            (238, 190, 124))
            card.blit(badge, badge.get_rect(center=(540, cy0 + 84)))
            for i, line in enumerate(["Get this code from",
                                      "my website"]):
                s = self.fonts.cta_big.render(line, True, (253, 238, 226))
                card.blit(s, s.get_rect(center=(540, cy0 + 190 + i * 86)))
            pill = pygame.Rect(540 - 250, cy0 + 386, 500, 92)
            pygame.draw.rect(card, (196, 44, 84, 255), pill,
                             border_radius=46)
            link = self.fonts.cta_small.render("LINK IN BIO", True,
                                               (255, 244, 238))
            card.blit(link, link.get_rect(center=pill.center))
            card.set_alpha(int(255 * cta))
            surf.blit(card, (0, 0))
        return surf


# ---------------------------------------------------------------- entry
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", metavar="DIR",
                    help="export PNG frames of the full animation")
    ap.add_argument("--still", nargs=2, metavar=("SECONDS", "PNG"),
                    help="export one frame at a given time")
    args = ap.parse_args()

    pygame.init()
    scene = Scene()
    print(f"portrait words: {len(scene.words)}")

    if args.still:
        surf = pygame.Surface((W, H))
        scene.draw(surf, float(args.still[0]))
        pygame.image.save(surf, args.still[1])
        print("saved", args.still[1])
        return

    if args.render:
        os.makedirs(args.render, exist_ok=True)
        surf = pygame.Surface((W, H))
        total = int(DURATION * FPS)
        for frame in range(total):
            scene.draw(surf, frame / FPS)
            pygame.image.save(
                surf, os.path.join(args.render, f"frame_{frame:04d}.png"))
            if frame % 60 == 0:
                print(f"frame {frame}/{total}")
        print("done:", total, "frames")
        return

    # interactive window, scaled to fit the screen
    screen = pygame.display.set_mode((540, 960))
    pygame.display.set_caption("Love Letter Portrait - Sulaiman Codes")
    canvas = pygame.Surface((W, H))
    clock = pygame.time.Clock()
    start = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                start = pygame.time.get_ticks()      # press R to replay
        t = (pygame.time.get_ticks() - start) / 1000.0
        if t > DURATION + 2.5:
            start = pygame.time.get_ticks()
            t = 0.0
        scene.draw(canvas, t)
        screen.blit(pygame.transform.smoothscale(canvas, (540, 960)), (0, 0))
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
