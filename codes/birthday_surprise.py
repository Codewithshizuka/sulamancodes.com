import pygame
import math, random

NAME = "Emma"   # <-- EDIT HERE: her name
WIDTH, HEIGHT = 540, 960
FPS = 60
PINK = (255, 106, 169)
GOLD = (255, 201, 71)

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont("georgia", 56)

random.seed(14)
balloons = []
for i in range(9):
    balloons.append([70 + i*50, 700,
        random.choice([PINK, GOLD, (120,220,255),
                       (183,139,255)])])
confetti = [(random.randint(30,510),
             random.randint(-200,300),
             random.choice([PINK, GOLD,
                            (125,255,176)]))
            for _ in range(90)]

start = pygame.time.get_ticks()
running = True
while running:
    now = (pygame.time.get_ticks()-start) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((16, 8, 34))
    open_p = min(1, max(0, (now-5) / 2.5))
    # gift box + lid flying off
    pygame.draw.rect(screen, PINK, (170,620,200,170))
    pygame.draw.rect(screen, GOLD, (255,620,30,170))
    lid_y = 575 - 330 * open_p
    pygame.draw.rect(screen, (214,51,110),
                     (155, lid_y, 230, 52))
    pygame.draw.rect(screen, GOLD, (255, lid_y, 30, 52))
    # balloons rise out of the box
    if open_p > 0.25:
        for i, b in enumerate(balloons):
            y = 640 - (now-5.6) * (46 + i*4)
            x = b[0] + 16 * math.sin(now*2 + i)
            if y > 90:
                pygame.draw.ellipse(screen, b[2],
                    (x-34, y-44, 68, 88))
                pygame.draw.line(screen, (220,220,235),
                    (x, y+44), (270, 625), 2)
    # confetti rain
    if now > 6:
        for i, (x, y, c) in enumerate(confetti):
            yy = (y + (now-6)*130) % 900
            pygame.draw.rect(screen, c, (x, yy, 9, 14))
    if now > 8:
        text = font.render("Happy Birthday, " + NAME,
                           True, (255,240,215))
        screen.blit(text, text.get_rect(center=(270,855)))
    pygame.display.flip()
    clock.tick(FPS)
