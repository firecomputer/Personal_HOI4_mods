"""Tiny X11 (XWayland) helper for driving the HOI4 window: find, capture, mouse, keys.

    python3 -I tools/gui.py shot out.png
    python3 -I tools/gui.py move X Y | click X Y | key q | scroll up|down N X Y
"""
import sys
import time

from PIL import Image
from Xlib import X, XK, display
from Xlib.ext import xtest

D = display.Display(":0")
ROOT = D.screen().root


def find_window(name="Hearts of Iron IV"):
    best = None

    def walk(w):
        nonlocal best
        for c in w.query_tree().children:
            try:
                n = c.get_wm_name()
                g = c.get_geometry()
            except Exception:
                continue
            if n == name and g.width > 100:
                # the client window (not the frame) has a map state and the largest id
                if best is None or c.id > best.id:
                    best = c
            walk(c)

    walk(ROOT)
    if best is None:
        sys.exit("HOI4 window not found")
    return best


WIN = None


def win():
    global WIN
    if WIN is None:
        WIN = find_window()
    return WIN


def origin():
    w = win()
    t = w.translate_coords(ROOT, 0, 0)
    return -t.x, -t.y


def shot(path=None):
    w = win()
    g = w.get_geometry()
    raw = w.get_image(0, 0, g.width, g.height, X.ZPixmap, 0xFFFFFFFF)
    img = Image.frombytes("RGB", (g.width, g.height), raw.data, "raw", "BGRX")
    if path:
        img.save(path)
    return img


def move(x, y):
    ox, oy = origin()
    xtest.fake_input(D, X.MotionNotify, x=ox + x, y=oy + y)
    D.sync()


def click(x, y, button=1):
    move(x, y)
    time.sleep(0.05)
    xtest.fake_input(D, X.ButtonPress, button)
    D.sync()
    time.sleep(0.05)
    xtest.fake_input(D, X.ButtonRelease, button)
    D.sync()


def drag(x0, y0, x1, y1, button=1, steps=20):
    move(x0, y0)
    xtest.fake_input(D, X.ButtonPress, button)
    D.sync()
    for i in range(1, steps + 1):
        move(x0 + (x1 - x0) * i // steps, y0 + (y1 - y0) * i // steps)
        time.sleep(0.02)
    xtest.fake_input(D, X.ButtonRelease, button)
    D.sync()


def key(name):
    code = D.keysym_to_keycode(XK.string_to_keysym(name))
    xtest.fake_input(D, X.KeyPress, code)
    D.sync()
    time.sleep(0.05)
    xtest.fake_input(D, X.KeyRelease, code)
    D.sync()


def scroll(direction, n, x, y):
    move(x, y)
    b = 4 if direction == "up" else 5
    for _ in range(n):
        xtest.fake_input(D, X.ButtonPress, b)
        xtest.fake_input(D, X.ButtonRelease, b)
        D.sync()
        time.sleep(0.03)


def focus_window():
    w = win()
    w.set_input_focus(X.RevertToParent, X.CurrentTime)
    w.configure(stack_mode=X.Above)
    D.sync()


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "shot":
        shot(args[0])
    elif cmd == "move":
        move(int(args[0]), int(args[1]))
    elif cmd == "click":
        click(int(args[0]), int(args[1]))
    elif cmd == "key":
        key(args[0])
    elif cmd == "scroll":
        scroll(args[0], int(args[1]), int(args[2]), int(args[3]))
    elif cmd == "focus":
        focus_window()
