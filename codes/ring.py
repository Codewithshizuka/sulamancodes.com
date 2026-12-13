import pygame
import math, random

NAME = "Emma"   # <-- EDIT HERE: her name
WIDTH, HEIGHT = 540, 960
FPS = 60
GOLD = (255, 201, 71)
DIAMOND = (190, 235, 255)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont("georgia", 58)

random.seed(21)
sparkles = [(random.randint(60,480),
             random.randint(180,620))
            for _ in range(70)]

def draw_ring(cx, cy, r):
    pygame.draw.circle(screen, GOLD, (cx,cy), r, 13)
    # diamond: crown + point
    pts = [(cx-r//2, cy-r-6), (cx-r//4, cy-r-52),
           (cx+r//4, cy-r-52), (cx+r//2, cy-r-6),
           (cx, cy-r+42)]
    pygame.draw.polygon(screen, DIAMOND, pts)
    pygame.draw.lines(screen, (255,255,255), True, pts, 3)

start = pygame.time.get_ticks()
running = True
while running:
    now = (pygame.time.get_ticks()-start) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((10, 8, 30))
    open_p = min(1, max(0, (now-4.5) / 2.6))
    # velvet box base
    pygame.draw.rect(screen, (122,18,52), (140,610,260,150))
    pygame.draw.rect(screen, (160,28,70), (140,610,260,34))
    # lid rotates open behind the ring
    lid_h = int(150 * (1-open_p)) + 18
    pygame.draw.rect(screen, (150,24,64),
                     (140, 610-lid_h, 260, lid_h))
    # ring rises and glows
    if open_p > 0.15:
        ry = 610 - 150 * open_p
        draw_ring(270, int(ry), 74)
        for i, (x, y) in enumerate(sparkles):
            tw = 0.5 + 0.5 * math.sin(now*5 + i*1.7)
            if tw > 0.72:
                pygame.draw.circle(screen, (255,250,220),
                                   (x, y), int(2+3*tw))
    if now > 8.5:
        text = font.render("She said YES, " + NAME,
                           True, (255,240,215))
        screen.blit(text, text.get_rect(center=(270,845)))
    pygame.display.flip()
    clock.tick(FPS)
