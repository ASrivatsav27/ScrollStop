"""Original motion-graphics clips for the Kinetik portfolio (concept brands).

usage: python3 render.py <clip> stills t1 t2 ...   -> PNG stills in stills/
       python3 render.py <clip> video               -> out/<clip>.mp4
"""
import math, os, random, subprocess, sys
import numpy as np
import cairocffi as cairo

FPS = 30
ORANGE = (1.0, 0.404, 0.0)
WHITE = (1, 1, 1)
BLACK = (0, 0, 0)


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# ---------------- easing ----------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def prog(t, a, b):
    return clamp((t - a) / (b - a))


def out_cubic(x):
    return 1 - (1 - x) ** 3


def in_out_cubic(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def out_back(x, s=1.9):
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def out_expo(x):
    return 1 if x >= 1 else 1 - 2 ** (-10 * x)


# ---------------- drawing helpers ----------------
def text(c, s, x, y, size, font="Archivo Black", color=WHITE, alpha=1.0, align="center", italic=False):
    """Draw s with its visual center (or left edge) at x, vertical center at y."""
    if alpha <= 0:
        return 0
    c.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    c.set_font_size(size)
    xb, yb, w, h, xa, ya = c.text_extents(s)
    if align == "center":
        px = x - (xb + w / 2)
    elif align == "left":
        px = x - xb
    else:
        px = x - (xb + w)
    py = y - (yb + h / 2)
    c.set_source_rgba(*color, alpha)
    c.move_to(px, py)
    c.show_text(s)
    return w


def text_w(c, s, size, font="Archivo Black"):
    c.select_font_face(font)
    c.set_font_size(size)
    return c.text_extents(s)[2]


def fit(c, s, width, font="Archivo Black", maxsize=900):
    w = text_w(c, s, 100, font)
    return min(maxsize, 100 * width / max(w, 1))


def outline_text(c, s, x, y, size, font="Archivo Black", color=WHITE, lw=4, alpha=1.0):
    c.select_font_face(font)
    c.set_font_size(size)
    xb, yb, w, h, _, _ = c.text_extents(s)
    c.move_to(x - (xb + w / 2), y - (yb + h / 2))
    c.text_path(s)
    c.set_source_rgba(*color, alpha)
    c.set_line_width(lw)
    c.stroke()


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def pill(c, s, x, y, size, bg=ORANGE, fg=WHITE, alpha=1.0, glow=True, font="Archivo Black"):
    if alpha <= 0:
        return
    w = text_w(c, s, size, font) + size * 2.2
    h = size * 2.3
    if glow:
        for i in range(6, 0, -1):
            rrect(c, x - w / 2 - i * 4, y - h / 2 - i * 4, w + i * 8, h + i * 8, h / 2 + i * 4)
            c.set_source_rgba(*bg, 0.05 * alpha)
            c.fill()
    rrect(c, x - w / 2, y - h / 2, w, h, h * 0.3)
    c.set_source_rgba(*bg, alpha)
    c.fill()
    text(c, s, x, y, size, font, fg, alpha)


def radial_glow(c, x, y, r, color, alpha):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *color, alpha)
    g.add_color_stop_rgba(1, *color, 0)
    c.set_source(g)
    c.paint()


def vignette(c, W, H, a=0.65):
    g = cairo.RadialGradient(W / 2, H / 2, min(W, H) * 0.35, W / 2, H / 2, max(W, H) * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, a)
    c.set_source(g)
    c.paint()


_GRAIN = {}


def grain(c, W, H, frame, a=0.10):
    key = (W, H)
    if key not in _GRAIN:
        rng = np.random.default_rng(7)
        surfs = []
        for _ in range(4):
            g = rng.integers(0, 256, (H, W), dtype=np.uint8)
            arr = np.empty((H, W, 4), dtype=np.uint8)
            arr[..., 0] = arr[..., 1] = arr[..., 2] = g
            arr[..., 3] = 255
            s = cairo.ImageSurface.create_for_data(memoryview(arr.reshape(-1)), cairo.FORMAT_ARGB32, W, H)
            surfs.append((s, arr))
        _GRAIN[key] = surfs
    s, _ = _GRAIN[key][frame % 4]
    c.save()
    c.set_operator(cairo.OPERATOR_OVERLAY)
    c.set_source_surface(s, 0, 0)
    c.paint_with_alpha(a)
    c.restore()


def flash(c, t, at, dur=0.12, color=WHITE, peak=0.85):
    x = (t - at) / dur
    if 0 <= x <= 1:
        c.set_source_rgba(*color, peak * (1 - x))
        c.paint()


def shake(t, starts, amp=18, dur=0.25):
    dx = dy = 0
    for s in starts:
        x = (t - s) / dur
        if 0 <= x <= 1:
            k = amp * (1 - x)
            dx += k * math.sin(t * 90)
            dy += k * math.cos(t * 77)
    return dx, dy


def handle_bar(c, W, handle, t, accent=ORANGE):
    """Instagram-style top row (avatar + handle) and progress bar."""
    c.set_source_rgba(1, 1, 1, 0.25)
    c.rectangle(30, 22, W - 60, 4)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.95)
    c.rectangle(30, 22, (W - 60) * clamp(t / 8), 4)
    c.fill()
    c.arc(58, 70, 22, 0, 2 * math.pi)
    c.set_source_rgb(*accent)
    c.fill()
    text(c, "K", 58, 70, 22, "Archivo Black", WHITE)
    text(c, handle, 92, 70, 22, "DejaVu Sans Mono", WHITE, 0.95, align="left")
    text(c, "CONCEPT", W - 40, 70, 16, "DejaVu Sans Mono", accent, 0.9, align="right")


# =====================================================================
# Clip 1: EMBER ROAST — coffee promo (9:16)
# =====================================================================
def ember(c, t, f, W=720, H=1280):
    bg = hexc("#140904")
    c.set_source_rgb(*bg)
    c.paint()
    radial_glow(c, W / 2 + 120 * math.sin(t * 0.7), H * 0.45, 700, hexc("#ff6a00"), 0.35 + 0.08 * math.sin(t * 3))
    dx, dy = shake(t, [0.05, 1.25, 2.45], 14)
    c.save()
    c.translate(dx, dy)
    words = [("WAKE", 0.0, 1.2), ("UP", 1.2, 2.4), ("LOUD.", 2.4, 3.6)]
    for w, a, b in words:
        if a <= t < b:
            p = out_back(prog(t, a, a + 0.35))
            size = fit(c, w, W * 0.86, maxsize=420)
            c.save()
            c.translate(W / 2, H * 0.47)
            c.scale(0.4 + 0.6 * p, 0.4 + 0.6 * p)
            c.rotate(-0.06)
            text(c, w, 0, 0, size, color=hexc("#fff3e6"))
            c.restore()
            # echo outline behind
            outline_text(c, w, W / 2, H * 0.47 + 150 * (1 - prog(t, a, b)), size * 0.9, color=ORANGE, lw=3, alpha=0.5)
    c.restore()
    for s in (0.0, 1.2, 2.4, 3.6):
        flash(c, t, s, 0.1, hexc("#ffb36b"), 0.7)

    # 3.6–6.2: cup + steam + product name
    if 3.6 <= t < 6.3:
        p = out_cubic(prog(t, 3.6, 4.1))
        cx, cy = W / 2, H * 0.56 + 200 * (1 - p)
        # steam
        c.set_line_width(10)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i, ox in enumerate((-60, 0, 60)):
            c.set_source_rgba(1, 0.9, 0.8, 0.55 * p)
            y0 = cy - 160
            c.move_to(cx + ox, y0)
            for k in range(1, 7):
                yy = y0 - k * 32
                xx = cx + ox + 22 * math.sin(t * 5 + k * 0.9 + i)
                c.line_to(xx, yy)
            c.stroke()
        # cup body
        c.move_to(cx - 150, cy - 130)
        c.line_to(cx + 150, cy - 130)
        c.line_to(cx + 115, cy + 140)
        c.line_to(cx - 115, cy + 140)
        c.close_path()
        c.set_source_rgba(*hexc("#fff3e6"), p)
        c.fill()
        c.rectangle(cx - 160, cy - 150, 320, 34)
        c.set_source_rgba(*ORANGE, p)
        c.fill()
        c.rectangle(cx - 132, cy - 20, 264, 70)
        c.set_source_rgba(*hexc("#2a1206"), p)
        c.fill()
        text(c, "NO.07", cx, cy + 15, 44, color=hexc("#fff3e6"), alpha=p)
        q = out_expo(prog(t, 4.0, 4.6))
        text(c, "COLD BREW", W / 2 - 400 * (1 - q), H * 0.2, fit(c, "COLD BREW", W * 0.82), color=WHITE, alpha=q)
        q2 = out_expo(prog(t, 4.3, 4.9))
        text(c, "slow-steeped for 18 hours", W / 2 + 400 * (1 - q2), H * 0.27, 32, "Inter", (1, 0.85, 0.7), q2)
    # 6.2–8: logo lockup
    if t >= 6.2:
        p = prog(t, 6.2, 7.0)
        c.set_source_rgb(*bg)
        c.paint_with_alpha(out_cubic(prog(t, 6.2, 6.4)))
        radial_glow(c, W / 2, H * 0.45, 500, ORANGE, 0.35)
        c.set_line_width(10)
        c.set_source_rgb(*ORANGE)
        c.arc(W / 2, H * 0.42, 190, -math.pi / 2, -math.pi / 2 + 2 * math.pi * in_out_cubic(p))
        c.stroke()
        a = out_cubic(prog(t, 6.5, 7.0))
        text(c, "EMBER", W / 2, H * 0.40, 78, color=WHITE, alpha=a)
        text(c, "ROAST", W / 2, H * 0.445, 56, color=ORANGE, alpha=a)
        text(c, "small batch  •  big mornings", W / 2, H * 0.6, 30, "Inter", (1, 0.85, 0.7), out_cubic(prog(t, 6.8, 7.3)))
        pill(c, "ORDER NOW", W / 2, H * 0.7, 30, alpha=out_back(prog(t, 7.0, 7.4)) if t < 7.4 else 1)
    vignette(c, W, H, 0.6)
    grain(c, W, H, f, 0.12)
    handle_bar(c, W, "@ember.roast", t)


# =====================================================================
# Clip 2: IRONWORKS GYM — launch ad (9:16)
# =====================================================================
def ironworks(c, t, f, W=720, H=1280):
    red = hexc("#e3221b")
    beats = [0.0, 0.45, 0.9, 1.35, 1.8, 2.25, 2.7]
    words = ["NO", "DAYS", "OFF", "NO", "EXCUSES", "JUST", "WORK"]
    idx = max(i for i, b in enumerate(beats) if t >= b) if t < 3.2 else None
    if idx is not None:
        inv = idx % 2 == 1
        c.set_source_rgb(*(red if inv else BLACK))
        c.paint()
        dx, dy = shake(t, beats, 22, 0.2)
        w = words[idx]
        size = fit(c, w, W * 0.92, "Anton", 560)
        p = out_expo(prog(t, beats[idx], beats[idx] + 0.18))
        c.save()
        c.translate(W / 2 + dx, H / 2 + dy)
        c.scale(1.35 - 0.35 * p, 1.35 - 0.35 * p)
        for k in range(3, 0, -1):
            text(c, w, k * 10, k * 10, size, "Anton", WHITE if inv else red, 0.12)
        text(c, w, 0, 0, size, "Anton", BLACK if inv else WHITE)
        c.restore()
        # diagonal stripes bottom
        c.save()
        c.rectangle(0, H - 120, W, 120)
        c.clip()
        for i in range(-2, 14):
            x = i * 70 - (t * 300) % 70
            c.move_to(x, H)
            c.line_to(x + 35, H)
            c.line_to(x + 155, H - 120)
            c.line_to(x + 120, H - 120)
            c.close_path()
            c.set_source_rgb(*(BLACK if inv else red))
            c.fill()
        c.restore()
    else:
        c.set_source_rgb(0.03, 0.03, 0.03)
        c.paint()
        radial_glow(c, W / 2, H * 0.5, 600, red, 0.28)
        if t < 6.0:
            # barbell rising + rep counter
            reps = int(clamp((t - 3.2) / 2.6) * 12) + 1 if t >= 3.2 else 1
            rep_t = ((t - 3.2) * 12 / 2.6) % 1
            lift = math.sin(rep_t * math.pi)
            by = H * 0.6 - 260 * lift
            c.set_source_rgb(0.75, 0.75, 0.78)
            c.rectangle(60, by - 10, W - 120, 20)
            c.fill()
            for side in (-1, 1):
                for k, (pw, ph) in enumerate(((40, 260), (34, 200), (28, 150))):
                    x = W / 2 + side * (210 + k * 44) - pw / 2
                    rrect(c, x, by - ph / 2, pw, ph, 8)
                    c.set_source_rgb(*(red if k == 0 else (0.12, 0.12, 0.12)))
                    c.fill()
            text(c, f"{reps:02d}", W / 2, H * 0.18, 210, "Anton", WHITE)
            text(c, "REPS", W / 2, H * 0.275, 40, "Archivo Black", red)
            text(c, "BUILT DIFFERENT", W / 2, H * 0.82, fit(c, "BUILT DIFFERENT", W * 0.8, "Anton"), "Anton", WHITE, out_cubic(prog(t, 3.4, 3.9)))
        else:
            a = out_cubic(prog(t, 6.0, 6.4))
            for i in range(5):
                c.rectangle(0, H * 0.33 + i * 26, W * out_expo(prog(t, 6.0 + i * 0.05, 6.5 + i * 0.05)), 12)
                c.set_source_rgba(*red, 0.9)
                c.fill()
            text(c, "IRONWORKS", W / 2, H * 0.47, fit(c, "IRONWORKS", W * 0.85, "Anton"), "Anton", WHITE, a)
            text(c, "STRENGTH CLUB", W / 2, H * 0.535, 34, "Archivo Black", red, a)
            pill(c, "FIRST WEEK FREE", W / 2, H * 0.66, 30, bg=red, alpha=out_back(prog(t, 6.5, 6.9)) if t < 6.9 else 1)
            text(c, "open 5am – 11pm", W / 2, H * 0.74, 28, "Inter", (0.85, 0.85, 0.85), out_cubic(prog(t, 6.8, 7.2)))
    for b in beats + [3.2, 6.0]:
        flash(c, t, b, 0.08, WHITE, 0.6)
    vignette(c, W, H, 0.55)
    grain(c, W, H, f, 0.14)
    handle_bar(c, W, "@ironworks.club", t, red)


# =====================================================================
# Clip 3: VOLT RUNNERS — sneaker drop (9:16)
# =====================================================================
def volt(c, t, f, W=720, H=1280):
    navy = hexc("#070b1f")
    lime = hexc("#c8ff3c")
    c.set_source_rgb(*navy)
    c.paint()
    radial_glow(c, W / 2, H / 2, 650, hexc("#2b4bff"), 0.35)
    # speed lines
    rnd = random.Random(3)
    speed = 1.0 + 2.5 * prog(t, 3.0, 3.6)
    for i in range(38):
        y = rnd.uniform(0, H)
        ln = rnd.uniform(80, 320)
        sp = rnd.uniform(600, 1400) * speed
        x = (rnd.uniform(0, W + 400) - t * sp) % (W + 400) - 200
        c.set_source_rgba(*(lime if i % 5 == 0 else WHITE), 0.10 + 0.25 * (i % 5 == 0))
        c.rectangle(x, y, ln, 3)
        c.fill()
    if t < 3.0:
        n = 3 - int(t)
        lt = t - int(t)
        p = out_back(prog(lt, 0, 0.3))
        r = 230 + 40 * lt
        c.set_line_width(14)
        c.set_source_rgba(*lime, 0.3)
        c.arc(W / 2, H / 2, r, 0, 2 * math.pi)
        c.stroke()
        c.set_source_rgb(*lime)
        c.arc(W / 2, H / 2, r, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - lt))
        c.stroke()
        c.save()
        c.translate(W / 2, H / 2)
        c.scale(max(p, 0.01), max(p, 0.01))
        text(c, str(n), 0, 0, 380, "Anton", WHITE)
        c.restore()
        text(c, "THE DROP", W / 2, H * 0.2, 56, "Archivo Black", lime)
    elif t < 6.0:
        p = out_expo(prog(t, 3.0, 3.4))
        # chevrons
        for i in range(5):
            x = W * 0.15 + i * 70 + ((t * 260) % 70)
            c.set_line_width(16)
            c.set_source_rgba(*lime, 0.25 + 0.15 * i)
            c.move_to(x, H * 0.72 - 50)
            c.line_to(x + 40, H * 0.72)
            c.line_to(x, H * 0.72 + 50)
            c.stroke()
        size = fit(c, "DROP 03", W * 0.9, "Anton")
        c.save()
        c.translate(W / 2 + 500 * (1 - p), H * 0.42)
        c.transform(cairo.Matrix(1, 0, -0.18, 1, 0, 0))
        text(c, "DROP 03", 6, 6, size, "Anton", lime, 0.9)
        text(c, "DROP 03", 0, 0, size, "Anton", WHITE)
        c.restore()
        q = out_expo(prog(t, 3.5, 3.9))
        text(c, "VOLT ONE  /  GLOW LIME", W / 2 - 500 * (1 - q), H * 0.53, 34, "Archivo Black", lime, q)
        q2 = out_cubic(prog(t, 4.2, 4.7))
        for i, (k, v) in enumerate((("WEIGHT", "212 G"), ("DROP", "8 MM"), ("FOAM", "VOLTCELL"))):
            yy = H * 0.84 + i * 0
            xx = W * (0.2 + 0.3 * i)
            a = out_cubic(prog(t, 4.2 + i * 0.12, 4.6 + i * 0.12))
            text(c, k, xx, H * 0.82, 20, "DejaVu Sans Mono", (0.7, 0.75, 1), a)
            text(c, v, xx, H * 0.855, 32, "Archivo Black", WHITE, a)
    else:
        a = out_cubic(prog(t, 6.0, 6.4))
        # bolt
        s = out_back(prog(t, 6.0, 6.4))
        c.save()
        c.translate(W / 2, H * 0.36)
        c.scale(max(s, 0.01), max(s, 0.01))
        pts = [(20, -150), (-80, 20), (-10, 20), (-40, 150), (80, -30), (10, -30), (50, -150)]
        c.move_to(*pts[0])
        for pt in pts[1:]:
            c.line_to(*pt)
        c.close_path()
        c.set_source_rgb(*lime)
        c.fill()
        c.restore()
        text(c, "VOLT RUNNERS", W / 2, H * 0.55, fit(c, "VOLT RUNNERS", W * 0.85, "Anton"), "Anton", WHITE, a)
        text(c, "12.20  •  10:00 AM", W / 2, H * 0.62, 36, "Archivo Black", lime, out_cubic(prog(t, 6.4, 6.8)))
        pill(c, "SET A REMINDER", W / 2, H * 0.72, 28, bg=lime, fg=navy, alpha=out_back(prog(t, 6.7, 7.1)) if t < 7.1 else 1)
    for b in (0, 1, 2, 3.0, 6.0):
        flash(c, t, b, 0.1, lime, 0.4)
    vignette(c, W, H, 0.55)
    grain(c, W, H, f, 0.10)
    handle_bar(c, W, "@volt.runners", t, lime)


# =====================================================================
# Clip 4: THE FOUNDERS TAPE — podcast clip with animated captions (9:16)
# =====================================================================
CAPTION = [
    ("The", 0.3), ("first", 0.55), ("three", 0.8), ("seconds", 1.05), ("decide", 1.5), ("everything.", 1.85),
    ("Lose", 2.7), ("them", 2.95), ("there", 3.2), ("and", 3.55), ("you", 3.75), ("never", 3.95),
    ("get", 4.3), ("them", 4.5), ("back.", 4.7),
]


def founders(c, t, f, W=720, H=1280):
    bg = hexc("#0e0e10")
    c.set_source_rgb(*bg)
    c.paint()
    radial_glow(c, W / 2, H * 0.36, 520, ORANGE, 0.22)
    # host "frame": framed avatar card
    p = out_cubic(prog(t, 0, 0.4))
    cx, cy = W / 2, H * 0.34
    rrect(c, 80, cy - 260, W - 160, 520, 36)
    c.set_source_rgba(1, 1, 1, 0.06 * p)
    c.fill()
    # mic + avatar ring pulsing with voice
    amp = 0.5 + 0.5 * abs(math.sin(t * 9) * math.sin(t * 3.3)) if t < 5.4 else 0.2
    for k in range(3):
        c.set_source_rgba(*ORANGE, 0.12 * (3 - k) * amp)
        c.arc(cx, cy - 30, 130 + k * 24 + 20 * amp, 0, 2 * math.pi)
        c.fill()
    c.arc(cx, cy - 30, 120, 0, 2 * math.pi)
    c.set_source_rgb(0.16, 0.16, 0.18)
    c.fill()
    text(c, "JR", cx, cy - 30, 96, "Archivo Black", WHITE, p)
    # waveform
    for i in range(40):
        x = 120 + i * (W - 240) / 39
        h = 8 + 70 * amp * abs(math.sin(i * 0.7 + t * 12)) * (0.4 + 0.6 * abs(math.sin(i * 0.31)))
        rrect(c, x - 4, cy + 170 - h / 2, 8, h, 4)
        c.set_source_rgba(1, 1, 1, 0.75 * p)
        c.fill()
    text(c, "THE FOUNDERS TAPE  •  EP 12", W / 2, cy - 225, 22, "DejaVu Sans Mono", (1, 1, 1), 0.7 * p)
    # captions: chunk of up to 3 words, current word highlighted
    if t < 5.6:
        cur = max([i for i, (_, s) in enumerate(CAPTION) if t >= s], default=-1)
        if cur >= 0:
            start = (cur // 3) * 3
            chunk = CAPTION[start:start + 3]
            size = 64
            ws = [text_w(c, w.upper(), size) for w, _ in chunk]
            gap = 22
            total = sum(ws) + gap * (len(ws) - 1)
            k = min(1.0, (W - 90) / total)
            size *= k
            ws = [w * k for w in ws]
            gap *= k
            total *= k
            x = W / 2 - total / 2
            y = H * 0.70
            for j, (w, s) in enumerate(chunk):
                if t < s:
                    x += ws[j] + gap
                    continue
                pop = out_back(prog(t, s, s + 0.15))
                active = start + j == cur
                c.save()
                c.translate(x + ws[j] / 2, y)
                c.scale(0.6 + 0.4 * pop, 0.6 + 0.4 * pop)
                if active:
                    rrect(c, -ws[j] / 2 - 12, -size * 0.72, ws[j] + 24, size * 1.44, 14)
                    c.set_source_rgb(*ORANGE)
                    c.fill()
                text(c, w.upper(), 4, 4, size, "Archivo Black", BLACK, 0.6)
                text(c, w.upper(), 0, 0, size, "Archivo Black", WHITE)
                c.restore()
                x += ws[j] + gap
    else:
        a = out_cubic(prog(t, 5.6, 6.0))
        text(c, "FULL EPISODE", W / 2, H * 0.68, 64, "Archivo Black", WHITE, a)
        text(c, "LINK IN BIO", W / 2, H * 0.74, 64, "Archivo Black", ORANGE, out_cubic(prog(t, 5.8, 6.2)))
        pill(c, "▶  LISTEN NOW", W / 2, H * 0.84, 28, alpha=out_back(prog(t, 6.2, 6.6)) if t < 6.6 else 1, font="DejaVu Sans")
    vignette(c, W, H, 0.5)
    grain(c, W, H, f, 0.08)
    handle_bar(c, W, "@founders.tape", t)


# =====================================================================
# Hero loop (16:9) — abstract kinetic background, seamless over 10s
# =====================================================================
def hero(c, t, f, W=1280, H=720, D=10.0):
    ph = 2 * math.pi * t / D
    c.set_source_rgb(0.02, 0.01, 0.0)
    c.paint()
    radial_glow(c, W * (0.5 + 0.25 * math.sin(ph)), H * (0.5 + 0.2 * math.cos(ph)), 700, ORANGE, 0.35)
    radial_glow(c, W * (0.5 - 0.3 * math.sin(ph)), H * 0.6, 500, hexc("#ff2d00"), 0.18)
    # rotating rings
    for k in range(6):
        r = 120 + k * 75
        c.set_line_width(2 + (k % 2) * 3)
        c.set_source_rgba(*ORANGE, 0.25 - k * 0.03)
        a0 = ph * (1 if k % 2 else -1) * (1 + k * 0) + k
        c.arc(W * 0.68, H * 0.5, r, a0, a0 + math.pi * (0.6 + 0.25 * k % 3))
        c.stroke()
    # diagonal bands sliding (period D)
    c.save()
    c.transform(cairo.Matrix(1, 0, -0.5, 1, 0, 0))
    for i in range(8):
        x = ((i * 260 + t / D * 2080) % 2080) - 400
        c.rectangle(x, 0, 60 if i % 3 else 14, H)
        c.set_source_rgba(1, 1, 1, 0.035 if i % 3 else 0.09)
        c.fill()
    c.restore()
    # dot grid pulse
    for gx in range(0, W, 48):
        for gy in range(0, H, 48):
            d = math.hypot(gx - W * 0.68, gy - H * 0.5)
            a = 0.5 + 0.5 * math.sin(d / 40 - ph * 3)
            c.arc(gx, gy, 1.6, 0, 2 * math.pi)
            c.set_source_rgba(1, 0.6, 0.3, 0.08 + 0.2 * a * (d < 520))
            c.fill()
    vignette(c, W, H, 0.7)
    grain(c, W, H, f, 0.12)


# =====================================================================
# KINETIK logo reveal (16:9, wide-safe for the services frame)
# =====================================================================
def logo(c, t, f, W=1280, H=720):
    c.set_source_rgb(0, 0, 0)
    c.paint()
    letters = "KINETIK"
    size = 190
    ws = [text_w(c, l, size) for l in letters]
    gap = 6
    total = sum(ws) + gap * 6
    # orange wipe bars
    for i in range(3):
        p = in_out_cubic(prog(t, 0.1 + i * 0.08, 0.8 + i * 0.08))
        q = in_out_cubic(prog(t, 0.9 + i * 0.08, 1.5 + i * 0.08))
        x0, x1 = W * q, W * p
        if x1 > x0:
            c.rectangle(x0, H / 2 - 120 + i * 80, x1 - x0, 80)
            c.set_source_rgb(*(ORANGE if i != 1 else WHITE))
            c.fill()
    x = W / 2 - total / 2
    for i, l in enumerate(letters):
        p = out_back(prog(t, 1.0 + i * 0.07, 1.45 + i * 0.07))
        a = prog(t, 1.0 + i * 0.07, 1.2 + i * 0.07)
        c.save()
        c.translate(x + ws[i] / 2, H / 2 + 160 * (1 - p))
        c.rotate(0.3 * (1 - p) * (1 if i % 2 else -1))
        text(c, l, 0, 0, size, "Archivo Black", WHITE, a)
        c.restore()
        x += ws[i] + gap
    # underline + tagline
    u = out_expo(prog(t, 2.0, 2.6))
    c.rectangle(W / 2 - total / 2, H / 2 + 112, total * u, 10)
    c.set_source_rgb(*ORANGE)
    c.fill()
    text(c, "EDIT  •  MOTION  •  CONTENT", W / 2, H / 2 + 165, 30, "DejaVu Sans Mono", WHITE, out_cubic(prog(t, 2.4, 2.9)))
    # gentle drift hold + glint
    g = prog(t, 3.2, 4.0)
    if 0 < g < 1:
        gx = -200 + (W + 400) * g
        lg = cairo.LinearGradient(gx - 120, 0, gx + 120, 0)
        lg.add_color_stop_rgba(0, 1, 1, 1, 0)
        lg.add_color_stop_rgba(0.5, 1, 1, 1, 0.25)
        lg.add_color_stop_rgba(1, 1, 1, 1, 0)
        c.rectangle(0, H / 2 - 120, W, 240)
        c.set_source(lg)
        c.fill()
    vignette(c, W, H, 0.5)
    grain(c, W, H, f, 0.08)


CLIPS = {
    "ember": (ember, 720, 1280, 8.0),
    "ironworks": (ironworks, 720, 1280, 8.0),
    "volt": (volt, 720, 1280, 8.0),
    "founders": (founders, 720, 1280, 8.0),
    "hero": (hero, 1280, 720, 10.0),
    "logo": (logo, 1280, 720, 6.0),
}


def frame_surface(fn, W, H, t, f):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    c.set_antialias(cairo.ANTIALIAS_GOOD)
    fn(c, t, f)
    s.flush()
    return s


def main():
    name, mode = sys.argv[1], sys.argv[2]
    fn, W, H, D = CLIPS[name]
    if mode == "stills":
        os.makedirs("stills", exist_ok=True)
        for ts in sys.argv[3:]:
            t = float(ts)
            frame_surface(fn, W, H, t, int(t * FPS)).write_to_png(f"stills/{name}_{ts}.png")
        return
    os.makedirs("out", exist_ok=True)
    tmp = f"out/{name}.tmp.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
           "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(D * FPS)
    for f in range(n):
        s = frame_surface(fn, W, H, f / FPS, f)
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"out/{name}.mp4")


if __name__ == "__main__":
    main()
