"""Peach-fox guide, sharp edges: cream top, GG mark, fox, preview box,
navy Today bar, gold channel column, orange selected row, cream grid."""
from __future__ import annotations
import time
from pathlib import Path
from .config import ROOT, Channel
from .schedule import upcoming

CREAM = (255, 246, 234); PEACH = (255, 217, 194); PINK = (255, 179, 198)
NAVY = (31, 42, 55); GOLD = (255, 189, 65); ORANGE = (255, 88, 16)
PLUM = (60, 20, 40); WHITE = (255, 255, 255)

def _font(size: int, bold: bool = False):
    from PIL import ImageFont
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for base in ("/usr/share/fonts/truetype/dejavu/", ""):
        for n in names:
            try:
                return ImageFont.truetype(base + n, size)
            except Exception:
                pass
    return ImageFont.load_default()

def draw_fox(size: int = 220):
    """Original cute baby fox, drawn in code. Transparent background."""
    from PIL import Image, ImageDraw
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im); s = size / 220
    def P(*pts): return [(x * s, y * s) for x, y in pts]
    # ears
    d.polygon(P((45, 95), (35, 25), (95, 60)), fill=(255, 122, 26, 255))
    d.polygon(P((175, 95), (185, 25), (125, 60)), fill=(255, 122, 26, 255))
    d.polygon(P((52, 82), (47, 42), (82, 62)), fill=(255, 179, 198, 255))
    d.polygon(P((168, 82), (173, 42), (138, 62)), fill=(255, 179, 198, 255))
    # head
    d.ellipse([30 * s, 55 * s, 190 * s, 205 * s], fill=(255, 140, 40, 255))
    # cheeks / muzzle
    d.ellipse([55 * s, 125 * s, 165 * s, 205 * s], fill=(255, 246, 234, 255))
    d.ellipse([38 * s, 130 * s, 72 * s, 158 * s], fill=(255, 179, 198, 160))
    d.ellipse([148 * s, 130 * s, 182 * s, 158 * s], fill=(255, 179, 198, 160))
    # eyes, nose, smile
    for cx in (82, 138):
        d.ellipse([(cx - 9) * s, 112 * s, (cx + 9) * s, 136 * s], fill=(40, 20, 20, 255))
        d.ellipse([(cx - 3) * s, 116 * s, (cx + 3) * s, 124 * s], fill=(255, 255, 255, 255))
    d.polygon(P((100, 152), (120, 152), (110, 164)), fill=(40, 20, 20, 255))
    d.arc([92 * s, 156 * s, 128 * s, 184 * s], 15, 165, fill=(40, 20, 20, 255), width=max(2, int(4 * s)))
    return im

def render_guide(channels: list[Channel], catalog: dict, selected: int = 3,
                 width: int = 1920, height: int = 1080, at: float | None = None):
    from PIL import Image, ImageDraw
    at = time.time() if at is None else at
    im = Image.new("RGB", (width, height), CREAM)
    d = ImageDraw.Draw(im)
    # top band: peach gradient stripes (sharp, no rounding)
    top_h = int(height * 0.30)
    for y in range(top_h):
        t = y / top_h
        d.line([(0, y), (width, y)],
               fill=tuple(int(PEACH[i] + (PINK[i] - PEACH[i]) * t) for i in range(3)))
    # GG mark + wordmark
    d.text((56, 36), "GG", font=_font(92, True), fill=ORANGE)
    d.text((56, 140), "GREN GEAR", font=_font(40, True), fill=PLUM)
    d.text((56, 188), "KIDS COLLECTION", font=_font(24), fill=PLUM)
    # fox mascot
    fox = draw_fox(int(height * 0.26))
    im.paste(fox, (int(width * 0.30), 18), fox)
    d.text((int(width * 0.30) + fox.width + 24, 90), "EVERLEE TV",
           font=_font(50, True), fill=PLUM)
    d.text((int(width * 0.30) + fox.width + 24, 168), "Peach Fox Guide",
           font=_font(36), fill=PLUM)
    # preview / message box top-right, gold border
    px0, py0 = int(width * 0.68), 28
    d.rectangle([px0, py0, width - 28, top_h - 8], fill=WHITE, outline=GOLD, width=5)
    sel = next((c for c in channels if c.number == selected), channels[0])
    slots = upcoming(catalog, sel.number, 1, at)
    d.text((px0 + 28, py0 + 24), f"CH {sel.number}  {sel.name}",
           font=_font(38, True), fill=PLUM)
    d.text((px0 + 28, py0 + 86),
           slots[0].title if slots else "Please Stand By",
           font=_font(32), fill=PLUM)
    # navy Today / time bar
    bar_y = top_h
    d.rectangle([0, bar_y, width, bar_y + 64], fill=NAVY)
    d.text((56, bar_y + 12), "Today", font=_font(36, True), fill=WHITE)
    for i in range(3):
        t = time.strftime("%I:%M %p", time.localtime(at + i * 1800))
        d.text((370 + i * 500, bar_y + 14), t, font=_font(32), fill=PEACH)
    # schedule grid: 6 visible rows starting near selected
    rows = channels[:]
    start = max(0, min(next((i for i, c in enumerate(rows) if c.number == selected), 0) - 2,
                       max(0, len(rows) - 6)))
    grid_y = bar_y + 64
    row_h = (height - grid_y - 56) // 6
    for r, c in enumerate(rows[start:start + 6]):
        y = grid_y + r * row_h
        is_sel = c.number == selected
        d.rectangle([0, y, 340, y + row_h], fill=GOLD if not is_sel else ORANGE,
                    outline=GOLD, width=2)
        d.text((28, y + row_h // 2 - 18), f"{c.number}  {c.name}"[:20],
               font=_font(27, True), fill=WHITE if is_sel else PLUM)
        slots = upcoming(catalog, c.number, 3, at)
        for j in range(3):
            x = 340 + j * ((width - 340) // 3)
            fill = ORANGE if is_sel else (CREAM if r % 2 == 0 else PEACH)
            d.rectangle([x, y, x + (width - 340) // 3, y + row_h],
                        fill=fill, outline=GOLD, width=2)
            title = slots[j].title if j < len(slots) else "Please Stand By"
            d.text((x + 22, y + row_h // 2 - 18), title[:34], font=_font(28),
                   fill=WHITE if is_sel else PLUM)
    # navy footer
    d.rectangle([0, height - 56, width, height], fill=NAVY)
    d.text((56, height - 44), "GREN GEAR  •  EVERLEE TV  •  Peach Fox",
           font=_font(26, True), fill=PEACH)
    return im

def save_guide(channels, catalog, selected=3, root: Path = ROOT, **kw) -> Path:
    (root / "runtime").mkdir(exist_ok=True)
    out = root / "runtime" / "guide.png"
    render_guide(channels, catalog, selected, **kw).save(out)
    return out

def show_guide(channels, catalog, on_tune=None):  # pragma: no cover - GUI
    """Fullscreen Tk guide; arrows move, Enter tunes, q quits."""
    import tkinter as tk
    from PIL import ImageTk
    root = tk.Tk(); root.attributes("-fullscreen", True)
    label = tk.Label(root, bg="black"); label.pack(fill="both", expand=True)
    state = {"i": next((i for i, c in enumerate(channels) if c.kind == "guide"), 0)}
    def refresh():
        img = render_guide(channels, catalog, channels[state["i"]].number,
                           root.winfo_screenwidth(), root.winfo_screenheight())
        photo = ImageTk.PhotoImage(img)
        label.configure(image=photo); label.image = photo
        root.after(30000, refresh)
    def move(delta):
        state["i"] = (state["i"] + delta) % len(channels); refresh()
    root.bind("<Up>", lambda e: move(-1)); root.bind("<Down>", lambda e: move(1))
    root.bind("<q>", lambda e: root.destroy()); root.bind("<Escape>", lambda e: root.destroy())
    if on_tune:
        root.bind("<Return>", lambda e: on_tune(channels[state["i"]].number))
    refresh(); root.mainloop()
