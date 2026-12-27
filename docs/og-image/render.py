#!/usr/bin/env python3
"""Render the CRSH-NXS GitHub social preview (1280x640 PNG).

Editable source for docs/og-image.png. Re-run after changing copy or colours:
    python3 docs/og-image/render.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1280, 640
OUT = Path(__file__).resolve().parent.parent / "og-image.png"
ROOT = Path(__file__).resolve().parents[2]
MONO = "/System/Library/Fonts/SFNSMono.ttf"
SANS = "/System/Library/Fonts/SFNS.ttf"
SERIF = "/System/Library/Fonts/NewYork.ttf"
COND = "/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf"
DIN = "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf"
EMOJI = "/System/Library/Fonts/Apple Color Emoji.ttc"


def font(size, weight="Regular", path=MONO):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
    return f


def tint(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def tw(d, s, f):
    return d.textlength(s, font=f)


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if tw(d, trial, f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paste_rgba(img, path, box, mode="fit", radius=0):
    im = Image.open(path).convert("RGBA")
    bx1, by1, bx2, by2 = box
    bw, bh = bx2 - bx1, by2 - by1
    if mode == "stretch":
        im = im.resize((bw, bh), Image.LANCZOS)
    else:
        s = min(bw / im.width, bh / im.height)
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        bx1 += (bw - im.width) // 2
        by1 += (bh - im.height) // 2
    if radius:
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=radius, fill=255)
        im.putalpha(mask)
    img.paste(im, (int(bx1), int(by1)), im)
    return (int(bx1), int(by1), int(bx1 + im.width), int(by1 + im.height))


def save(img):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes, {W}x{H})")


_TMP = ImageDraw.Draw(Image.new("RGB", (1, 1)))


def fit_font(text, maxw, size, weight="Heavy", path=MONO):
    while size > 12:
        f = font(size, weight, path)
        if _TMP.textlength(text, font=f) <= maxw:
            return f
        size -= 2
    return font(size, weight, path)


def shade(c, factor):
    r, g, b = tint(c)
    return tuple(max(0, min(255, round(v * factor))) for v in (r, g, b))


def tracked(d, xy, text, f, fill, spacing=2):
    x, y = xy
    for ch in text:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textlength(ch, font=f) + spacing
    return x


def bez(p0, p1, p2, n=28):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append((
            (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1],
        ))
    return pts


def dashed(d, pts, fill, width=2, dash=10, gap=7):
    dist = 0.0
    on = True
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        seg = math.hypot(x2 - x1, y2 - y1)
        if seg == 0:
            continue
        ux, uy = (x2 - x1) / seg, (y2 - y1) / seg
        pos = 0.0
        while pos < seg:
            step = min((dash if on else gap) - dist, seg - pos)
            if on:
                d.line((x1 + ux * pos, y1 + uy * pos, x1 + ux * (pos + step), y1 + uy * (pos + step)), fill=fill, width=width)
            pos += step
            dist += step
            if dist >= (dash if on else gap):
                dist = 0.0
                on = not on
def main():
    BG, PANEL, LINE, INK, MUTED, YELLOW = "#111214", "#18191c", "#2b2c30", "#f2f1ec", "#b9b8b2", "#ffc61e"
    GREEN, RED, VIOLET, BLUE = "#14603a", "#f0655b", "#a78bfa", "#7c5cff"
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # asphalt grain speckle
    for k in range(0, 240):
        sx = (k * 197) % W
        sy = (k * 89 + k * k * 7) % H
        if k % 3 == 0:
            d.point((sx, sy), fill="#1c1d20")

    # ---------------- highway guide sign ----------------
    sx1, sy1, sx2, sy2 = 64, 44, 606, 218
    d.rounded_rectangle((144, sy2 - 2, 158, sy2 + 34), radius=3, fill="#2b2c30")
    d.rounded_rectangle((512, sy2 - 2, 526, sy2 + 34), radius=3, fill="#2b2c30")
    rr(d, (sx1, sy1, sx2, sy2), 20, fill="#f2f1ec")
    rr(d, (sx1 + 7, sy1 + 7, sx2 - 7, sy2 - 7), 14, fill=GREEN)
    tracked(d, (sx1 + 34, sy1 + 28), "FEDERATION DIRECTORY", font(18, "Bold"), YELLOW, 2.6)
    d.text((sx1 + 28, sy1 + 56), "CRSH-NXS", font=font(92, "Heavy", COND), fill="#f2f1ec")
    # dashed centerline to the right
    for k in range(3):
        d.rounded_rectangle((sx2 - 128 + k * 36, sy1 + 92, sx2 - 104 + k * 36, sy1 + 104), radius=4, fill=YELLOW)
    tracked(d, (sx1 + 34, sy1 + 128), "CITY CRASH-RISK ENGINES", font(15, "Bold"), "#eaf4ee", 1.8)

    # ---------------- left copy ----------------
    serif = font(32, "Medium", SERIF)
    d.text((66, 250), "Every city crash-risk engine,", font=serif, fill=INK)
    d.text((66, 290), "on one federated map.", font=serif, fill=INK)

    # stats strip
    stats = [("2", "CITY ENGINES"), ("17,756", "ROAD SEGMENTS"), ("2,243", "KSI INCIDENTS")]
    for k, (num, label) in enumerate(stats):
        stx = 66 + k * 176
        d.text((stx, 348), num, font=font(40, "Heavy", SANS), fill=YELLOW if k == 0 else INK)
        d.text((stx, 398), label, font=font(12, "Bold"), fill=MUTED)
    d.line((66, 428, 598, 428), fill=LINE, width=2)

    bullets = [
        ("Federation map", "every engine as a live node"),
        ("Federated directory", "stats, maintainers, repos"),
        ("Road log + register", "add your city to the nexus"),
    ]
    for k, (title, detail) in enumerate(bullets):
        yy = 446 + k * 32
        d.rounded_rectangle((66, yy + 6, 74, yy + 14), radius=2, fill=YELLOW)
        tf = font(19, "Bold", SANS)
        d.text((88, yy), title, font=tf, fill=INK)
        d.text((88 + int(tw(d, title, tf)) + 12, yy + 1), "\u2014 " + detail, font=font(17), fill=MUTED)

    # CTA
    cta = "Register your city engine \u2192"
    cf = font(20, "Bold", SANS)
    cw = int(tw(d, cta, cf)) + 44
    rr(d, (64, 548, 64 + cw, 592), 22, fill=YELLOW)
    d.text((64 + cw // 2, 570), cta, font=cf, fill="#131313", anchor="mm")
    d.text((1216, 606), "github.com/toshon-jennings/CRSH-NXS", font=font(17), fill="#6f7075", anchor="ra")

    # ---------------- federation map panel ----------------
    px1, py1, px2, py2 = 632, 44, 1220, 596
    pw, ph = px2 - px1, py2 - py1
    panel = Image.new("RGB", (pw, ph), "#0b0c0d")
    pd = ImageDraw.Draw(panel)

    for gx in range(16, pw, 26):
        for gy in range(16, ph, 26):
            pd.point((gx, gy), fill="#2a2c31")
            pd.point((gx + 1, gy), fill="#22242a")

    # river band (Delaware) running past both nodes
    river = bez((58, 22), (118, 200), (70, 420), 30) + [(110, 420)] + bez((112, 420), (158, 210), (94, 22), 30)
    pd.polygon(river, fill="#0f2231")
    pd.line(bez((58, 22), (118, 200), (70, 420), 30), fill="#1d3d55", width=2)

    # pins + route
    p1, p2 = (166, 214), (238, 342)
    route = bez(p1, (228, 268), p2, 20)
    dashed(pd, route, VIOLET, width=3, dash=9, gap=7)
    for (nx, ny), col, r in ((p1, YELLOW, 13), (p2, "#4cc382", 13)):
        for rr_, a in ((38, "#24262b"), (26, "#2e3138"), (18, "#3a3d45")):
            pd.ellipse((nx - rr_, ny - rr_, nx + rr_, ny + rr_), outline=a, width=2)
        pd.ellipse((nx - r, ny - r, nx + r, ny + r), fill=col)
        pd.ellipse((nx - 5, ny - 5, nx + 5, ny + 5), fill="#0b0c0d")

    # callout cards
    cards = [
        (p1, (266, 112, pw - 26, 196), YELLOW, "PHLCRSH ENGINE", "Philadelphia, PA", "13,500 segments \u00b7 1,250 incidents"),
        (p2, (266, 330, pw - 26, 414), "#4cc382", "TTNCRSH ENGINE", "Trenton, NJ", "4,256 segments \u00b7 993 incidents"),
    ]
    for (nx, ny), (cx1, cy1, cx2, cy2), col, name, city, meta in cards:
        pd.line((nx + 14, ny + 2, cx1, (cy1 + cy2) // 2), fill=col, width=2)
        rr(pd, (cx1, cy1, cx2, cy2), 12, fill=PANEL, outline="#34363c", width=2)
        pd.rounded_rectangle((cx1, cy1, cx1 + 6, cy2), radius=3, fill=col)
        pd.text((cx1 + 22, cy1 + 13), name, font=font(21, "Heavy", SANS), fill=INK)
        pd.text((cx2 - 16, cy1 + 19), "ONLINE", font=font(12, "Bold"), fill=col, anchor="ra")
        pd.text((cx1 + 22, cy1 + 43), city, font=font(16, "Medium", SANS), fill=MUTED)
        pd.text((cx1 + 22, cy1 + 66), meta, font=font(13, "Medium"), fill=col)

    # HUD
    pd.ellipse((28, 28, 38, 38), fill=YELLOW)
    tracked(pd, (48, 25), "FEDERATION MAP", font(16, "Bold"), "#f2f1ec", 1.8)
    pd.text((pw - 26, 26), "2 NODES ONLINE", font=font(14, "Bold"), fill="#4cc382", anchor="ra")
    tracked(pd, (28, ph - 34), "FORK THE TEMPLATE  \u2192  REGISTER YOUR CITY", font(14, "Bold"), YELLOW, 1.3)

    mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=24, fill=255)
    img.paste(panel, (px1, py1), mask)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((px1, py1, px2 - 1, py2 - 1), radius=24, outline=LINE, width=2)
    save(img)


if __name__ == "__main__":
    main()
