# christmas_tree.py - Sulaiman Codes (Python Christmas Tree animation)
# Run:  python christmas_tree.py   (no extra install needed - uses tkinter)
# Only edit the lines at the top. Keep the quote marks!

# ===== EDIT HERE =====
NAME = "Emma"
MESSAGE = "Merry Christmas"
COLOR_1 = "#ff4757"   # red
COLOR_2 = "#ffd166"   # gold
SNOW_AMOUNT = 120      # more snow = bigger number
TEXT_SIZE = 42
SPEED = 1.0            # 1.0 normal, 2.0 faster, 0.5 slower
MUSIC = ""             # e.g. "song.mp3" (file must be in this folder)
# ===== STOP EDITING HERE =====

import math, random, tkinter as tk
root = tk.Tk(); root.title("Merry Christmas")
c = tk.Canvas(root, width=900, height=700, bg="#071a12", highlightthickness=0)
c.pack()
snow = [(random.randint(0,900), random.randint(0,700), random.uniform(1,3)) for _ in range(SNOW_AMOUNT)]
# tree
for i,(y,w) in enumerate([(470,360),(380,300),(295,230),(215,160)]):
    c.create_polygon(450,y-150,450-w//2,y,450+w//2,y,fill="#14532d",outline="")
c.create_rectangle(430,470,470,520,fill="#7c4a21",outline="")
c.create_text(450,120,text="★",font=("Arial",54),fill=COLOR_2)
for _ in range(90):
    y=random.randint(180,470); spread=int((y-120)*0.55); x=450+random.randint(-spread,spread)
    c.create_oval(x-5,y-5,x+5,y+5,fill=random.choice([COLOR_1,COLOR_2,"#ffffff"]),outline="")
c.create_text(450,575,text=MESSAGE,font=("Arial",TEXT_SIZE,"bold"),fill="#ffffff")
c.create_text(450,640,text=NAME,font=("Arial",TEXT_SIZE+10,"bold"),fill=COLOR_2)
def fall():
    c.delete("snow")
    for i,(x,y,s) in enumerate(snow):
        y=(y+s*SPEED)%700; snow[i]=(x,y,s)
        c.create_oval(x,y,x+5,y+5,fill="white",outline="",tags="snow")
    root.after(30,fall)
fall(); root.mainloop()
