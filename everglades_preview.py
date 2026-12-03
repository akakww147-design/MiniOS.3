#!/usr/bin/env python3
"""MiniOS 4 — Everglades visual concept preview.

A small Tkinter-only desktop mockup with an original, vector-drawn Everglades-
inspired sunset wallpaper. It is a preview, not the MiniOS 4 release, and it
never performs real host-system power actions.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox
from datetime import datetime


TITLE = "MiniOS 4 — Everglades Preview"


class EvergladesPreview:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title(TITLE)
        self.root.geometry("1000x650")
        self.root.minsize(720, 480)
        self.canvas = tk.Canvas(root, highlightthickness=0, bg="#142b35")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self.draw)
        self.canvas.bind("<Button-1>", self.on_click)
        self.root.bind("<Escape>", lambda _event: self.draw())
        self.menu_open = False
        self.last_size = (0, 0)

    @staticmethod
    def mix(a: str, b: str, t: float) -> str:
        av = tuple(int(a[i:i + 2], 16) for i in (1, 3, 5))
        bv = tuple(int(b[i:i + 2], 16) for i in (1, 3, 5))
        return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(av, bv))

    def draw(self, _event: tk.Event | None = None) -> None:
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        if w < 10 or h < 10:
            return
        self.last_size = (w, h)
        c = self.canvas
        c.delete("all")

        # Original warm-to-blue dusk sky, drawn as horizontal color bands.
        horizon = int(h * 0.62)
        top, bottom = "#172b43", "#e59668"
        bands = max(1, horizon)
        for y in range(bands):
            c.create_line(0, y, w, y, fill=self.mix(top, bottom, y / bands))

        # Soft sunset glow and a small sun above the marsh horizon.
        sx, sy = int(w * .77), int(h * .42)
        for radius, color in ((92, "#e8a878"), (72, "#f0b887"), (50, "#f6c99a")):
            c.create_oval(sx-radius, sy-radius, sx+radius, sy+radius, fill=color, outline="")
        c.create_oval(sx-26, sy-26, sx+26, sy+26, fill="#ffe3ad", outline="")

        # Distant islands and water.
        c.create_rectangle(0, horizon, w, h, fill="#23494c", outline="")
        c.create_polygon(0, horizon+12, w*.12, horizon-4, w*.25, horizon+13,
                         w*.39, horizon-12, w*.53, horizon+10, w*.71, horizon-7,
                         w*.86, horizon+8, w, horizon-5, w, horizon+48, 0, horizon+48,
                         fill="#183b3d", outline="")
        c.create_rectangle(0, horizon+46, w, h, fill="#17383b", outline="")
        for i in range(24):
            yy = int(horizon + 65 + i * (h-horizon-75) / 24)
            x = int((i * 137 + 43) % max(w, 1))
            length = int(20 + (i % 5) * 11)
            c.create_line(x, yy, min(w, x+length), yy, fill="#52716a", width=1)

        # Cypress silhouettes with rounded crowns and knees.
        for x_factor, scale in ((.08, .85), (.24, 1.0), (.48, .72), (.91, .95)):
            x = int(w*x_factor)
            base = horizon + 72
            trunk_h = int(h*.30*scale)
            trunk_w = max(5, int(12*scale))
            c.create_polygon(x-trunk_w, base, x-trunk_w//2, base-trunk_h,
                             x+trunk_w//2, base-trunk_h, x+trunk_w, base,
                             fill="#162f31", outline="")
            for k in range(5):
                cy = base-trunk_h+int(k*trunk_h*.12)
                r = int((42-k*4)*scale)
                c.create_oval(x-r, cy-r//2, x+r, cy+r//2,
                              fill="#183638", outline="")
            # Hanging moss strokes
            for dx in (-20, -8, 8, 20):
                c.create_line(x+dx*scale, base-trunk_h+15,
                              x+dx*scale, base-trunk_h+int(50*scale),
                              fill="#355346", width=2)
            c.create_polygon(x-30*scale, base, x-18*scale, base-22*scale,
                             x-8*scale, base, x+5*scale, base-28*scale,
                             x+18*scale, base, x+30*scale, base-18*scale,
                             x+40*scale, base, fill="#122c2e", outline="")

        # Foreground grasses at the bottom edge.
        for i in range(55):
            x = int(i*w/54)
            base = h - (i*17 % 30)
            height = int(20 + (i*29 % max(25, int(h*.10))))
            lean = (i % 2)*12 - 6
            c.create_line(x, base, x+lean, base-height, fill="#102a2b", width=2)
            if i % 3 == 0:
                c.create_line(x+lean, base-height, x+lean-8, base-height+9,
                              fill="#102a2b", width=2)

        # Header bar.
        c.create_rectangle(0, 0, w, 52, fill="#13242ad9", outline="")
        c.create_text(24, 26, anchor="w", text="◉  EVERGLADES",
                      fill="#f4f4ed", font=("Segoe UI", 13, "bold"))
        c.create_text(w-22, 26, anchor="e", text="MINIOS 4  ·  CONCEPT",
                      fill="#e6ece5", font=("Segoe UI", 10, "bold"))

        # Desktop shortcuts.
        shortcuts = [("▤", "Files"), ("✎", "Notes"), ("▦", "Settings"), ("⌘", "Terminal")]
        for i, (icon, label) in enumerate(shortcuts):
            x, y = 55, 105 + i*82
            c.create_rectangle(x-28, y-28, x+28, y+28, fill="#f1f3ed",
                               stipple="gray50", outline="#ffffff")
            c.create_text(x, y, text=icon, fill="#183d43", font=("Segoe UI", 19, "bold"))
            c.create_text(x, y+39, text=label, fill="white", font=("Segoe UI", 9, "bold"))

        # Welcome card.
        card_x, card_y = int(w*.27), int(h*.28)
        c.create_rectangle(card_x, card_y, card_x+340, card_y+112,
                           fill="#142a31", stipple="gray50", outline="#d9e3dc")
        c.create_text(card_x+22, card_y+22, anchor="w", text="A calmer kind of desktop",
                      fill="#fff3dd", font=("Segoe UI", 15, "bold"))
        c.create_text(card_x+22, card_y+53, anchor="w",
                      text="Explore Everglades. Your space, your way.",
                      fill="#e0e9df", font=("Segoe UI", 10))
        c.create_text(card_x+22, card_y+82, anchor="w",
                      text="Preview concept — apps are illustrative",
                      fill="#b9cbc1", font=("Segoe UI", 9))

        # Translucent bottom dock with menu and app shortcuts.
        dock_w = min(520, w-32)
        dx1, dx2 = (w-dock_w)//2, (w+dock_w)//2
        dy1, dy2 = h-65, h-14
        c.create_rectangle(dx1, dy1, dx2, dy2, fill="#e9f0e9", stipple="gray50",
                           outline="#ffffff")
        c.create_text(dx1+38, (dy1+dy2)//2, text="⊞", fill="#183e42",
                      font=("Segoe UI", 23, "bold"))
        c.create_text(dx1+95, (dy1+dy2)//2, text="Files     Notes     Settings     Terminal",
                      fill="#183e42", font=("Segoe UI", 11, "bold"))
        c.create_text(dx2-46, (dy1+dy2)//2,
                      text=datetime.now().strftime("%H:%M"), fill="#183e42",
                      font=("Segoe UI", 11, "bold"))

        if self.menu_open:
            mw, mh = 300, 270
            mx, my = dx1, max(60, dy1-mh-10)
            c.create_rectangle(mx, my, mx+mw, my+mh, fill="#182d34",
                               stipple="gray50", outline="#f1f2e9")
            c.create_text(mx+18, my+20, anchor="w", text="Everglades Menu",
                          fill="#fff3dd", font=("Segoe UI", 13, "bold"))
            for j, text in enumerate(("Files", "Notes", "Calculator", "Settings", "About MiniOS 4")):
                c.create_text(mx+22, my+62+j*36, anchor="w", text="•  "+text,
                              fill="#e6eee8", font=("Segoe UI", 11))
            c.create_text(mx+18, my+mh-18, anchor="w", text="Power options are preview-only",
                          fill="#aec6ba", font=("Segoe UI", 8))

    def on_click(self, event: tk.Event) -> None:
        w, h = self.last_size
        dock_w = min(520, w-32)
        dx1 = (w-dock_w)//2
        if event.y > h-70 and dx1 <= event.x <= dx1+80:
            self.menu_open = not self.menu_open
            self.draw()
            return
        # Shortcut and welcome-card clicks give feedback without pretending
        # the concept apps have been implemented.
        if event.y > 55 and event.y < h-85 and event.x < 115:
            row = (event.y-65)//82
            names = ("Files", "Notes", "Settings", "Terminal")
            if 0 <= row < len(names):
                messagebox.showinfo(names[row], f"{names[row]} is a visual mockup in this preview.")


def main() -> None:
    root = tk.Tk()
    EvergladesPreview(root)
    root.mainloop()


if __name__ == "__main__":
    main()
