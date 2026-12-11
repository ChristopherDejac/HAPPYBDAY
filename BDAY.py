"""Teddy Surprise - ASCII gift box animation.  pip install pillow ; python teddy.py
Press SPACE to replay."""
import math, random, time, tkinter as tk
from PIL import Image, ImageDraw, ImageFont, ImageTk

W, H, CW, CH = 660, 576, 5, 8
COLS, ROWS = W // CW, H // CH
CHARS = "#%&@$8o*=+"
PINK, DPINK, RIB = (225, 105, 155), (165, 65, 115), (180, 195, 255)
PURPLE, DPURPLE, CREAM = (110, 95, 215), (75, 60, 160), (215, 215, 205)
RED, WHITE, BLACK = (225, 50, 40), (255, 255, 255), (8, 6, 12)
FONT = ImageFont.load_default()

glyphs = {}
def glyph(c):
    if c not in glyphs:
        m = Image.new("L", (CW + 1, CH + 1))
        ImageDraw.Draw(m).text((0, -2), c, font=FONT, fill=255, stroke_width=0)
        glyphs[c] = m.point(lambda v: 255 if v > 60 else 0)
    return glyphs[c]

def clamp(x): return max(0.0, min(1.0, x))
def heart(cx, cy, s):
    return [(cx + s * 16 * math.sin(t / 20) ** 3 / 16,
             cy - s * (13 * math.cos(t / 20) - 5 * math.cos(t / 10)
             - 2 * math.cos(3 * t / 20) - math.cos(t / 5)) / 16) for t in range(126)]

def box(d):
    d.polygon([(240, 300), (330, 320), (330, 465), (240, 430)], fill=PINK)
    d.polygon([(330, 320), (420, 300), (420, 430), (330, 465)], fill=DPINK)
    for x, y in ((272, 308), (372, 312)):
        d.polygon([(x, y), (x + 18, y + 3), (x + 18, y + 142), (x, y + 136)], fill=RIB)

def lid(d, dy):
    d.polygon([(230, 285 + dy), (330, 260 + dy), (430, 285 + dy), (330, 310 + dy)], fill=PINK)
    d.polygon([(230, 285 + dy), (330, 310 + dy), (430, 285 + dy), (430, 305 + dy),
               (330, 332 + dy), (230, 305 + dy)], fill=DPINK)
    d.line([(280, 273 + dy), (380, 298 + dy)], fill=RIB, width=14)
    d.line([(380, 273 + dy), (280, 298 + dy)], fill=RIB, width=14)
    for s in (-1, 1):  # bow loops
        pts = [(330, 275), (330 + s * 30, 195), (330 + s * 70, 190),
               (330 + s * 75, 235), (330, 278)]
        d.line([(x, y + dy) for x, y in pts], fill=RIB, width=20, joint="curve")

def panels(d):  # opened box lying flat
    for cx, cy in ((175, 430), (485, 430), (240, 505), (420, 505)):
        d.polygon([(cx - 105, cy), (cx, cy - 40), (cx + 105, cy), (cx, cy + 40)], fill=DPINK)
        d.polygon([(cx - 60, cy), (cx, cy - 23), (cx + 60, cy), (cx, cy + 23)], fill=PINK)
        d.line([(cx - 52, cy + 20), (cx + 52, cy - 20)], fill=RIB, width=13)

def bear(d):
    def oval(x, y, rx, ry, c): d.ellipse([x - rx, y - ry, x + rx, y + ry], fill=c)
    for x in (255, 405):
        oval(x, 122, 40, 40, PURPLE); oval(x, 122, 20, 20, DPURPLE)
    oval(330, 345, 112, 120, DPURPLE)
    oval(330, 188, 95, 85, PURPLE)
    oval(330, 220, 48, 36, CREAM)
    for x in (294, 366):
        oval(x, 175, 13, 14, BLACK); oval(x + 4, 170, 4, 4, CREAM)
    oval(330, 207, 19, 13, RED)
    d.arc([308, 212, 352, 242], 20, 160, fill=BLACK, width=7)
    for x in (255, 405):  # feet
        oval(x, 440, 56, 48, PURPLE); oval(x, 445, 36, 32, CREAM)
    d.polygon(heart(330, 342, 115), fill=RED)
    for x in (225, 435):  # paws
        oval(x, 325, 30, 45, PURPLE)

# 5x5 pixel letters, so the message stays readable at character resolution
LETTERS = {"H": "1000110001111111000110001",
           "A": "0111010001111111000110001",
           "P": "1111010001111101000010000",
           "Y": "1000101010001000010000100",
           "B": "1111010001111101000111110",
           "D": "1111010001100011000111110",
           "T": "1111100100001000010000100",
           "M": "1000111011101011000110001",
           "I": "1111100100001000010011111",
           "K": "1001010100110001010010010"}
MESSAGE = ["HAPPY", "BDAY"]

def love_text(img):
    d = ImageDraw.Draw(img)
    for line, word in enumerate(MESSAGE):
        left = 330 // CW - (len(word) * 6 - 1) // 2
        top = 296 // CH + line * 7
        for n, ch in enumerate(word):
            for i, bit in enumerate(LETTERS[ch]):
                if bit == "1":
                    px, py = (left + n * 6 + i % 5) * CW, (top + i // 5) * CH
                    d.rectangle([px, py, px + CW - 1, py + CH - 1], fill=WHITE)

def cells(draw_fn):
    img = Image.new("RGB", (W, H))
    draw_fn(img, ImageDraw.Draw(img))
    small = img.resize((COLS, ROWS), Image.NEAREST).load()
    return {(x, y): small[x, y] for y in range(ROWS) for x in range(COLS) if sum(small[x, y])}

def teddy_scene(img, d):
    panels(d); bear(d); love_text(img)

TEDDY = cells(teddy_scene)
random.seed(7)
STARS = [(random.randrange(W), random.randrange(H), random.random() * 6) for _ in range(130)]
# every teddy cell starts somewhere in the burst cloud
BITS = [(pos, col, (random.gauss(330, 85), random.uniform(0, 380)),
         random.random(), random.choice([PINK, RIB, WHITE, (90, 200, 150), (230, 190, 90), PURPLE]))
        for pos, col in TEDDY.items()]

def put(img, x, y, col, ch=None):
    ch = ch or random.Random(x * 1000 + y).choice("#%&8$@")
    if col == WHITE and ch in "#%&8$@":
        img.paste(col, (x, y, x + CW, y + CH - 1))
    else:
        img.paste(col, (x, y), glyph(ch))

def frame(t):
    img = Image.new("RGB", (W, H), (3, 2, 6))
    for x, y, p in STARS:
        v = int(120 + 120 * math.sin(t * 3 + p))
        if v > 60: put(img, x, y, (v, v, v), ".")

    def show(cs):
        for (x, y), c in cs.items(): put(img, x * CW, y * CH, c)

    if t < 2.8:  # gift appears, lid lifts
        dy = math.sin(t * 5) * 4 - 25 * clamp((t - 2.0) / 0.8)
        show(cells(lambda i, d: (box(d), lid(d, dy))))
    elif t < 3.7:  # lid flies off
        p = (t - 2.8) / 0.9
        def opening(i, d):
            box(d)
            if p < 0.5:
                half = 80 + p * 700
                d.line([(330 - half, 285 - p * 90), (330 + half, 295 - p * 90)], fill=RIB, width=18)
            else:
                lid(d, -(p * 450))
        show(cells(opening))
    elif t < 4.4:
        show(cells(lambda i, d: box(d) if t < 4.0 else panels(d)))

    if 3.3 <= t < 6.4:  # burst, then particles settle into the teddy
        grow = clamp((t - 3.3) / 0.9)
        for (cx, cy), col, (sx, sy), delay, spark in BITS:
            tx, ty = cx * CW, cy * CH
            q = clamp((t - 4.4 - delay * 1.2) / 0.7)
            if q >= 1:
                put(img, tx, ty, col)
            elif t >= 4.4 or delay < grow * 0.7:
                x = 330 + (sx - 330) * grow + math.sin(t * 6 + cx) * 5
                y = 320 + (sy - 320) * grow + math.cos(t * 5 + cy) * 5
                q = q * q * (3 - 2 * q)
                put(img, int(x + (tx - x) * q), int(y + (ty - y) * q), spark, random.choice(CHARS + "/|\\"))
    elif t >= 6.4:
        show(TEDDY)

    if t >= 4.4:  # confetti
        rnd = random.Random(3)
        for _ in range(220):
            x, y, s = rnd.randrange(W), rnd.randrange(H), rnd.uniform(15, 60)
            c = rnd.choice([WHITE, PINK, RIB, (240, 200, 120)])
            put(img, int(x + math.sin(t * 2 + y) * 6), int((y + t * s) % H), c, rnd.choice(".*+'"))
    return img

def main():
    root = tk.Tk()
    root.title("Teddy Surprise")
    root.resizable(False, False)
    label = tk.Label(root, bd=0, bg="black")
    label.pack()
    start = [time.time()]
    root.bind("<space>", lambda e: start.__setitem__(0, time.time()))

    def tick():
        label.photo = ImageTk.PhotoImage(frame(time.time() - start[0]))
        label.config(image=label.photo)
        root.after(15, tick)
    tick()
    root.mainloop()

if __name__ == "__main__":
    main()
