"""
Flowers That Never Die - blooming pink flowers
Sulaiman Codes

Run:  pip install pygame   then   python flowers.py
Edit NAME below to personalise it.
"""
import math
import random
import pygame

NAME = "My Love"          # <-- change this name
WIDTH, HEIGHT = 540, 960

PINKS = [(255, 93, 143), (255, 143, 171), (255, 179, 198),
         (255, 120, 140), (255, 160, 170)]
GOLD = (255, 205, 92)
LEAF = (86, 160, 92)


def petal(screen, cx, cy, length, width, angle, colour):
    """Draw one soft petal pointing away from the flower centre."""
    points = []
    for i in range(13):
        t = i / 12
        spread = math.sin(t * math.pi) * width
        along = t * length
        for side in (1, -1):
            a = angle + side * spread / max(length, 1)
            points.append((cx + math.cos(a) * along,
                           cy + math.sin(a) * along))
    pygame.draw.polygon(screen, colour, points)


def flower(screen, x, y, size, bloom, colour, sway):
    """Draw a flower that opens as bloom goes from 0 to 1."""
    if bloom <= 0:
        return
    # curved stem growing up from the bottom of the screen
    top_y = HEIGHT - (HEIGHT - y) * bloom
    points = [(x + math.sin((HEIGHT - yy) / 90 + sway) * 14, yy)
              for yy in range(HEIGHT, int(top_y), -14)]
    if len(points) > 1:
        pygame.draw.lines(screen, LEAF, False, points, 5)
    head_x = x + math.sin((HEIGHT - top_y) / 90 + sway) * 14
    # leaves
    for side in (-1, 1):
        lx = head_x + side * size * 0.7 * bloom
        ly = top_y + size * 1.4
        pygame.draw.ellipse(screen, LEAF,
                            (min(head_x, lx), ly, abs(lx - head_x) + 8, 16))
    # petals open one ring at a time
    for ring, scale in ((0, 1.0), (1, 0.62)):
        petals = 8 - ring * 2
        for i in range(petals):
            angle = i * math.tau / petals + ring * 0.4 + sway * 0.2
            petal(screen, head_x, top_y, size * scale * bloom,
                  size * 0.34 * bloom, angle,
                  colour if ring == 0 else tuple(
                      min(255, c + 35) for c in colour))
    pygame.draw.circle(screen, GOLD, (int(head_x), int(top_y)),
                       max(2, int(size * 0.22 * bloom)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Flowers That Never Die")
    clock = pygame.time.Clock()
    big = pygame.font.SysFont("georgia", 34, bold=True)
    small = pygame.font.SysFont("georgia", 22)

    random.seed(7)
    garden = [(random.randint(30, WIDTH - 30),
               random.randint(180, HEIGHT - 260),
               random.randint(34, 78),
               random.choice(PINKS),
               random.uniform(0, 6)) for _ in range(46)]
    petals = [[random.uniform(0, WIDTH), random.uniform(-HEIGHT, 0),
               random.uniform(0.6, 1.6)] for _ in range(60)]

    start = pygame.time.get_ticks()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        t = (pygame.time.get_ticks() - start) / 1000

        # warm night background, golden glow near the bottom
        for y in range(HEIGHT):
            k = y / HEIGHT
            pygame.draw.line(screen, (int(38 + 60 * k), int(18 + 26 * k),
                                      int(24 + 18 * k)), (0, y), (WIDTH, y))

        for i, (x, y, size, colour, sway) in enumerate(garden):
            bloom = max(0.0, min(1.0, (t - i * 0.16) / 1.6))
            flower(screen, x, y, size, bloom, colour,
                   sway + math.sin(t + i) * 0.05)

        # falling petals
        for p in petals:
            p[1] += p[2]
            p[0] += math.sin(t * 2 + p[1] / 60) * 0.6
            if p[1] > HEIGHT:
                p[1] = -10
            pygame.draw.ellipse(screen, (255, 179, 198),
                                (p[0], p[1], 9, 6))

        lines = ["Who needs real flowers",
                 "when I can code you flowers",
                 "that never die."]
        for i, line in enumerate(lines):
            if t > 3 + i * 1.6:
                text = big.render(line, True, (255, 240, 230))
                screen.blit(text, text.get_rect(
                    center=(WIDTH // 2, 120 + i * 46)))
        if t > 8.5:
            text = small.render(f"For you, {NAME}", True, GOLD)
            screen.blit(text, text.get_rect(center=(WIDTH // 2, 270)))

        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
