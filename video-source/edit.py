"""Edit real stock footage into Kinetik concept reels.

usage: python3 edit.py <reel> stills t1 t2 ...  |  python3 edit.py <reel> video
Footage: Mixkit (free license) and Pexels (free license), in raw/.
"""
import math, os, subprocess, sys
import numpy as np
import cairocffi as cairo

sys.path.insert(0, "/home/claude/kinetik-video")
from render import (text, text_w, fit, outline_text, rrect, pill, radial_glow, vignette, grain, flash,
                    shake, prog, clamp, out_cubic, out_back, out_expo, in_out_cubic, hexc, ORANGE, WHITE, BLACK)

FPS = 30
RAW = "/home/claude/edit/raw/"

GRADES = {
    "warm": "eq=contrast=1.12:saturation=1.18:gamma=0.95,colorbalance=rs=0.06:gs=0.01:bs=-0.06:rh=0.04:bh=-0.04",
    "cool": "eq=contrast=1.18:saturation=0.9:gamma=0.92,colorbalance=rs=-0.04:bs=0.06:rh=0.03:bh=-0.02",
    "punch": "eq=contrast=1.15:saturation=1.25:gamma=0.97,colorbalance=bs=0.03:gh=0.02",
    "neutral": "eq=contrast=1.08:saturation=1.05",
}


def seg_frames(file, start, dur, W, H, cx=0.5, speed=1.0, grade="neutral"):
    """Decode a segment as BGRA frames already cropped to W x H and graded."""
    n = round(dur * FPS)
    # cover-scale then crop around cx
    vf = (f"setpts=PTS/{speed},fps={FPS},"
          f"scale=w='if(gt(a,{W}/{H}),-2,{W})':h='if(gt(a,{W}/{H}),{H},-2)':flags=lanczos,"
          f"crop={W}:{H}:x='clip(iw*{cx}-{W}/2,0,iw-{W})':y='(ih-{H})/2',"
          f"{GRADES[grade]},format=bgra")
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", RAW + file, "-t", str(dur * speed + 0.2),
           "-vf", vf, "-an", "-f", "rawvideo", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = W * H * 4
    last = None
    for _ in range(n):
        b = p.stdout.read(size)
        if len(b) == size:
            last = b
        yield bytearray(last)
    p.stdout.close()
    p.wait()


def compose(fr, W, H, zoom=1.0):
    """Paint a BGRA frame onto a new surface, optionally zoomed about the centre."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    src = cairo.ImageSurface.create_for_data(fr, cairo.FORMAT_ARGB32, W, H)
    if zoom != 1.0:
        c.translate(W / 2, H / 2)
        c.scale(zoom, zoom)
        c.translate(-W / 2, -H / 2)
    c.set_source_surface(src, 0, 0)
    c.get_source().set_filter(cairo.FILTER_GOOD)
    c.paint()
    c.identity_matrix()
    return s, c


def darken(c, a):
    c.set_source_rgba(0, 0, 0, a)
    c.paint()


def bottom_shade(c, W, H, a=0.75, frac=0.45):
    g = cairo.LinearGradient(0, H * (1 - frac), 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, a)
    c.set_source(g)
    c.rectangle(0, H * (1 - frac), W, H * frac)
    c.fill()


def top_shade(c, W, H, a=0.6, frac=0.18):
    g = cairo.LinearGradient(0, 0, 0, H * frac)
    g.add_color_stop_rgba(0, 0, 0, 0, a)
    g.add_color_stop_rgba(1, 0, 0, 0, 0)
    c.set_source(g)
    c.rectangle(0, 0, W, H * frac)
    c.fill()


def handle_bar(c, W, handle, t, D, accent=ORANGE):
    c.set_source_rgba(1, 1, 1, 0.3)
    c.rectangle(30, 22, W - 60, 4)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.95)
    c.rectangle(30, 22, (W - 60) * clamp(t / D), 4)
    c.fill()
    c.arc(58, 70, 22, 0, 2 * math.pi)
    c.set_source_rgb(*accent)
    c.fill()
    text(c, "S", 58, 70, 22, "Archivo Black", WHITE if accent != hexc("#c8ff3c") else BLACK)
    text(c, handle, 92, 70, 22, "DejaVu Sans Mono", WHITE, 0.95, align="left")
    text(c, "CONCEPT", W - 40, 70, 16, "DejaVu Sans Mono", accent, 0.95, align="right")


def slam(c, word, W, y, t, t0, size=None, font="Archivo Black", color=WHITE, rot=-0.05, accent=ORANGE, maxw=0.88):
    p = out_back(prog(t, t0, t0 + 0.28))
    size = size or fit(c, word, W * maxw, font, 400)
    c.save()
    c.translate(W / 2, y)
    sc = max(0.01, 0.45 + 0.55 * p)
    c.scale(sc, sc)
    c.rotate(rot)
    text(c, word, 6, 6, size, font, accent, 0.9)
    text(c, word, 0, 0, size, font, color)
    c.restore()


def beat_track(path, D, bpm=120, style="hype"):
    """Original simple beat (kick/snare/hat/sub) so the reels post with sound."""
    sr = 44100
    n = int(D * sr)
    out = np.zeros(n)
    beat = 60 / bpm
    t = np.arange(int(0.5 * sr)) / sr
    kick = np.sin(2 * np.pi * (50 + 110 * np.exp(-t * 30)) * t) * np.exp(-t * 9)
    snare = (np.random.default_rng(1).normal(0, 1, t.size) * np.exp(-t * 22)) * 0.45 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 18) * 0.3
    hat = np.random.default_rng(2).normal(0, 1, t.size) * np.exp(-t * 90) * 0.18
    hat = np.diff(hat, prepend=0)
    notes = [55, 55, 65.4, 49] if style == "hype" else [65.4, 73.4, 55, 61.7]
    for i in range(int(D / beat * 2) + 1):
        pos = int(i * beat / 2 * sr)
        if pos >= n:
            break
        def add(sig, g=1.0):
            e = min(n, pos + sig.size)
            out[pos:e] += sig[: e - pos] * g
        add(hat, 1.0 if i % 2 else 0.6)
        if i % 2 == 0:
            q = i // 2
            if q % 4 in (0, 2) or (style == "hype" and q % 8 == 7):
                add(kick, 1.0)
            if q % 4 in (1, 3):
                add(snare, 0.9)
            f = notes[(q // 4) % 4]
            tt = np.arange(int(beat * sr)) / sr
            add(np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.5) * 0.35)
    fade = int(0.6 * sr)
    out[-fade:] *= np.linspace(1, 0, fade)
    out = out / (np.abs(out).max() + 1e-9) * 0.85
    pcm = (out * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


# =====================================================================
# EMBER ROAST — coffee (warm)
# =====================================================================
EMBER_SEGS = [
    # file, start, dur, cx, speed, grade
    ("kinetik_coffee_5_mixkit-4985.mp4", 9.0, 1.5, 0.5, 1.0, "warm"),
    ("kinetik_coffee_4_mixkit-3572.mp4", 1.0, 1.5, 0.42, 1.0, "warm"),
    ("kinetik_coffee_2_mixkit-41865.mp4", 3.0, 1.5, 0.5, 1.0, "warm"),
    ("kinetik_coffee_1_pexels-35035084.mp4", 0.3, 3.0, 0.5, 1.0, "warm"),
    ("kinetik_coffee_3_mixkit-810.mp4", 12.0, 2.5, 0.6, 1.3, "warm"),
    ("kinetik_coffee_3_mixkit-810.mp4", 26.0, 2.0, 0.6, 1.0, "warm"),
]


def ember_overlay(c, t, f, W, H, D):
    top_shade(c, W, H)
    cuts = [0, 1.5, 3.0, 4.5, 7.5, 10.0]
    words = [("WAKE", 0), ("UP", 1.5), ("LOUD.", 3.0)]
    for w, t0 in words:
        if t0 <= t < t0 + 1.5:
            darken(c, 0.25)
            slam(c, w, W, H * 0.5, t, t0, color=hexc("#fff3e6"))
    if 4.5 <= t < 7.5:
        bottom_shade(c, W, H, 0.85, 0.5)
        q = out_expo(prog(t, 4.6, 5.0))
        text(c, "COLD BREW", W / 2 - 500 * (1 - q), H * 0.74, fit(c, "COLD BREW", W * 0.84), color=WHITE, alpha=q)
        q2 = out_expo(prog(t, 4.9, 5.3))
        c.save()
        c.translate(W / 2 + 500 * (1 - q2), H * 0.81)
        rrect(c, -90, -30, 180, 60, 12)
        c.set_source_rgba(*ORANGE, q2)
        c.fill()
        text(c, "NO.07", 0, 0, 36, color=WHITE, alpha=q2)
        c.restore()
        text(c, "slow-steeped for 18 hours", W / 2, H * 0.875, 30, "Inter", (1, 0.88, 0.75), out_cubic(prog(t, 5.4, 5.9)))
    if 7.5 <= t < 10.0:
        bottom_shade(c, W, H, 0.8, 0.4)
        for i, line in enumerate(("SMALL BATCH.", "BIG MORNINGS.")):
            a = out_expo(prog(t, 7.6 + i * 0.35, 8.0 + i * 0.35))
            text(c, line, W / 2, H * (0.79 + i * 0.065), 56, color=WHITE if i == 0 else ORANGE, alpha=a)
    if t >= 10.0:
        darken(c, 0.62 * out_cubic(prog(t, 10.0, 10.3)))
        p = prog(t, 10.0, 10.8)
        c.set_line_width(10)
        c.set_source_rgb(*ORANGE)
        c.arc(W / 2, H * 0.43, 180, -math.pi / 2, -math.pi / 2 + 2 * math.pi * in_out_cubic(p))
        c.stroke()
        a = out_cubic(prog(t, 10.3, 10.8))
        text(c, "EMBER", W / 2, H * 0.41, 76, color=WHITE, alpha=a)
        text(c, "ROAST", W / 2, H * 0.455, 54, color=ORANGE, alpha=a)
        text(c, "small batch  •  big mornings", W / 2, H * 0.6, 30, "Inter", (1, 0.88, 0.75), out_cubic(prog(t, 10.6, 11.0)))
        pill(c, "ORDER NOW", W / 2, H * 0.69, 30, alpha=min(1, out_back(prog(t, 10.8, 11.2))))
    for x in cuts[1:]:
        flash(c, t, x, 0.08, hexc("#ffd2a6"), 0.35)


# =====================================================================
# IRONWORKS — gym (cool + red)
# =====================================================================
RED = hexc("#e3221b")
IRON_SEGS = [
    ("kinetik_gym_5_mixkit-52084.mp4", 7.0, 0.5, 0.5, 1.0, "cool"),
    ("kinetik_gym_2_mixkit-52088.mp4", 2.0, 0.5, 0.56, 1.0, "cool"),
    ("kinetik_gym_1_mixkit-52094.mp4", 1.0, 0.5, 0.5, 1.0, "cool"),
    ("kinetik_gym_5_mixkit-52084.mp4", 12.0, 0.5, 0.5, 1.0, "cool"),
    ("kinetik_gym_1_mixkit-52094.mp4", 2.2, 2.5, 0.5, 1.0, "cool"),
    ("kinetik_gym_2_mixkit-52088.mp4", 6.0, 2.0, 0.56, 1.0, "cool"),
    ("kinetik_gym_3_mixkit-52112.mp4", 0.3, 2.0, 0.45, 1.0, "cool"),
    ("kinetik_gym_5_mixkit-52084.mp4", 15.0, 1.5, 0.5, 1.0, "cool"),
    ("kinetik_gym_2_mixkit-52088.mp4", 8.5, 2.5, 0.56, 1.0, "cool"),
]


def iron_overlay(c, t, f, W, H, D):
    top_shade(c, W, H)
    beats = [0, 0.5, 1.0, 1.5]
    words = ["NO", "DAYS", "OFF", "EVER."]
    for i, b in enumerate(beats):
        if b <= t < b + 0.5:
            darken(c, 0.3)
            size = fit(c, words[i], W * 0.9, "Anton", 520)
            c.save()
            p = out_expo(prog(t, b, b + 0.15))
            c.translate(W / 2, H / 2)
            c.scale(1.3 - 0.3 * p, 1.3 - 0.3 * p)
            text(c, words[i], 10, 10, size, "Anton", RED, 0.9)
            text(c, words[i], 0, 0, size, "Anton", WHITE)
            c.restore()
    if 2.0 <= t < 4.5:
        bottom_shade(c, W, H, 0.85, 0.45)
        a = out_expo(prog(t, 2.1, 2.45))
        text(c, "BUILT", W / 2 - 400 * (1 - a), H * 0.77, 120, "Anton", WHITE, a)
        a2 = out_expo(prog(t, 2.35, 2.7))
        text(c, "DIFFERENT", W / 2 + 400 * (1 - a2), H * 0.865, fit(c, "DIFFERENT", W * 0.8, "Anton"), "Anton", RED, a2)
    if 4.5 <= t < 6.5:
        bottom_shade(c, W, H, 0.85, 0.4)
        for i, w in enumerate(("EVERY.", "SINGLE.", "REP.")):
            if t >= 4.6 + i * 0.45:
                text(c, w, W / 2, H * (0.74 + i * 0.075), 74, "Anton", RED if i == 2 else WHITE)
        reps = int(clamp((t - 4.5) / 2.0) * 12)
        text(c, f"{reps:02d}", W - 80, 170, 70, "Anton", WHITE, 0.9, align="right")
        text(c, "REPS", W - 80, 220, 22, "Archivo Black", RED, align="right")
    if 6.5 <= t < 8.5:
        bottom_shade(c, W, H, 0.8, 0.35)
        text(c, "STRENGTH  •  CONDITIONING  •  COMMUNITY", W / 2, H * 0.88, 22, "DejaVu Sans Mono", WHITE, out_cubic(prog(t, 6.6, 7.0)))
    if 8.5 <= t < 10.0:
        darken(c, 0.2)
        dx, dy = shake(t, [8.5], 16, 0.25)
        slam(c, "NO EXCUSES", W, H * 0.8 + dy, t, 8.5, font="Anton", accent=RED, rot=0)
    if t >= 9.5:
        a = out_cubic(prog(t, 9.5, 9.8))
        darken(c, 0.65 * a)
        for i in range(5):
            c.rectangle(0, H * 0.33 + i * 26, W * out_expo(prog(t, 9.5 + i * 0.05, 10.0 + i * 0.05)), 12)
            c.set_source_rgba(*RED, 0.95)
            c.fill()
        text(c, "IRONWORKS", W / 2, H * 0.47, fit(c, "IRONWORKS", W * 0.85, "Anton"), "Anton", WHITE, out_cubic(prog(t, 9.8, 10.2)))
        text(c, "STRENGTH CLUB", W / 2, H * 0.535, 34, "Archivo Black", RED, out_cubic(prog(t, 9.9, 10.3)))
        pill(c, "FIRST WEEK FREE", W / 2, H * 0.65, 30, bg=RED, alpha=min(1, out_back(prog(t, 10.3, 10.7))))
        text(c, "open 5am – 11pm", W / 2, H * 0.73, 28, "Inter", (0.9, 0.9, 0.9), out_cubic(prog(t, 10.6, 11.0)))
    for b in [0.5, 1.0, 1.5, 2.0, 4.5, 6.5, 8.5, 10.0]:
        flash(c, t, b, 0.07, WHITE, 0.45)


# =====================================================================
# VOLT RUNNERS — sneakers (punch + lime)
# =====================================================================
LIME = hexc("#c8ff3c")
NAVY = hexc("#070b1f")
VOLT_SEGS = [
    ("kinetik_sneaker_1_mixkit-15059.mp4", 2.0, 2.0, 0.64, 1.0, "punch"),
    ("kinetik_sneaker_2_mixkit-47879.mp4", 0.5, 1.0, 0.45, 1.0, "punch"),
    ("kinetik_sneaker_3_mixkit-32812.mp4", 1.0, 1.0, 0.5, 1.0, "punch"),
    ("kinetik_sneaker_3_mixkit-32812.mp4", 4.0, 3.0, 0.5, 0.6, "punch"),
    ("kinetik_sneaker_2_mixkit-47879.mp4", 3.5, 1.5, 0.45, 1.0, "punch"),
    ("kinetik_sneaker_1_mixkit-15059.mp4", 13.5, 3.5, 0.64, 1.0, "punch"),
]


def volt_overlay(c, t, f, W, H, D):
    top_shade(c, W, H)
    if t < 2.0:
        bottom_shade(c, W, H, 0.7, 0.4)
        a = out_expo(prog(t, 0.2, 0.6))
        text(c, "THE DROP", W / 2, H * 0.8, fit(c, "THE DROP", W * 0.8, "Anton"), "Anton", LIME, a)
        text(c, "is coming", W / 2, H * 0.885, 34, "Inter", WHITE, out_cubic(prog(t, 0.6, 1.0)))
    for i, (n, t0) in enumerate((("3", 2.0), ("2", 3.0), ("1", 3.0 + 0.5))):
        pass
    if 2.0 <= t < 4.0:
        n = "3" if t < 2.67 else ("2" if t < 3.33 else "1")
        lt = ((t - 2.0) % 0.667) / 0.667
        darken(c, 0.35)
        c.set_line_width(12)
        c.set_source_rgba(*LIME, 0.35)
        c.arc(W / 2, H / 2, 210, 0, 2 * math.pi)
        c.stroke()
        c.set_source_rgb(*LIME)
        c.arc(W / 2, H / 2, 210, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - lt))
        c.stroke()
        p = max(0.01, out_back(prog(lt, 0, 0.35)))
        c.save()
        c.translate(W / 2, H / 2)
        c.scale(p, p)
        text(c, n, 0, 0, 300, "Anton", WHITE)
        c.restore()
    if 4.0 <= t < 9.0:
        bottom_shade(c, W, H, 0.85, 0.45)
        p = out_expo(prog(t, 4.05, 4.4))
        size = fit(c, "DROP 03", W * 0.9, "Anton")
        c.save()
        c.translate(W / 2 + 500 * (1 - p), H * 0.74)
        c.transform(cairo.Matrix(1, 0, -0.18, 1, 0, 0))
        text(c, "DROP 03", 6, 6, size, "Anton", LIME, 0.95)
        text(c, "DROP 03", 0, 0, size, "Anton", WHITE)
        c.restore()
        q = out_expo(prog(t, 4.5, 4.9))
        text(c, "VOLT ONE  /  GLOW LIME", W / 2 - 500 * (1 - q), H * 0.83, 32, "Archivo Black", LIME, q)
        if t >= 7.0:
            for i, (k, v) in enumerate((("WEIGHT", "212 G"), ("DROP", "8 MM"), ("FOAM", "VOLTCELL"))):
                a = out_cubic(prog(t, 7.0 + i * 0.12, 7.4 + i * 0.12))
                xx = W * (0.2 + 0.3 * i)
                text(c, k, xx, H * 0.9, 18, "DejaVu Sans Mono", (0.8, 0.85, 1), a)
                text(c, v, xx, H * 0.93, 28, "Archivo Black", WHITE, a)
    if t >= 9.3:
        a = out_cubic(prog(t, 9.3, 9.6))
        c.set_source_rgba(*NAVY, 0.72 * a)
        c.paint()
        s = max(0.01, out_back(prog(t, 9.4, 9.8)))
        c.save()
        c.translate(W / 2, H * 0.37)
        c.scale(s, s)
        pts = [(20, -150), (-80, 20), (-10, 20), (-40, 150), (80, -30), (10, -30), (50, -150)]
        c.move_to(*pts[0])
        for pt in pts[1:]:
            c.line_to(*pt)
        c.close_path()
        c.set_source_rgb(*LIME)
        c.fill()
        c.restore()
        text(c, "VOLT RUNNERS", W / 2, H * 0.55, fit(c, "VOLT RUNNERS", W * 0.85, "Anton"), "Anton", WHITE, out_cubic(prog(t, 9.6, 10.0)))
        text(c, "12.20  •  10:00 AM", W / 2, H * 0.62, 36, "Archivo Black", LIME, out_cubic(prog(t, 9.9, 10.3)))
        pill(c, "SET A REMINDER", W / 2, H * 0.71, 28, bg=LIME, fg=NAVY, alpha=min(1, out_back(prog(t, 10.2, 10.6))))
    for b in (2.0, 3.0, 4.0, 7.0, 8.5):
        flash(c, t, b, 0.08, LIME, 0.3)


# =====================================================================
# FOUNDERS TAPE — podcast clip (talking head + captions)
# =====================================================================
FOUND_SEGS = [
    ("kinetik_podcast_1_mixkit-2955.mp4", 0.5, 12.0, 0.6, 1.0, "neutral"),
]
CAPTION = [
    ("The", 0.4), ("first", 0.62), ("three", 0.84), ("seconds", 1.06), ("decide", 1.55), ("everything.", 1.85),
    ("If", 2.8), ("you", 2.95), ("lose", 3.1), ("them", 3.35), ("there,", 3.55),
    ("you", 4.2), ("never", 4.4), ("get", 4.7), ("them", 4.88), ("back.", 5.06),
    ("So", 6.0), ("hook", 6.2), ("first,", 6.45), ("explain", 6.9), ("second.", 7.25),
    ("Every", 8.0), ("single", 8.25), ("time.", 8.55),
]


def founders_zoom(t):
    # punch-ins on key lines
    for a, b, z in ((1.5, 2.7, 1.12), (4.2, 5.8, 1.18), (6.9, 7.9, 1.12), (8.0, 9.4, 1.22)):
        if a <= t < b:
            return 1 + (z - 1) * out_expo(prog(t, a, a + 0.12))
    return 1.0


def founders_overlay(c, t, f, W, H, D):
    top_shade(c, W, H, 0.7, 0.22)
    text(c, "THE FOUNDERS TAPE  •  EP 12", W / 2, 135, 22, "DejaVu Sans Mono", WHITE, 0.85)
    if t < 9.6:
        bottom_shade(c, W, H, 0.55, 0.35)
        cur = max([i for i, (_, s) in enumerate(CAPTION) if t >= s], default=-1)
        if cur >= 0:
            groups = [(0, 3), (3, 6), (6, 9), (9, 11), (11, 13), (13, 16), (16, 19), (19, 21), (21, 24)]
            start, end = next((a, b) for a, b in groups if a <= cur < b)
            chunk = CAPTION[start:end]
            size = 66
            ws = [text_w(c, w.upper(), size) for w, _ in chunk]
            gap = 22
            total = sum(ws) + gap * (len(ws) - 1)
            k = min(1.0, (W - 90) / total)
            size *= k
            ws = [w * k for w in ws]
            gap *= k
            total *= k
            x = W / 2 - total / 2
            y = H * 0.76
            for j, (w, s) in enumerate(chunk):
                if t >= s:
                    pop = out_back(prog(t, s, s + 0.15))
                    c.save()
                    c.translate(x + ws[j] / 2, y)
                    c.scale(max(0.01, 0.6 + 0.4 * pop), max(0.01, 0.6 + 0.4 * pop))
                    if start + j == cur:
                        rrect(c, -ws[j] / 2 - 12, -size * 0.72, ws[j] + 24, size * 1.44, 14)
                        c.set_source_rgb(*ORANGE)
                        c.fill()
                    c.select_font_face("Archivo Black")
                    c.set_font_size(size)
                    xb, yb, tw, th, _, _ = c.text_extents(w.upper())
                    c.move_to(-(xb + tw / 2), -(yb + th / 2))
                    c.text_path(w.upper())
                    c.set_source_rgb(0, 0, 0)
                    c.set_line_width(8)
                    c.stroke_preserve()
                    c.set_source_rgb(1, 1, 1)
                    c.fill()
                    c.restore()
                x += ws[j] + gap
    else:
        a = out_cubic(prog(t, 9.6, 9.9))
        darken(c, 0.6 * a)
        text(c, "FULL EPISODE", W / 2, H * 0.62, 70, "Archivo Black", WHITE, a)
        text(c, "LINK IN BIO", W / 2, H * 0.685, 70, "Archivo Black", ORANGE, out_cubic(prog(t, 9.8, 10.1)))
        pill(c, "LISTEN NOW", W / 2, H * 0.79, 28, alpha=min(1, out_back(prog(t, 10.2, 10.6))))


# =====================================================================
# HERO montage (16:9)
# =====================================================================
HERO_SEGS = [
    ("kinetik_sneaker_3_mixkit-32812.mp4", 4.0, 1.5, 0.5, 0.6, "punch"),
    ("kinetik_gym_2_mixkit-52088.mp4", 6.0, 1.5, 0.5, 1.0, "cool"),
    ("kinetik_podcast_1_mixkit-2955.mp4", 3.0, 1.5, 0.5, 1.0, "neutral"),
    ("kinetik_gym_1_mixkit-52094.mp4", 2.2, 1.5, 0.5, 1.0, "cool"),
    ("kinetik_sneaker_1_mixkit-15059.mp4", 3.0, 1.5, 0.5, 1.0, "punch"),
    ("kinetik_gym_5_mixkit-52084.mp4", 12.0, 1.5, 0.5, 1.0, "cool"),
    ("kinetik_sneaker_2_mixkit-47879.mp4", 0.5, 1.5, 0.5, 1.0, "punch"),
    ("kinetik_gym_3_mixkit-52112.mp4", 0.3, 1.5, 0.5, 1.0, "cool"),
]


def hero_overlay(c, t, f, W, H, D):
    darken(c, 0.15)
    for i in range(1, 8):
        flash(c, t, i * 1.5, 0.06, ORANGE, 0.25)


REELS = {
    "ember": (EMBER_SEGS, ember_overlay, 720, 1280, "@ember.roast", ORANGE, lambda t: 1.0 + 0.04 * (t % 1.5) / 1.5, "warmup"),
    "ironworks": (IRON_SEGS, iron_overlay, 720, 1280, "@ironworks.club", RED, lambda t: 1.0 + (0.08 if t < 2 else 0.03 * ((t * 2) % 1)), "hype"),
    "volt": (VOLT_SEGS, volt_overlay, 720, 1280, "@volt.runners", LIME, lambda t: 1.0 + 0.05 * (t % 1.0), "hype"),
    "founders": (FOUND_SEGS, founders_overlay, 720, 1280, "@founders.tape", ORANGE, founders_zoom, "warmup"),
    "hero": (HERO_SEGS, hero_overlay, 1280, 720, None, ORANGE, lambda t: 1.0 + 0.05 * (t % 1.5) / 1.5, None),
}


def frames(name):
    segs, overlay, W, H, handle, accent, zoomf, _ = REELS[name]
    D = sum(s[2] for s in segs)
    fi = 0
    for (file, start, dur, cx, speed, grade) in segs:
        for fr in seg_frames(file, start, dur, W, H, cx, speed, grade):
            t = fi / FPS
            s, c = compose(fr, W, H, zoomf(t))
            overlay(c, t, fi, W, H, D)
            vignette(c, W, H, 0.45)
            grain(c, W, H, fi, 0.06)
            if handle:
                handle_bar(c, W, handle, t, D, accent)
            s.flush()
            yield fi, t, s
            fi += 1


def main():
    name, mode = sys.argv[1], sys.argv[2]
    segs, overlay, W, H, handle, accent, zoomf, music = REELS[name]
    if mode == "stills":
        want = sorted(float(x) for x in sys.argv[3:])
        os.makedirs("stills", exist_ok=True)
        for fi, t, s in frames(name):
            for w in want:
                if abs(t - w) < 0.5 / FPS:
                    s.write_to_png(f"stills/{name}_{w}.png")
            if t > want[-1]:
                break
        return
    os.makedirs("out", exist_ok=True)
    D = sum(s[2] for s in segs)
    tmp = f"out/{name}.tmp.mp4"
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if music:
        wav = f"out/{name}.wav"
        beat_track(wav, D, 120, "hype" if music == "hype" else "warm")
        cmd += ["-i", wav, "-c:a", "aac", "-b:a", "160k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi, t, s in frames(name):
        p.stdin.write(bytes(s.get_data()))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"out/{name}.mp4")


if __name__ == "__main__":
    main()
