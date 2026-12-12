"""Glowing heart - a small Pygame animation.

Run:  pip install pygame
      python heart.py

Edit only the lines in the EDIT HERE section below, save with Ctrl+S,
then run the file again. Names are empty by default (no names shown);
write your names in NAME_1 / NAME_2 only if you want them inside the heart.
"""

import math
import random

import pygame

# ================= EDIT HERE =================
NAME_1 = ""   # write your name here (leave empty for no name)
NAME_2 = ""   # write your name here (leave empty for no name)
QUOTE_LINE_1 = "Some feelings"
QUOTE_LINE_2 = "are written in code."
HEART_COLOR_1 = (255, 106, 169)   # pink
HEART_COLOR_2 = (145, 95, 255)    # purple
BACKGROUND_COLOR = (0, 0, 0)      # black
# =============================================

WIDTH, HEIGHT = 540, 960
FPS = 60
TRACE_END = 7.0
FILL_END = 11.0


def ease_out(x):
    return 1 - (1 - x) ** 3


def blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def heart_points(scale=13.5, cx=WIDTH // 2, cy=380):
    """Points on a classic parametric heart curve."""
    points = []
    for i in range(361):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        points.append((cx + x * scale, cy - y * scale))
    return points


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("heart.py")
    clock = pygame.time.Clock()
    name_font = pygame.font.SysFont("georgia", 44, italic=True)
    quote_font = pygame.font.SysFont("georgia", 30, italic=True)
    points = heart_points()
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT),
              random.uniform(0, 6.28)) for _ in range(90)]
    start = pygame.time.get_ticks()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        elapsed = (pygame.time.get_ticks() - start) / 1000.0
        screen.fill(BACKGROUND_COLOR)

        for x, y, phase in stars:
            glow = 90 + int(70 * (0.5 + 0.5 * math.sin(elapsed * 2 + phase)))
            pygame.draw.circle(screen, (glow, glow, glow), (x, y), 2)

        # Trace the heart outline with a glowing line.
        trace = min(1.0, elapsed / TRACE_END)
        count = max(2, int(len(points) * ease_out(trace)))
        for i in range(count - 1):
            color = blend(HEART_COLOR_1, HEART_COLOR_2, i / len(points))
            pygame.draw.line(screen, color, points[i], points[i + 1], 5)
        if trace < 1.0:
            pygame.draw.circle(screen, (255, 255, 255), points[count - 1], 7)

        # Fill the heart once the outline is complete, with a soft pulse.
        if elapsed > TRACE_END:
            fill = min(1.0, (elapsed - TRACE_END) / (FILL_END - TRACE_END))
            pulse = 1.0 + 0.02 * math.sin(elapsed * 3.2) if fill >= 1 else 1.0
            cx, cy = WIDTH // 2, 380
            scaled = [(cx + (x - cx) * pulse, cy + (y - cy) * pulse)
                      for x, y in points]
            layer = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(layer, (*HEART_COLOR_1, int(190 * fill)), scaled)
            screen.blit(layer, (0, 0))
            pygame.draw.lines(screen, HEART_COLOR_2, True, scaled, 4)

        # Names fade in inside the heart.
        if elapsed > FILL_END - 1.5:
            alpha = min(255, int(255 * (elapsed - (FILL_END - 1.5)) / 1.5))
            for name, y in ((NAME_1, 330), (NAME_2, 392)):
                if not name:
                    continue
                text = name_font.render(name, True, (255, 255, 255))
                text.set_alpha(alpha)
                screen.blit(text, text.get_rect(center=(WIDTH // 2, y)))

        # Quote fades in below the heart.
        if elapsed > FILL_END:
            alpha = min(255, int(255 * (elapsed - FILL_END) / 1.5))
            for line, y in ((QUOTE_LINE_1, 700), (QUOTE_LINE_2, 745)):
                text = quote_font.render(line, True, (235, 220, 235))
                text.set_alpha(alpha)
                screen.blit(text, text.get_rect(center=(WIDTH // 2, y)))

        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()


if __name__ == "__main__":
    main()
