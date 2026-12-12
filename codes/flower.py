"""Pink rose that blooms petal by petal - a small Pygame animation.

Run:  pip install pygame
      python flower.py

Edit only the lines in the EDIT HERE section below, save with Ctrl+S,
then run the file again to see the rose bloom for your own name.
"""

import math
import random

import pygame

# ================= EDIT HERE =================
NAME = "Emma"
MESSAGE = "A rose for you"
QUOTE_LINE_1 = "Every petal"
QUOTE_LINE_2 = "took a line of code."
BACKGROUND_COLOR = (8, 4, 10)      # near-black
# =============================================

WIDTH, HEIGHT = 540, 960
FPS = 60
CENTER = (270, 350)
LEAF = (48, 148, 84)
LEAF_DARK = (30, 92, 51)
LEAF_LIGHT = (168, 220, 184)
THORN = (176, 122, 74)
OUTLINE = (143, 15, 54)            # deep pink petal edge

# Petal layers, outer first: (count, length, width, angle offset).
# Colours run from deep pink on the outside to pale pink in the centre,
# each layer shading from its light tip colour to its dark base colour.
LAYERS = [
    (8, 136, 98, 8,   (232, 62, 107),  (168, 18, 60)),    # #e83e6b -> #a8123c
    (7, 110, 85, 34,  (244, 91, 132),  (194, 24, 71)),    # #f45b84 -> #c21847
    (6, 84, 71, 60,   (251, 125, 157), (221, 47, 94)),    # #fb7d9d -> #dd2f5e
    (5, 60, 57, 22,   (255, 164, 187), (240, 81, 124)),   # #ffa4bb -> #f0517c
    (4, 40, 43, 64,   (255, 194, 209), (251, 125, 157)),  # #ffc2d1 -> #fb7d9d
]
JITTER = [0, -7, 5, -4, 8, -6, 3, -3]        # slight angle variation
LENGTH_JITTER = [1, .94, 1.05, .97, 1.03, .95, 1, .98]


def ease_out(x):
    return 1 - (1 - x) ** 3


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def cubic(p0, p1, p2, p3, steps=14):
    """Sample points along a cubic Bezier curve."""
    points = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1 - t
        points.append((
            mt ** 3 * p0[0] + 3 * mt ** 2 * t * p1[0]
            + 3 * mt * t ** 2 * p2[0] + t ** 3 * p3[0],
            mt ** 3 * p0[1] + 3 * mt ** 2 * t * p1[1]
            + 3 * mt * t ** 2 * p2[1] + t ** 3 * p3[1],
        ))
    return points


def petal_points(length, width):
    """Cupped rose petal with a rolled tip.

    Points are (along, across) pairs: base at (0, 0), tip at
    (length, 0), so the petal can be pointed in any direction.
    """
    L, W = length, width
    segments = [
        ((0, 0), (.16 * L, -.60 * W), (.52 * L, -W), (.84 * L, -.58 * W)),
        ((.84 * L, -.58 * W), (.99 * L, -.30 * W),
         (1.03 * L, -.02 * W), (.96 * L, .14 * W)),
        ((.96 * L, .14 * W), (.88 * L, .46 * W),
         (.58 * L, 1.08 * W), (.28 * L, .56 * W)),
        ((.28 * L, .56 * W), (.12 * L, .28 * W), (.03 * L, .10 * W), (0, 0)),
    ]
    points = []
    for seg in segments:
        points += cubic(*seg)[:-1]
    return points


def petal_arc(length, width):
    """The pale rolled edge near the tip of a petal."""
    L, W = length, width
    return cubic((.84 * L, -.58 * W), (.99 * L, -.10 * W),
                 (.92 * L, .38 * W), (.72 * L, .62 * W))


def make_petal(length, width, light, dark):
    """Draw one upward petal, shaded light at the tip to dark at the base.

    Returns (surface, base) where base is where the petal joins the
    centre of the rose, so it can be rotated around that point.
    """
    pad = 6
    surf_w = int(2.14 * width) + pad * 2
    surf_h = int(1.06 * length) + pad * 2
    base = (width + pad, surf_h - pad)

    def place(points):
        # (along, across) -> surface pixels, petal pointing up.
        return [(base[0] + across, base[1] - along) for along, across in points]

    outline = place(petal_points(length, width))
    petal = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    for y in range(surf_h):
        pygame.draw.line(petal, blend(light, dark, y / surf_h),
                         (0, y), (surf_w, y))
    mask = pygame.Surface((surf_w, surf_h), pygame.SRCALPHA)
    pygame.draw.polygon(mask, (255, 255, 255, 255), outline)
    petal.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    pygame.draw.polygon(petal, OUTLINE, outline, 2)
    pygame.draw.lines(petal, (255, 190, 205), False,
                      place(petal_arc(length, width)), 2)
    return petal, base


def blit_petal(screen, petal, base, center, angle_deg, scale):
    """Rotate a petal around its base and draw it at the rose centre."""
    if scale <= 0.01:
        return
    rotated = pygame.transform.rotozoom(petal, -angle_deg, scale)
    # Where the base sits inside the rotated surface, measured from
    # its centre, so the base can be pinned to the rose centre.
    vx = (base[0] - petal.get_width() / 2) * scale
    vy = (base[1] - petal.get_height() / 2) * scale
    a = math.radians(-angle_deg)
    rx = vx * math.cos(a) + vy * math.sin(a)
    ry = -vx * math.sin(a) + vy * math.cos(a)
    rect = rotated.get_rect(center=(center[0] - rx, center[1] - ry))
    screen.blit(rotated, rect)


def stem_points():
    """A gently curving stem from under the bloom to near the bottom."""
    p0, p1, p2, p3 = (270, 460), (261, 570), (278, 680), (254, 795)
    return cubic(p0, p1, p2, p3, steps=40)


def leaflet_points(cx, cy, angle_deg, length, width):
    """One pointed leaflet, base at (cx, cy), pointing along angle_deg."""
    a = math.radians(angle_deg)
    ux, uy = math.sin(a), -math.cos(a)     # along the leaflet
    vx, vy = math.cos(a), math.sin(a)      # across the leaflet

    def place(along, across):
        return (cx + ux * along + vx * across,
                cy + uy * along + vy * across)

    L, W = length, width
    points = cubic(place(0, 0), place(.25 * L, -.55 * W),
                   place(.7 * L, -.5 * W), place(L, 0))
    points += cubic(place(L, 0), place(.7 * L, .5 * W),
                    place(.25 * L, .55 * W), place(0, 0))[1:]
    return points, place(.04 * L, 0), place(.96 * L, 0)


def draw_leaf_cluster(screen, bx, by, direction, scale):
    """A short stalk with three leaflets, like a real rose leaf."""
    ex, ey = bx + direction * 52 * scale, by - 21 * scale
    pygame.draw.line(screen, LEAF, (bx, by), (ex, ey), 5)
    for angle, length, width in ((88, 92, 34), (48, 76, 30), (128, 73, 29)):
        points, vein_start, vein_end = leaflet_points(
            ex, ey, direction * angle, length * scale, width * scale)
        pygame.draw.polygon(screen, (61, 158, 99), points)
        pygame.draw.polygon(screen, LEAF_DARK, points, 2)
        pygame.draw.line(screen, LEAF_LIGHT, vein_start, vein_end, 2)


def draw_sepal(screen, angle_deg, scale):
    """Small green petal peeking out from under the bloom."""
    a = math.radians(angle_deg)
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = math.cos(a), math.sin(a)
    cx, cy = CENTER[0], CENTER[1] + 78
    points = [(cx + ux * along * scale + vx * across * scale,
               cy + uy * along * scale + vy * across * scale)
              for along, across in petal_points(64, 20)]
    pygame.draw.polygon(screen, (61, 158, 99), points)
    pygame.draw.polygon(screen, LEAF_DARK, points, 2)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("flower.py")
    clock = pygame.time.Clock()
    quote_font = pygame.font.SysFont("georgia", 38, italic=True)
    message_font = pygame.font.SysFont("georgia", 34, italic=True)
    name_font = pygame.font.SysFont("georgia", 44, italic=True)

    petals = [make_petal(length, width, light, dark)
              for _, length, width, _, light, dark in LAYERS]

    # Soft pink glow behind the bloom, drawn once.
    glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    for r in range(220, 0, -5):
        pygame.draw.circle(glow, (255, 70, 120, 2), CENTER, r)

    random.seed(42)
    sparkles = []
    for _ in range(40):
        angle = random.uniform(0, math.tau)
        radius = random.uniform(0.55, 1.05)
        sparkles.append((
            CENTER[0] + math.cos(angle) * 230 * radius,
            CENTER[1] + math.sin(angle) * 215 * radius,
            random.uniform(2, 6),
            random.uniform(0, math.tau),
            random.choice([(255, 215, 228), (255, 255, 255), (255, 179, 200)]),
        ))

    start = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        now = (pygame.time.get_ticks() - start) / 1000.0
        screen.fill(BACKGROUND_COLOR)

        screen.blit(glow, (0, 0))

        bloom = ease_out(min(now / 8, 1))
        breathe = 1 + 0.012 * math.sin(now * 1.8) if bloom >= 1 else 1

        # Stem, thorns and leaves grow in first.
        stem_grow = ease_out(min(now / 2.8, 1))
        pts = stem_points()
        shown = max(2, int(len(pts) * stem_grow))
        pygame.draw.lines(screen, LEAF, False, pts[:shown], 7)
        if now > 1.2:
            draw_leaf_cluster(screen, 264, 610, -1, min(1, (now - 1.2) / 1.4))
        if now > 1.8:
            draw_leaf_cluster(screen, 272, 700, 1, min(1, (now - 1.8) / 1.4) * 0.92)
        if now > 2.2:
            for x, y, direction in ((267, 662, -1), (262, 742, 1)):
                pygame.draw.polygon(screen, THORN, [
                    (x, y), (x + direction * 18, y + 8), (x, y + 16)])

        # Sepals, then petal layers from the outside in.
        for angle in (125, 155, 180, 205, 235):
            draw_sepal(screen, angle, min(1, bloom * 2))
        for li, (count, _, _, offset, _, _) in enumerate(LAYERS):
            opening = min(max(bloom * 1.6 - li * 0.15, 0), 1)
            scale = (0.22 + 0.78 * opening) * breathe
            petal, base = petals[li]
            for i in range(count):
                angle = offset + i * 360 / count + JITTER[i % 8]
                blit_petal(screen, petal, base, CENTER, angle,
                           scale * LENGTH_JITTER[i % 8])

        # Spiral heart of the rose, drawn last as it opens.
        if bloom > 0.55:
            progress = min(1, (bloom - 0.55) / 0.45)
            spiral = []
            steps = int(110 * progress)
            for i in range(steps + 1):
                t = i / 110
                a = t * math.pi * 4.6 + 0.6
                r = (2.5 + t * 22) * breathe
                spiral.append((CENTER[0] + math.cos(a) * r,
                               CENTER[1] + math.sin(a) * r * 0.92))
            if len(spiral) > 1:
                pygame.draw.lines(screen, (184, 18, 63), False, spiral, 3)

        # Twinkling sparkles around the rose.
        appear = min(max((now - 3) / 3, 0), 1)
        for x, y, size, phase, color in sparkles:
            twinkle = 0.35 + 0.65 * abs(math.sin(now * 1.6 + phase))
            s = size * twinkle * appear
            if s < 0.5:
                continue
            pygame.draw.polygon(screen, color, [
                (x, y - s * 2), (x + s * 0.45, y - s * 0.45),
                (x + s * 2, y), (x + s * 0.45, y + s * 0.45),
                (x, y + s * 2), (x - s * 0.45, y + s * 0.45),
                (x - s * 2, y), (x - s * 0.45, y - s * 0.45)])

        # Quote at the top, message and name below the stem.
        alpha = min(255, int(255 * min(now / 2.5, 1)))
        for line, y in ((QUOTE_LINE_1, 80), (QUOTE_LINE_2, 128)):
            text = quote_font.render(line, True, (247, 234, 242))
            text.set_alpha(alpha)
            screen.blit(text, text.get_rect(center=(WIDTH // 2, y)))
        alpha = min(255, int(255 * min(max((now - 6) / 2, 0), 1)))
        for line, font, color, y in (
                (MESSAGE, message_font, (247, 234, 242), 848),
                (NAME, name_font, (255, 179, 200), 900)):
            text = font.render(line, True, color)
            text.set_alpha(alpha)
            screen.blit(text, text.get_rect(center=(WIDTH // 2, y)))

        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
