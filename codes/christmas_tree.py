# christmas_tree.py - Sulaiman Codes (Python Christmas Tree animation)
# Run:  pip install pygame
#       python christmas_tree.py
# Only edit NAME below. Keep the quote marks!

import pygame
import math, random

NAME = "Emma"   # <-- EDIT HERE: her name
WIDTH, HEIGHT = 540, 960
FPS = 60
GREEN = (24, 120, 70)
GOLD = (255, 201, 71)

pygame.init()
screen = pygame.display.set_mode(
    (WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont("georgia", 54)

def tree_tier(cx, top, half_w, h):
    return [(cx, top), (cx-half_w, top+h),
            (cx+half_w, top+h)]

def draw_star(cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi/2 + i * math.pi / 5
        rad = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rad*math.cos(a),
                    cy + rad*math.sin(a)))
    pygame.draw.polygon(screen, color, pts)

# ornaments + lights on the tiers
random.seed(5)
lights = []
for tier in range(4):
    top = 300 + tier * 95
    for i in range(14):
        spread = 70 + tier * 28
        x = 270 + random.randint(-spread, spread)
        y = top + random.randint(30, 105)
        colors = [(255,90,90),(255,210,90),
                  (120,220,255)]
        lights.append((x, y, random.choice(colors)))

start = pygame.time.get_ticks()
running = True
while running:
    now = (pygame.time.get_ticks()-start) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((6, 12, 30))
    for tier in range(4):
        pts = tree_tier(270, 280+tier*95,
                        95+tier*42, 150)
        pygame.draw.polygon(screen, GREEN, pts)
    pygame.draw.rect(screen, (110,72,40),
                     (248, 735, 44, 60))
    draw_star(270, 262, 34, GOLD)
    for i, (x, y, c) in enumerate(lights):
        glow = 0.5 + 0.5 * math.sin(now*3 + i)
        pygame.draw.circle(screen, c, (x, y), int(4+3*glow))
    text = font.render("Merry Christmas, " + NAME,
                       True, (255, 240, 210))
    screen.blit(text, text.get_rect(center=(270, 850)))
    pygame.display.flip()
    clock.tick(FPS)
