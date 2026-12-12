"""Couple under the moon - a small Pygame silhouette animation.

Run:  pip install pygame
      python couple.py

A glowing outline traces a boy and girl sitting side by side under a
crescent moon, the shapes fill with a pink-to-blue gradient, stars
twinkle, and a short quote fades in word by word.
"""

import math
import random

import pygame

WIDTH, HEIGHT = 540, 960
FPS = 60
TRACE_END = 8.0
FILL_END = 12.0
PINK = (255, 106, 169)
PURPLE = (231, 84, 200)
BLUE = (91, 140, 255)
QUOTE = ["Under the same moon,", "two hearts, one story."]
NAMES = ["", ""]   # write your names here (leave empty for no names)


def ease_out(x):
    return 1 - (1 - x) ** 3


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient_surface(width, height):
    """Diagonal pink -> purple -> blue gradient."""
    surf = pygame.Surface((width, height))
    for y in range(height):
        for x in range(0, width, 4):
            t = (x / width + y / height) / 2
            color = blend(PINK, PURPLE, t * 2) if t < 0.5 else blend(PURPLE, BLUE, t * 2 - 1)
            pygame.draw.rect(surf, color, (x, y, 4, 1))
    return surf


# Silhouette shapes as polygons, in a 1080x1098 design space that gets
# scaled onto the window. Original artwork: back view of a couple on a hill.
SHAPES = {
    "boy_body": [(452, 566), (392, 580), (362, 630), (358, 700), (352, 800),
                 (344, 862), (374, 884), (530, 884), (560, 862), (552, 800),
                 (546, 700), (540, 630), (510, 580)],
    "girl_body": [(648, 612), (598, 626), (574, 664), (568, 716), (556, 800),
                  (528, 878), (552, 900), (756, 900), (778, 878), (750, 800),
                  (736, 712), (728, 660), (698, 626)],
    "girl_hair": [(522, 612), (518, 556), (556, 512), (606, 514), (662, 556),
                  (684, 640), (700, 742), (708, 788), (676, 802), (634, 760),
                  (622, 706), (612, 766), (566, 796), (540, 770), (548, 706),
                  (534, 648)],
    "heart": [(540, 776), (556, 756), (568, 764), (580, 756), (596, 776),
              (584, 798), (568, 812), (552, 798)],
}


def scale_points(points):
    sx, sy = WIDTH / 1080, (HEIGHT - 60) / 1098
    return [(x * sx, y * sy + 30) for x, y in points]


def draw_moon(surf, color):
    pygame.draw.circle(surf, color, (452, 166), 48)
    pygame.draw.circle(surf, (0, 0, 0), (473, 157), 42)


def draw_couple(mask):
    pygame.draw.circle(mask, (255, 255, 255), (226, 474), 33)  # boy head
    for points in SHAPES.values():
        pygame.draw.polygon(mask, (255, 255, 255), scale_points(points))


def draw_hill(surf, alpha):
    hill = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pts = [(0, HEIGHT), (0, 860), (270, 800), (WIDTH, 860), (WIDTH, HEIGHT)]
    pygame.draw.polygon(hill, (90, 52, 150, alpha), pts)
    surf.blit(hill, (0, 0))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("couple.py")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("serif", 34, italic=True, bold=True)

    gradient = gradient_surface(WIDTH, HEIGHT)
    mask = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    draw_couple(mask)

    random.seed(7)
    stars = [(random.randint(10, WIDTH - 10), random.randint(10, 700),
              random.uniform(0, math.tau)) for _ in range(70)]

    start = pygame.time.get_ticks()
    running = True
    while running:
        now = (pygame.time.get_ticks() - start) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((0, 0, 0))
        trace = ease_out(min(now / TRACE_END, 1))
        fill = ease_out(max(0.0, min((now - TRACE_END) / (FILL_END - TRACE_END), 1)))

        # Stars fade in after the fill.
        for x, y, phase in stars:
            twinkle = 0.4 + 0.6 * abs(math.sin(now * 1.4 + phase))
            shade = int(255 * fill * twinkle)
            if shade > 8:
                pygame.draw.circle(screen, (shade, shade, shade), (x, y), 2)

        draw_hill(screen, int(235 * fill))
        draw_moon(screen, blend(PINK, BLUE, trace))

        # Gradient couple, revealed by the mask, fading in with `fill`.
        couple = gradient.copy()
        couple.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        couple.set_alpha(int(255 * fill))
        screen.blit(couple, (0, 0))

        # Glowing outline while tracing.
        if trace < 1:
            color = blend(PINK, BLUE, trace)
            pygame.draw.circle(screen, color, (226, 474), 33, 2)
            for points in SHAPES.values():
                pygame.draw.polygon(screen, color, scale_points(points), 2)

        # Heart fading in with the fill (names only if written above).
        if fill > 0:
            heart_pts = [(440, 490), (330, 380), (268, 300), (330, 252),
                         (400, 258), (440, 310), (480, 258), (550, 252),
                         (612, 300), (550, 380)]
            heart = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(heart, (*blend(PINK, PURPLE, 0.5), int(240 * fill)),
                                scale_points(heart_pts))
            screen.blit(heart, (0, 0))
            name_font = pygame.font.SysFont("serif", 30, italic=True, bold=True)
            for i, name in enumerate(NAMES):
                if not name:
                    continue
                img = name_font.render(name, True, (255, 245, 250))
                img.set_alpha(int(255 * fill))
                screen.blit(img, ((WIDTH - img.get_width()) // 2, 168 + i * 38))

        # Quote, word by word.
        words = " ".join(QUOTE).split()
        shown = max(0, min(len(words), int((now - 1.8) / 1.05) + 1)) if now > 1.8 else 0
        lines, line = [], ""
        for word in words[:shown]:
            if len(line + word) > 22:
                lines.append(line.strip())
                line = ""
            line += word + " "
        if line.strip():
            lines.append(line.strip())
        for i, text in enumerate(lines):
            img = font.render(text, True, (247, 234, 242))
            screen.blit(img, ((WIDTH - img.get_width()) // 2, 70 + i * 46))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
