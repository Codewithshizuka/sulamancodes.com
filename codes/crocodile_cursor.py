"""
Crocodile Cursor - Sulaiman Codes
A glowing crocodile that lives in your cursor.
Move your mouse: the crocodile follows it, opens its jaw
near hearts and snaps them up.

Run:  pip install pygame   then   python crocodile_cursor.py
"""
import math
import random
import pygame

W, H = 540, 960
SEGMENTS = 26          # spine points, head to tail tip
SEG_LEN = 13           # distance kept between spine points
BG = (6, 18, 14)
GREEN = (64, 224, 130)
DARK_GREEN = (18, 110, 62)
BELLY = (190, 242, 200)
PINK = (255, 92, 138)


def body_width(i):
    """Tapered body: wide at shoulders, thin at tail."""
    t = i / SEGMENTS
    return 34 * math.sin(math.pi * (0.12 + 0.72 * t)) * (1 - 0.55 * t) + 3


class Crocodile:
    def __init__(self):
        self.spine = [(W // 2, H // 2 + i * SEG_LEN) for i in range(SEGMENTS)]
        self.jaw = 0.0          # 0 closed, 1 fully open
        self.eaten = 0
        self.walk = 0.0

    def update(self, target, hearts):
        head = pygame.math.Vector2(self.spine[0])
        goal = pygame.math.Vector2(target)
        # head chases the cursor with smooth physics (never teleports)
        head += (goal - head) * 0.085
        self.spine[0] = (head.x, head.y)
        # every other point is pulled behind the one in front of it
        for i in range(1, SEGMENTS):
            prev = pygame.math.Vector2(self.spine[i - 1])
            cur = pygame.math.Vector2(self.spine[i])
            d = cur - prev
            if d.length() > 0:
                cur = prev + d.normalize() * SEG_LEN
            self.spine[i] = (cur.x, cur.y)
        self.walk += 0.22
        # jaw opens when a heart is close, snaps shut to eat it
        near = [h for h in hearts if head.distance_to(h) < 120]
        self.jaw += ((1.0 if near else 0.15) - self.jaw) * 0.18
        for h in list(hearts):
            if head.distance_to(h) < 46:
                hearts.remove(h)
                self.eaten += 1
                self.jaw = 0.0

    def draw(self, surf):
        pts = [pygame.math.Vector2(p) for p in self.spine]
        # legs (two pairs, paddling as it swims after the cursor)
        for idx in (4, 15):
            side = pygame.math.Vector2(pts[idx] - pts[idx + 1]).rotate(90).normalize()
            for s in (-1, 1):
                swing = math.sin(self.walk + idx + (0 if s > 0 else math.pi)) * 16
                foot = pts[idx] + side * s * 52 + pygame.math.Vector2(swing, swing * 0.4)
                pygame.draw.line(surf, DARK_GREEN, pts[idx], foot, 13)
                pygame.draw.circle(surf, GREEN, foot, 10)
        # body: tapered polygon along the spine
        left, right = [], []
        for i, p in enumerate(pts):
            nxt = pts[min(i + 1, SEGMENTS - 1)]
            side = pygame.math.Vector2(p - nxt)
            side = side.rotate(90).normalize() if side.length() else pygame.math.Vector2(1, 0)
            w = body_width(i)
            left.append(p + side * w)
            right.append(p - side * w)
        pygame.draw.polygon(surf, DARK_GREEN, left + right[::-1])
        pygame.draw.lines(surf, GREEN, False, pts, 5)
        # back ridges
        for i in range(2, SEGMENTS - 2, 2):
            pygame.draw.circle(surf, GREEN, pts[i], max(3, int(body_width(i) * 0.28)))
        # head with opening jaw + teeth + eyes
        head = pts[0]
        fwd = pygame.math.Vector2(head - pts[2]).normalize()
        side = fwd.rotate(90)
        for s in (-1, 1):
            jaw_dir = fwd.rotate(s * (10 + 26 * self.jaw))
            tip = head + jaw_dir * 78
            base = head + side * s * 26
            pygame.draw.polygon(surf, DARK_GREEN, [base, tip, head + fwd * 18])
            for k in range(1, 6):  # teeth
                tp = base.lerp(tip, k / 6)
                pygame.draw.polygon(surf, (245, 255, 245),
                                    [tp, tp + fwd * 9, tp - side * s * 7])
            eye = head + side * s * 24 - fwd * 6
            pygame.draw.circle(surf, (255, 220, 90), eye, 11)
            pygame.draw.circle(surf, (10, 10, 10), eye + fwd * 3, 5)


def draw_heart(surf, pos, r):
    x, y = pos
    pygame.draw.circle(surf, PINK, (x - r * 0.55, y - r * 0.3), r * 0.62)
    pygame.draw.circle(surf, PINK, (x + r * 0.55, y - r * 0.3), r * 0.62)
    pygame.draw.polygon(surf, PINK,
                        [(x - r * 1.05, y), (x + r * 1.05, y), (x, y + r * 1.35)])


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Crocodile Cursor - Sulaiman Codes")
    clock = pygame.time.Clock()
    croc = Crocodile()
    hearts = [(random.randint(60, W - 60), random.randint(120, H - 120))
              for _ in range(6)]
    font = pygame.font.SysFont("arial", 30, bold=True)
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        if len(hearts) < 6 and random.random() < 0.02:
            hearts.append((random.randint(60, W - 60),
                           random.randint(120, H - 120)))
        croc.update(pygame.mouse.get_pos(), hearts)
        screen.fill(BG)
        for h in hearts:
            draw_heart(screen, h, 16)
        croc.draw(screen)
        screen.blit(font.render(f"Hearts eaten: {croc.eaten}", True,
                                (220, 255, 230)), (24, 24))
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
