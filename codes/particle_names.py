"""
Particle Names - your name, written in flying particles.

The name is NOT drawn as normal text. The word is rendered once on a
hidden surface, its pixels are sampled, and every particle flies to
one of those pixel positions - so the particles themselves form the
letters.

Change NAME below to any name and run again.
Install pygame first:  pip install pygame
Run:                   python particle_names.py
Save a picture:        python particle_names.py --screenshot name.png
"""

import math
import random
import sys

import pygame

# ---------------------------------------------------------------- settings
NAME = "Emma"          # <-- write any name here
SHOW_HEART = True      # small particle heart under the name

WIDTH, HEIGHT = 960, 640
BACKGROUND_TOP = (4, 38, 46)       # deep teal
BACKGROUND_BOTTOM = (9, 74, 82)
COLORS = [
    (255, 209, 102),   # gold
    (255, 127, 107),   # coral
    (127, 231, 220),   # mint
    (255, 243, 214),   # warm white
]
MAX_PARTICLES = 5200


# ------------------------------------------------------------------- targets
def text_targets(text):
    """Sample the pixels of the rendered word and return target points.

    The rendered word itself is never shown on screen - only the
    positions of its pixels are used, one per particle.
    """
    # Pick a font size that fits the window width.
    size = 240
    while size > 40:
        font = pygame.font.SysFont("arial", size, bold=True)
        if font.size(text)[0] <= WIDTH - 140:
            break
        size -= 10

    word = font.render(text, True, (255, 255, 255))
    w, h = word.get_size()
    left = (WIDTH - w) // 2
    top = (HEIGHT - h) // 2 - (60 if SHOW_HEART else 0)

    points = []
    step = 4  # sample every 4th pixel: dense enough to read, light to run
    for y in range(0, h, step):
        for x in range(0, w, step):
            if word.get_at((x, y)).a > 128:   # this pixel is part of a letter
                points.append((left + x, top + y))
    return points


def heart_targets(cx, cy, scale=7.5, count=420):
    """Points along a heart curve, for the small heart under the name."""
    points = []
    for i in range(count):
        t = 2 * math.pi * i / count
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        points.append((cx + x * scale, cy - y * scale))
    return points


# ------------------------------------------------------------------ particle
class Particle:
    __slots__ = ("x", "y", "vx", "vy", "tx", "ty", "color", "radius", "phase")

    def __init__(self, tx, ty):
        # Start scattered all over the screen, then fly to the target.
        self.x = random.uniform(0, WIDTH)
        self.y = random.uniform(0, HEIGHT)
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.tx, self.ty = tx, ty
        self.color = random.choice(COLORS)
        self.radius = random.choice((2, 2, 3, 3, 4))
        self.phase = random.uniform(0, math.tau)

    def update(self, time_s, mouse):
        # Spring towards the target with damping, so particles glide in
        # and settle instead of snapping into place.
        self.vx += (self.tx - self.x) * 0.012
        self.vy += (self.ty - self.y) * 0.012
        self.vx *= 0.86
        self.vy *= 0.86

        # Moving the mouse gently pushes nearby particles away.
        if mouse is not None:
            dx, dy = self.x - mouse[0], self.y - mouse[1]
            dist_sq = dx * dx + dy * dy
            if 0 < dist_sq < 90 ** 2:
                dist = math.sqrt(dist_sq)
                push = (90 - dist) / 90 * 1.6
                self.vx += dx / dist * push
                self.vy += dy / dist * push

        self.x += self.vx
        self.y += self.vy

    def draw(self, surface, time_s):
        # Tiny twinkle so the finished name still feels alive.
        twinkle = 0.75 + 0.25 * math.sin(time_s * 3 + self.phase)
        color = tuple(int(c * twinkle) for c in self.color)
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)),
                           self.radius)


# ---------------------------------------------------------------------- main
def make_background():
    bg = pygame.Surface((WIDTH, HEIGHT))
    for y in range(HEIGHT):
        t = y / HEIGHT
        color = tuple(int(BACKGROUND_TOP[i] + (BACKGROUND_BOTTOM[i]
                                               - BACKGROUND_TOP[i]) * t)
                      for i in range(3))
        pygame.draw.line(bg, color, (0, y), (WIDTH, y))
    # A few quiet stars behind the name.
    for _ in range(140):
        x, y = random.uniform(0, WIDTH), random.uniform(0, HEIGHT)
        shade = random.randint(70, 150)
        pygame.draw.circle(bg, (shade, shade, shade - 20), (int(x), int(y)), 1)
    return bg


def build_particles():
    targets = text_targets(NAME)
    if SHOW_HEART:
        targets += heart_targets(WIDTH // 2, HEIGHT - 150, scale=6.2)
    if len(targets) > MAX_PARTICLES:
        targets = random.sample(targets, MAX_PARTICLES)
    return [Particle(tx, ty) for tx, ty in targets]


def main():
    screenshot = None
    if "--screenshot" in sys.argv:
        index = sys.argv.index("--screenshot")
        screenshot = sys.argv[index + 1] if index + 1 < len(sys.argv) \
            else "particle_name.png"
        random.seed(7)  # same picture every time in screenshot mode

    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(f"{NAME} in particles")
    clock = pygame.time.Clock()
    background = make_background()
    particles = build_particles()

    frame = 0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        time_s = frame / 60
        mouse = None if screenshot else pygame.mouse.get_pos()
        screen.blit(background, (0, 0))
        for particle in particles:
            particle.update(time_s, mouse)
            particle.draw(screen, time_s)
        pygame.display.flip()
        frame += 1

        if screenshot and frame >= 300:   # let every particle settle first
            pygame.image.save(screen, screenshot)
            print(f"Saved {screenshot} with {len(particles)} particles "
                  f"forming '{NAME}'")
            running = False
        else:
            clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
