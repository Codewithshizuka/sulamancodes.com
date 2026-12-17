# Love Letter Envelope
# Change NAME below to personalise the letter, then run:
#   python love_letter.py
import turtle, time, math

NAME = "Emma"          # <-- write her name here

s = turtle.Screen()
s.setup(800, 600)
s.bgcolor("#fff3e2")
s.tracer(0)            # draw each frame in one go (no trails)
t = turtle.Turtle()
t.speed(0); t.hideturtle()

def rect(x, y, w, h, c):
    t.penup(); t.goto(x, y)
    t.pendown(); t.color(c)
    t.begin_fill()
    for side in (w, h, w, h):
        t.forward(side); t.left(90)
    t.end_fill()
    t.penup()

def poly(points, c):
    t.penup(); t.goto(points[0])
    t.color(c); t.begin_fill()
    for p in points[1:]:
        t.goto(p)
    t.goto(points[0])
    t.end_fill()

def heart(x, y, size, c):
    pts = []
    for i in range(60):
        a = math.radians(i * 6)
        px = 16 * math.sin(a) ** 3
        py = 13 * math.cos(a)
        py -= 5 * math.cos(2 * a)
        py -= 2 * math.cos(3 * a)
        py -= math.cos(4 * a)
        pts.append((x + px * size, y + py * size))
    t.penup(); t.goto(pts[0])
    t.color(c); t.begin_fill()
    for p in pts:
        t.goto(p)
    t.end_fill()

def write(msg, y, size, c):
    t.penup(); t.goto(0, y)
    t.color(c)
    t.write(msg, align="center",
            font=("Georgia", size, "italic"))

# Envelope: x -220..220, y -200..40. The letter rises BEHIND the
# envelope front, so it comes out of the envelope instead of
# floating on top of it.
def envelope_front():
    rect(-220, -200, 440, 240, "#f2b98a")
    poly([(-220, -200), (-220, 40), (0, -80)], "#eaa873")
    poly([(220, -200), (220, 40), (0, -80)], "#eaa873")
    poly([(-220, -200), (220, -200), (0, -80)], "#f6c491")
    heart(0, -95, 1.6, "#d9384e")

def letter(bottom):
    rect(-180, bottom, 360, 320, "#fffaf0")
    heart(0, bottom + 258, 1.5, "#d9384e")
    write(f"For {NAME},", bottom + 213, 19, "#8a4b2a")
    write("who makes ordinary days", bottom + 176, 17, "#8a4b2a")
    write("feel special", bottom + 142, 17, "#d9384e")
    write("- always yours", bottom + 108, 15, "#8a4b2a")

# Sealed envelope
envelope_front()
poly([(-220, 40), (220, 40), (0, -80)], "#eaa873")
heart(0, -95, 1.6, "#d9384e")
s.update()
time.sleep(1)

# Letter rises out of the envelope
for bottom in range(-180, -59, 8):
    t.clear()
    letter(bottom)       # letter first...
    envelope_front()     # ...envelope front over its lower half
    s.update()
    time.sleep(0.08)

turtle.done()
