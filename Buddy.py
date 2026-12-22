"""Desktop companion. Run: python companion.py
Click = chat | Drag = move | Right-click = menu"""
import math, random, sys, time
import tkinter as tk

W, H = 240, 230
KEY = "#ff00fe"  # this colour becomes see-through on Windows
FUR, LINE, CREAM, PINK, INK = "#ffc98b", "#a8633a", "#fff3df", "#ff9fb2", "#3a2420"

# (trigger words, possible replies). Add your own here.
REPLIES = [
    (("hi", "hello", "hey", "yo"), ["Hi there!", "Hey! Good to see you."]),
    (("good morning",), ["Good morning! Ready for the day?"]),
    (("good night", "bye"), ["Bye! Rest well.", "See you soon!"]),
    (("how are you", "sup"), ["Feeling bouncy! You?", "Pretty good!"]),
    (("name", "who are you"), ["I'm Pip, your desk buddy."]),
    (("time",), [lambda: time.strftime("It's %I:%M %p.")]),
    (("date", "today"), [lambda: time.strftime("Today is %A, %d %B.")]),
    (("joke",), ["Why did the computer get cold? It left its Windows open."]),
    (("thanks", "thank you"), ["Anytime!"]),
]

def reply(text):
    clean = "".join(c if c.isalnum() else " " for c in text.lower())
    padded = f" {' '.join(clean.split())} "
    # longest trigger first, so "good night" beats shorter matches
    pairs = sorted(((k, a) for keys, a in REPLIES for k in keys),
                   key=lambda p: -len(p[0]))
    for key, answers in pairs:
        if f" {key} " in padded:
            choice = random.choice(answers)
            return choice() if callable(choice) else choice
    return "Hmm, I don't know that yet. Try 'hi', 'time' or 'joke'."

class Pet:
    def __init__(self):
        self.root = r = tk.Tk()
        r.overrideredirect(True)
        r.attributes("-topmost", True)
        bg = KEY
        if sys.platform == "win32":
            r.attributes("-transparentcolor", KEY)
        elif sys.platform == "darwin":
            r.attributes("-transparent", True)
            bg = "systemTransparent"
        else:
            bg = "#202030"  # Linux: Tk can't do see-through, so plain box
        r.config(bg=bg)
        self.c = tk.Canvas(r, width=W, height=H, bg=bg, highlightthickness=0)
        self.c.pack()

        self.x = r.winfo_screenwidth() - W - 20
        self.y = r.winfo_screenheight() - H - 60
        self.place()
        self.walking, self.dir, self.phase = True, -1, 0.0
        self.happy_until = self.rest_until = 0
        self.last_touch = time.time()
        self.bubble_until, self.message, self.entry = 0, "", None

        self.c.bind("<ButtonPress-1>", self.press)
        self.c.bind("<B1-Motion>", self.drag)
        self.c.bind("<ButtonRelease-1>", self.release)

        menu = tk.Menu(r, tearoff=0)
        menu.add_command(label="Walk / Stay", command=self.toggle)
        menu.add_command(label="Quit", command=r.destroy)
        for button in ("<Button-2>", "<Button-3>"):
            self.c.bind(button, lambda e: menu.tk_popup(e.x_root, e.y_root))

        self.say("Hi! Click me to chat.")
        self.animate()

    def place(self):
        self.root.geometry(f"{W}x{H}+{int(self.x)}+{int(self.y)}")

    def say(self, text):
        self.message = text
        self.bubble_until = time.time() + 5

    def toggle(self):
        self.walking = not self.walking

    def press(self, e):
        self.last_touch = time.time()
        self.start = (e.x_root, e.y_root, self.x, self.y)
        self.moved = False

    def drag(self, e):
        sx, sy, x, y = self.start
        dx, dy = e.x_root - sx, e.y_root - sy
        if abs(dx) + abs(dy) > 4:
            self.moved = True
            self.x, self.y = x + dx, y + dy
            self.place()

    def release(self, e):
        if not self.moved:
            self.happy_until = time.time() + 1.5
            self.open_chat()

    def open_chat(self):
        if self.entry:
            return self.close_chat()
        self.entry = tk.Entry(self.root, font=("Arial", 11), justify="center")
        self.entry.place(x=30, y=H - 28, width=W - 60)
        self.entry.bind("<Return>", self.send)
        self.entry.bind("<Escape>", lambda e: self.close_chat())
        self.root.after(50, self.entry.focus_force)

    def close_chat(self):
        self.entry.destroy()
        self.entry = None

    def send(self, e):
        self.last_touch = time.time()
        text = self.entry.get().strip()
        if text:
            self.say(reply(text))
            self.happy_until = time.time() + 1.2
            self.entry.delete(0, "end")

    def oval(self, x, y, rx, ry, fill, outline="", width=1):
        self.c.create_oval(x-rx, y-ry, x+rx, y+ry, fill=fill,
                           outline=outline, width=width, tags="pet")

    def line(self, *pts, width=3, fill=INK):
        self.c.create_line(*pts, width=width, fill=fill, smooth=True,
                           capstyle="round", tags="pet")

    def draw(self):
        c, now = self.c, time.time()
        c.delete("all")
        moving = self.is_moving()
        sleeping = self.is_sleeping()
        happy = now < self.happy_until
        d = self.dir if moving else 0
        p = self.phase

        # body motion: bounce per step, breathe when still, hop when happy
        if moving:
            lift = abs(math.sin(p)) * 9
            squash = math.cos(2 * p) * 0.05
        else:
            lift = 0
            squash = math.sin(now * (1.6 if sleeping else 3)) * 0.025
        if happy:
            lift = abs(math.sin(now * 9)) * 16
        rx, ry = 44 * (1 + squash), 39 * (1 - squash)
        cx, ground = W // 2, 192
        cy = ground - ry - 5 - lift

        shade = 40 - lift
        self.oval(cx, ground + 2, shade, 4, "#8a8a9a")

        # tail wags behind
        side = -(d or 1)
        wag = math.sin(now * (12 if happy else 2 if sleeping else 5)) * 7
        tail = (cx+side*36, cy+18, cx+side*58, cy+14, cx+side*56, cy-6+wag)
        self.line(*tail, width=15, fill=LINE)
        self.line(*tail, width=10, fill=FUR)

        # ears (they droop a little while asleep)
        droop = 8 if sleeping else 0
        for s in (-1, 1):
            tipx = cx + s * (36 + droop) - d * 4
            tipy = cy - ry - 16 + droop * 2 + math.sin(p * 2) * 2 * bool(moving)
            c.create_polygon(cx+s*8, cy-ry+6, tipx, tipy, cx+s*40, cy-ry+26,
                             fill=FUR, outline=LINE, width=3, tags="pet")
            c.create_polygon(cx+s*18, cy-ry+7, tipx-s*4, tipy+9,
                             cx+s*32, cy-ry+17, fill=PINK, outline="", tags="pet")

        self.oval(cx, cy, rx, ry, FUR, LINE, 3)
        self.oval(cx + d*6, cy + 17, 26, 18, CREAM)

        # paws step in opposite phase, lifting only while swinging forward
        for s, offset in ((-1, 0), (1, math.pi)):
            fx, fy = cx + s * 20, ground - 5
            if moving:
                fx += d * math.cos(p + offset) * -11
                fy -= max(0, math.sin(p + offset)) * 10
            elif happy:
                fy -= lift
            self.oval(fx, fy, 13, 8, CREAM, LINE, 3)

        # face turns toward the walking direction
        fx, ey = cx + d * 9, cy - 5
        blink = now % 3.5 < 0.15
        for s in (-1, 1):
            x = fx + s * 17
            if sleeping or blink:
                self.line(x-7, ey, x, ey+4, x+7, ey)
            elif happy:
                self.line(x-7, ey+3, x, ey-6, x+7, ey+3)
            else:
                self.oval(x, ey, 8, 10, INK)
                self.oval(x-2, ey-4, 3.5, 3.5, "white")
                self.oval(x+3, ey+4, 1.5, 1.5, "white")
            self.oval(fx + s * 29, ey + 14, 7, 4, PINK)
        my = ey + 12
        if happy:
            c.create_arc(fx-8, my-9, fx+8, my+9, start=180, extent=180,
                         fill="#d9536b", outline=INK, width=2, tags="pet")
        else:
            self.line(fx-8, my, fx-4, my+5, fx, my, width=2)
            self.line(fx, my, fx+4, my+5, fx+8, my, width=2)

        # floating hearts and Zs
        for i in range(3):
            f = (now * 0.7 + i / 3) % 1
            x = cx + (i - 1) * 34 + math.sin(f * 6) * 5
            if happy:
                y = cy - 30 - f * 40
                c.create_text(x, y, text="\u2665", fill="#ff5c8a",
                              font=("Arial", 14), tags="pet")
            elif sleeping:
                c.create_text(cx + 40 + f * 30, cy - 30 - f * 45, text="z",
                              fill="#5566aa", tags="pet",
                              font=("Arial", int(9 + f * 10), "bold"))

        if now < self.bubble_until:
            txt = c.create_text(cx, 72, text=self.message, width=W-40,
                                anchor="s", font=("Arial", 11),
                                justify="center", fill="black")
            x1, y1, x2, y2 = c.bbox(txt)
            box = c.create_rectangle(x1-10, y1-7, x2+10, y2+7,
                                     fill="white", outline=LINE, width=2)
            c.tag_lower(box, txt)

    def is_sleeping(self):
        return not self.entry and time.time() - self.last_touch > 60

    def is_moving(self):
        return (self.walking and not self.entry and not self.is_sleeping()
                and time.time() > max(self.rest_until, self.happy_until))

    def animate(self):
        now = time.time()
        if self.is_moving():
            self.phase += 0.24
            self.x += self.dir * 1.6
            limit = self.root.winfo_screenwidth() - W
            if self.x <= 0 or self.x >= limit:
                self.x = max(0, min(self.x, limit))
                self.dir *= -1
            elif random.random() < 0.006:  # stop for a little break
                self.rest_until = now + random.uniform(2, 5)
                if random.random() < 0.5:
                    self.dir *= -1
            self.place()
        self.draw()
        self.root.after(30, self.animate)

if __name__ == "__main__":
    Pet().root.mainloop()