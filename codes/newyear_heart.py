import pygame
import math, random

NAME = "Emma"   # <-- EDIT HERE: her name
WIDTH, HEIGHT = 540, 960
FPS = 60
GOLD = (255, 201, 71)
PINK = (255, 105, 160)
CYAN = (110, 220, 255)
PURPLE = (190, 140, 255)
COLORS = [GOLD, PINK, CYAN, PURPLE, (255, 240, 200)]

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Happy New Year")
clock = pygame.time.Clock()
font_big = pygame.font.SysFont("georgia", 44, bold=True, italic=True)
font_small = pygame.font.SysFont("georgia", 26, italic=True)

# heart outline points (parametric curve)
def heart_point(t, scale):
    x = 16 * math.sin(t) ** 3
    y = (13 * math.cos(t) - 5 * math.cos(2 * t)
         - 2 * math.cos(3 * t) - math.cos(4 * t))
    return x * scale, -y * scale

heart = []
for i in range(420):
    t = i / 420 * math.tau
    x, y = heart_point(t, 11.5)
    heart.append((WIDTH // 2 + x, 400 + y,
                  random.uniform(0, math.tau)))

stars = [(random.randint(0, WIDTH), random.randint(0, 700),
          random.uniform(0.6, 2.0)) for _ in range(140)]

class Rocket:
    def __init__(self):
        self.x = random.randint(70, WIDTH - 70)
        self.y = HEIGHT - 90
        self.vy = random.uniform(-13, -10)
        self.target = random.randint(140, 380)
        self.color = random.choice(COLORS)
        self.sparks = []
        self.dead = False

    def explode(self):
        for _ in range(90):
            a = random.uniform(0, math.tau)
            s = random.uniform(1.2, 5.2)
            self.sparks.append([self.x, self.y,
                                math.cos(a) * s,
                                math.sin(a) * s,
                                random.randint(45, 85)])

    def update(self, surf):
        if not self.sparks and not self.dead:
            self.y += self.vy
            pygame.draw.circle(surf, (255, 230, 170),
                               (int(self.x), int(self.y)), 3)
            if self.y <= self.target:
                self.explode()
        alive = []
        for p in self.sparks:
            p[0] += p[2]; p[1] += p[3]
            p[3] += 0.045; p[2] *= 0.985
            p[4] -= 1
            if p[4] > 0:
                r = max(1, p[4] // 28)
                pygame.draw.circle(surf, self.color,
                                   (int(p[0]), int(p[1])), r)
                alive.append(p)
        self.sparks = alive
        if self.y <= self.target and not alive:
            self.dead = True

rockets = []
frame = 0
running = True
while running:
    now = frame / FPS
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    # night sky gradient
    for y in range(HEIGHT):
        c = (6 + y // 90, 10 + y // 70, 34 + y // 26)
        pygame.draw.line(screen, c, (0, y), (WIDTH, y))
    for x, y, r in stars:
        tw = 150 + int(90 * math.sin(now * 2 + x))
        pygame.draw.circle(screen, (tw, tw, 255), (x, y), int(r))
    # fireworks
    if frame % 55 == 0 and now > 2:
        rockets.append(Rocket())
    rockets = [r for r in rockets if not r.dead]
    for r in rockets:
        r.update(screen)
    # glowing particle heart, gently beating
    beat = 1 + 0.045 * math.sin(now * 3.4)
    reveal = min(1.0, now / 5)
    for i, (x, y, ph) in enumerate(heart):
        if i / len(heart) > reveal:
            continue
        cx = WIDTH // 2 + (x - WIDTH // 2) * beat
        cy = 400 + (y - 400) * beat
        glow = 0.6 + 0.4 * math.sin(now * 4 + ph)
        col = tuple(int(c * glow) for c in
                    (PINK if i % 3 else GOLD))
        pygame.draw.circle(screen, col, (int(cx), int(cy)), 3)
    # message
    if now > 6:
        line = font_small.render("One year ends...",
                                 True, (255, 244, 224))
        screen.blit(line, line.get_rect(center=(WIDTH // 2, 150)))
    if now > 9:
        line = font_small.render("my wish stays the same.",
                                 True, (255, 214, 232))
        screen.blit(line, line.get_rect(center=(WIDTH // 2, 195)))
    if now > 13:
        text = font_big.render(f"Happy New Year, {NAME}",
                               True, GOLD)
        screen.blit(text, text.get_rect(center=(WIDTH // 2, 730)))
    pygame.display.flip()
    clock.tick(FPS)
    frame += 1

pygame.quit()
