# Anniversary Days Counter
import turtle, math, time

NAME1 = "Emma"
NAME2 = "Liam"
DAYS = 1095          # your days together

s = turtle.Screen()
s.setup(800, 600)
s.bgcolor("#fff3e0")
s.tracer(0)            # draw each frame in one go (smooth counting)
t = turtle.Turtle()
t.speed(0); t.hideturtle()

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

def write(msg, x, y, size, c):
    t.penup(); t.goto(x, y)
    t.color(c)
    t.write(msg, align="center",
            font=("Georgia", size, "bold"))

# counter counts up to your days
for day in range(0, DAYS + 1, 15):
    t.clear()
    write("DAYS WITH YOU", 0, 150, 22, "#c2432b")
    heart(0, 40, 8.5, "#e4572e")
    write(f"{day:,}", 0, -10, 64, "#ffffff")
    write("days", 0, -55, 20, "#ffe3c2")
    s.update()
    time.sleep(0.05)

t.clear()
write("DAYS WITH YOU", 0, 150, 22, "#c2432b")
heart(0, 40, 8.5, "#d9384e")
write(f"{DAYS:,}", 0, -10, 64, "#ffffff")
write("days", 0, -55, 20, "#ffe3c2")
write(f"{NAME1} + {NAME2}", 0, -142, 26, "#8a4b2a")
write("and every day, I choose you",
      0, -186, 17, "#c2432b")
s.update()

turtle.done()
