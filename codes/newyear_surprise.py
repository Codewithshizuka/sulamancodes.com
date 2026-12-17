# 12 AM New Year Surprise
import turtle, math, random, time

NAME = "Emma"

s = turtle.Screen()
s.setup(800, 600)
s.bgcolor("#06333a")
t = turtle.Turtle()
t.speed(0); t.hideturtle()
t.penup()

def write(msg, x, y, size, c):
    t.goto(x, y); t.color(c)
    t.write(msg, align="center",
            font=("Georgia", size, "bold"))

def firework(x, y, c):
    for i in range(28):
        a = math.radians(i * 360 / 28)
        for r in (30, 55, 80):
            px = x + r * math.cos(a)
            py = y + r * math.sin(a)
            t.goto(px, py)
            t.dot(6, c)

# countdown to midnight
for sec in range(52, 60):
    t.clear()
    write(f"11:59:{sec} PM", 0, 20, 54, "#ffd166")
    write("wait for it...", 0, -40, 18, "#bfe8e2")
    time.sleep(0.7)

t.clear()
colors = ["#ffd166", "#ff7f6b", "#7fe7dc"]
for i in range(7):
    x = random.randint(-320, 320)
    y = random.randint(120, 240)
    firework(x, y, random.choice(colors))
    time.sleep(0.3)

write("12:00 AM", 0, 90, 60, "#ffd166")

write(f"Happy New Year, {NAME}",
      0, -90, 30, "#ffffff")
write("every year, I choose you",
      0, -140, 18, "#ffd166")

turtle.done()
