import pygame
import math, random

NAME_1 = "Emma"   # <-- EDIT HERE
NAME_2 = "Liam"   # <-- EDIT HERE
WIDTH, HEIGHT = 540, 960
FPS = 60

pygame.init()
screen = pygame.display.set_mode(
    (WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.SysFont("georgia", 48)

random.seed(9)
snow = [(random.randint(90,450),
         random.randint(120,640),
         random.uniform(0.4,1.4)) for _ in range(110)]

def person(cx, ground, h, color, dress=False):
    head_r = h // 9
    pygame.draw.circle(screen, (245,205,180),
                       (cx, ground-h+head_r), head_r)
    if dress:
        pts = [(cx, ground-h+head_r*2),
               (cx-h//4, ground), (cx+h//4, ground)]
        pygame.draw.polygon(screen, color, pts)
    else:
        pygame.draw.rect(screen, color,
            (cx-h//7, ground-h+head_r*2, h//3, h-head_r*2))

start = pygame.time.get_ticks()
running = True
while running:
    now = (pygame.time.get_ticks()-start) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill((8, 14, 36))
    # glass globe
    pygame.draw.circle(screen, (190,225,255),
                       (270,400), 235, 4)
    pygame.draw.ellipse(screen, (240,248,255),
                        (120,560,300,90))
    # little tree + couple inside
    pygame.draw.polygon(screen, (24,120,70),
        [(185,430),(140,560),(230,560)])
    person(300, 610, 190, (40,50,90))
    person(368, 610, 178, (200,60,90), dress=True)
    # falling snow inside the globe
    for i, (x, y, sp) in enumerate(snow):
        yy = 140 + (y + now*38*sp) % 480
        xx = x + 12 * math.sin(now + i)
        if (xx-270)**2 + (yy-400)**2 < 225**2:
            pygame.draw.circle(screen, (255,255,255),
                               (int(xx), int(yy)), 3)
    # wooden base + names
    pygame.draw.rect(screen, (120,72,40),
                     (140,640,260,54))
    text = font.render(NAME_1 + "  &  " + NAME_2,
                       True, (255,240,210))
    screen.blit(text, text.get_rect(center=(270, 770)))
    pygame.display.flip()
    clock.tick(FPS)
