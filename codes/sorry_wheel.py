"""
100 Ways to Say Sorry - rotating apology wheel
Sulaiman Codes

Run:  pip install pygame   then   python sorry_wheel.py
Edit NAME below to personalise it.
"""
import math
import random
import pygame

NAME = "My Love"          # <-- change this name
WIDTH, HEIGHT = 540, 960

PHRASES = [
    "I'm sorry",
    'Forgive me, please',
    'I was wrong',
    'My heart is sorry',
    "Please don't be angry",
    'I miss your smile',
    'Sorry for hurting you',
    'You mean everything',
    'I regret my words',
    'Please give me a chance',
    "I'm truly sorry",
    'Sorry, my love',
    'I never meant it',
    'Your tears hurt me',
    'Please forgive me',
    'I made a mistake',
    'Sorry from my heart',
    'You deserve better',
    'I will do better',
    'Please talk to me',
    "I'm sorry, jaan",
    "Don't stay upset",
    'I feel so guilty',
    'Sorry for the pain',
    'You are my world',
    'I was careless',
    'Please smile again',
    'My apology is real',
    'Sorry a thousand times',
    'I need your forgiveness',
    'I hurt you, sorry',
    'Please hear my heart',
    'I promise to change',
    'Sorry for being rude',
    'You are precious to me',
    'I regret everything',
    "Please don't leave me",
    'Sorry for my silence',
    'Your happiness matters',
    'I am ashamed',
    'Forgive my mistake',
    'Sorry, sweetheart',
    'I love you, sorry',
    'Please accept my sorry',
    'I broke your trust, sorry',
    'My words were wrong',
    'Sorry for the distance',
    'You deserve my best',
    'I will listen now',
    'Please come back',
    "I'm sorry, always",
    'Sorry for yesterday',
    'I miss us',
    'Your anger is fair',
    'Please let me fix it',
    'I chose wrong words',
    'Sorry for doubting you',
    'You are my peace',
    'I feel your pain',
    'Please forgive my heart',
    'Sorry without excuses',
    'I should have understood',
    'You matter the most',
    'My sorry is sincere',
    'Please hold my hand again',
    'I was foolish, sorry',
    'Sorry for making you cry',
    'Your love is my home',
    'I will never repeat it',
    'Please give us time',
    "I'm sorry, my dear",
    'Sorry for the misunderstanding',
    'I respect your feelings',
    'You are worth every effort',
    "Please don't close your heart",
    'I regret hurting you',
    'Sorry, a hundred times',
    'My heart says sorry',
    'Please believe me',
    'I will prove my change',
    'Sorry for my temper',
    'You deserve softness',
    'I miss your voice',
    'Please forgive and stay',
    'I am sorry, truly',
    'Sorry for being late',
    'Your smile is my wish',
    'I failed you, sorry',
    'Please let love win',
    'I carry this regret',
    'Sorry, from my soul',
    'You are my favourite person',
    'I will be patient now',
    'Please accept my heart',
    'Forgive me, my love',
    'Sorry, today and always',
    'I love you more than pride',
    'Please, one more chance',
    "I'm sorry — forever yours",
    '100 ways, one heart: sorry',
]


def gradient_color(t):
    """Gold -> coral -> pink -> cream (warm night palette, no purple)."""
    stops = [(245, 197, 66), (255, 150, 100), (255, 92, 140), (255, 214, 170)]
    t = max(0.0, min(0.999, t)) * (len(stops) - 1)
    i = int(t)
    f = t - i
    a, b = stops[i], stops[i + 1]
    return tuple(int(a[c] + (b[c] - a[c]) * f) for c in range(3))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("100 Ways to Say Sorry")
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("georgia", 40, bold=True)
    center_font = pygame.font.SysFont("georgia", 30, bold=True)
    small_font = pygame.font.SysFont("arial", 15, bold=True)
    stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT),
              random.randint(1, 3)) for _ in range(140)]
    angle = 0.0
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        angle += 0.35                      # wheel rotation speed
        # background gradient
        for y in range(HEIGHT):
            pygame.draw.line(screen, gradient_color(y / HEIGHT * 0.85),
                             (0, y), (WIDTH, y))
        for x, y, r in stars:
            pygame.draw.circle(screen, (255, 255, 255), (x, y), r)
        title = title_font.render("100 Ways to Say Sorry", True, (255, 240, 200))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))
        name = small_font.render(f"for {NAME}", True, (255, 255, 255))
        screen.blit(name, name.get_rect(center=(WIDTH // 2, 125)))

        cx, cy, radius = WIDTH // 2, 540, 225
        for i, phrase in enumerate(PHRASES):
            a = math.radians(angle + i * 3.6)
            x = cx + math.cos(a) * radius
            y = cy + math.sin(a) * radius
            color = gradient_color(i / len(PHRASES))
            pygame.draw.line(screen, color, (cx, cy), (x, y), 2)
            pygame.draw.circle(screen, color, (int(x), int(y)), 4)

        pygame.draw.circle(screen, (10, 32, 62), (cx, cy), 118)
        pygame.draw.circle(screen, (245, 197, 66), (cx, cy), 118, 4)
        current = int(angle / 3.6) % len(PHRASES)
        words, lines, line = PHRASES[current].split(), [], ""
        for word in words:
            if len(line + " " + word) > 16:
                lines.append(line); line = word
            else:
                line = (line + " " + word).strip()
        if line:
            lines.append(line)
        for j, text in enumerate(lines):
            img = center_font.render(text, True, (255, 255, 255))
            screen.blit(img, img.get_rect(
                center=(cx, cy - 20 + j * 36 - (len(lines) - 1) * 18)))
        counter = small_font.render(f"{current + 1} / 100", True, (245, 197, 66))
        screen.blit(counter, counter.get_rect(center=(cx, cy + 72)))
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    main()
