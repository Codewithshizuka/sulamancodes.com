# flower.py - Sulaiman Codes (Python Flower animation)
# Run:  python flower.py        (no extra install needed - uses tkinter)
# Only edit the lines at the top. Keep the quote marks!

# ===== EDIT HERE =====
NAME = "Emma"
MESSAGE = "A flower for you"
PETAL_COLOR = "#ff6b9d"    # petal colour
PETAL_COLOR_2 = "#ffd166"  # second petal colour
CENTER_COLOR = "#fff3b0"
TEXT_SIZE = 40
SPEED = 1.0                # 1.0 normal, 2.0 faster, 0.5 slower
# ===== STOP EDITING HERE =====

import math
import tkinter as tk

root = tk.Tk()
root.title("Python Flower")
c = tk.Canvas(root, width=900, height=700, bg="#1b1035", highlightthickness=0)
c.pack()

CX, CY = 450, 300
frame = [0]


def petal(angle, length, width, color):
    """Draw one petal pointing out from the flower centre."""
    tip_x = CX + math.cos(angle) * length
    tip_y = CY + math.sin(angle) * length
    side = angle + math.pi / 2
    left_x = CX + math.cos(angle) * length * 0.45 + math.cos(side) * width
    left_y = CY + math.sin(angle) * length * 0.45 + math.sin(side) * width
    right_x = CX + math.cos(angle) * length * 0.45 - math.cos(side) * width
    right_y = CY + math.sin(angle) * length * 0.45 - math.sin(side) * width
    c.create_polygon(CX, CY, left_x, left_y, tip_x, tip_y, right_x, right_y,
                     fill=color, outline="", smooth=True, tags="flower")


def draw():
    c.delete("flower")
    frame[0] += 1
    t = frame[0] * 0.02 * SPEED
    # Bloom: petals grow in, then gently breathe / sway.
    grow = min(1.0, frame[0] / 90)
    breathe = 1 + 0.04 * math.sin(t * 2)
    # Stem and leaf
    sway = 12 * math.sin(t)
    c.create_line(CX, CY + 30, CX + sway, 600, fill="#2e9e5b", width=10,
                  tags="flower")
    c.create_oval(CX + sway - 90, 500, CX + sway + 10, 545,
                  fill="#2e9e5b", outline="", tags="flower")
    # Two rings of petals, slowly rotating
    for ring, (count, length, width, color) in enumerate([
            (12, 175, 52, PETAL_COLOR),
            (12, 120, 40, PETAL_COLOR_2)]):
        for i in range(count):
            angle = (i / count) * math.tau + t * 0.25 + ring * 0.26
            petal(angle, length * grow * breathe, width * grow, color)
    # Centre
    r = 46 * grow
    c.create_oval(CX - r, CY - r, CX + r, CY + r, fill=CENTER_COLOR,
                  outline="", tags="flower")
    # Message + name fade in after the bloom
    if frame[0] > 80:
        c.create_text(450, 625, text=MESSAGE, tags="flower",
                      font=("Arial", TEXT_SIZE, "bold"), fill="#ffffff")
        c.create_text(450, 672, text=NAME, tags="flower",
                      font=("Arial", TEXT_SIZE, "bold"), fill="#ffd166")
    root.after(30, draw)


draw()
root.mainloop()
