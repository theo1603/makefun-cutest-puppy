"""Draw the Cutest Puppy — make.fun entry.

Draws an original illustration of Biscuit, a honey-coloured puppy sitting
in a sunny meadow: big round eyes looking up, long floppy ears, tongue out
in a happy pant, a red collar with a gold tag, a daisy tucked behind one
ear, a red ball and a butterfly nearby. Everything is drawn in code with
Pillow — no photo, no copied image, every pixel is original.

Run:  python3 main.py
Writes: /output/entry.png (1024x1024 PNG, deterministic — two runs are
byte-identical). Set MAKEFUN_OUTPUT_DIR to override the output folder.
"""

import os
from math import comb
from PIL import Image, ImageDraw, ImageFilter

S = 2                      # supersample factor (draw at 2048, shrink to 1024)
W = H = 1024
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def pt(x, y):
    return (x * S, y * S)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse([pt(cx - rx, cy - ry), pt(cx + rx, cy + ry)], **kw)


def poly(d, points, **kw):
    d.polygon([pt(x, y) for x, y in points], **kw)


def line(d, points, **kw):
    d.line([pt(x, y) for x, y in points], **kw)


def arc(d, box, start, end, **kw):
    d.arc([pt(box[0], box[1]), pt(box[2], box[3])], start, end, **kw)


def bezier(d, points, steps=48, **kw):
    """Draw a smooth bezier curve through the control points."""
    pts = []
    n = len(points) - 1
    for i in range(steps + 1):
        t = i / steps
        x = y = 0.0
        for j, (px, py) in enumerate(points):
            b = comb(n, j) * (t ** j) * ((1 - t) ** (n - j))
            x += b * px
            y += b * py
        pts.append(pt(x, y))
    d.line(pts, **kw)


def rot_ellipse(img, cx, cy, rx, ry, angle, fill, outline=None, owidth=0):
    """Paste a rotated ellipse onto img (RGBA-aware), centred at (cx, cy)."""
    layer = Image.new("RGBA", (rx * 2 * S + 8, ry * 2 * S + 8), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    kw = {"fill": fill}
    if outline is not None:
        kw["outline"] = outline
        kw["width"] = owidth
    ld.ellipse([4, 4, rx * 2 * S + 4, ry * 2 * S + 4], **kw)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.paste(Image.alpha_composite(img.convert("RGBA"), _place(layer, cx, cy))
              .convert("RGB"), (0, 0))


def _place(layer, cx, cy):
    """Return a full-canvas RGBA image with layer centred at (cx, cy)."""
    canvas = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    canvas.paste(layer, (int(cx * S - layer.width // 2),
                         int(cy * S - layer.height // 2)), layer)
    return canvas


# ---- palette -------------------------------------------------------------
SKY_TOP = (206, 231, 248)
SKY_BOT = (255, 242, 214)
SUN = (255, 214, 110)
SUN_CORE = (255, 232, 160)
CLOUD = (255, 255, 255)
MEADOW_TOP = (158, 200, 126)
MEADOW_BOT = (118, 170, 100)
GRASS_DARK = (96, 148, 84)
FUR = (224, 170, 98)        # honey
FUR_DARK = (196, 138, 66)   # ear backs / shading
FUR_LIGHT = (252, 231, 197) # muzzle / chest / brow patch
EAR = (186, 124, 58)        # floppy ears
EAR_INNER = (214, 158, 100)
NOSE = (74, 46, 30)
INK = (74, 52, 38)
EYE_BROWN = (122, 74, 34)
PUPIL = (32, 22, 14)
TONGUE = (240, 130, 138)
TONGUE_DARK = (214, 96, 108)
COLLAR = (214, 69, 65)
COLLAR_DARK = (178, 48, 48)
TAG = (240, 196, 80)
BALL = (222, 80, 74)
DAISY_WHITE = (255, 255, 255)
DAISY_YELLOW = (250, 205, 80)

# ---- geometry ------------------------------------------------------------
HEAD_CX, HEAD_CY, HEAD_RX, HEAD_RY = 512, 470, 212, 192
BODY_CX, BODY_CY = 512, 812


def background(img):
    """Soft sky gradient, sun, clouds, meadow, grass and little flowers."""
    grad = Image.new("RGB", (W * S, H * S))
    gd = ImageDraw.Draw(grad)
    for y in range(H * S):
        t = y / (H * S)
        c = tuple(int(SKY_TOP[i] + (SKY_BOT[i] - SKY_TOP[i]) * t)
                  for i in range(3))
        gd.line([(0, y), (W * S, y)], fill=c)
    img.paste(grad, (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # sun with soft glow
    glow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    gd2 = ImageDraw.Draw(glow)
    ellipse(gd2, 168, 148, 120, 120, fill=SUN + (70,))
    ellipse(gd2, 168, 148, 84, 84, fill=SUN + (110,))
    glow = glow.filter(ImageFilter.GaussianBlur(18 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    ellipse(d, 168, 148, 62, 62, fill=SUN_CORE)
    ellipse(d, 168, 148, 62, 62, outline=SUN, width=4 * S)
    # clouds: soft overlapping blobs
    for (cx, cy, s) in [(820, 150, 1.0), (300, 210, 0.8), (880, 330, 0.7)]:
        for (dx, dy, r) in [(-52, 8, 34), (0, -6, 42), (52, 8, 34),
                            (-24, 14, 30), (26, 14, 30)]:
            ellipse(d, cx + dx * s, cy + dy * s, r * s, (r * 0.72) * s,
                    fill=CLOUD + (235,))
    # meadow: soft green band with a wavy top edge
    meadow = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    md = ImageDraw.Draw(meadow)
    pts = [(0, 830)]
    for x in range(0, 1025, 64):
        pts.append((x, 812 + 14 * ((x // 64) % 2)))
    pts += [(1024, 830), (1024, 1024), (0, 1024)]
    md.polygon([pt(x, y) for x, y in pts], fill=MEADOW_TOP + (255,))
    for y in range(830, 1024, 6):
        t = (y - 830) / 194
        c = tuple(int(MEADOW_TOP[i] + (MEADOW_BOT[i] - MEADOW_TOP[i]) * t)
                  for i in range(3))
        md.line([pt(0, y), pt(1024, y)], fill=c + (255,))
    img.paste(Image.alpha_composite(img.convert("RGBA"), meadow).convert("RGB"),
              (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # grass tufts
    for (x, y, s) in [(120, 880, 1.0), (210, 950, 0.9), (900, 900, 1.1),
                      (960, 970, 0.9), (60, 990, 1.0), (700, 980, 0.8),
                      (330, 990, 0.9), (150, 830, 0.8), (860, 845, 0.9)]:
        for dx, lean in [(-14, -10), (0, 0), (14, 10)]:
            bezier(d, [(x + dx * s, y), (x + dx * s + lean * 0.4, y - 18 * s),
                       (x + dx * s + lean, y - 30 * s)],
                   fill=GRASS_DARK, width=4 * S)
    # tiny meadow flowers
    for (x, y, col) in [(140, 920, (250, 160, 180)), (930, 940, (250, 160, 180)),
                        (250, 860, (255, 255, 255)), (780, 860, (255, 255, 255)),
                        (60, 880, (250, 205, 80))]:
        for k in range(5):
            a = 6.28318 * k / 5
            ellipse(d, x + 9 * _cos(a), y + 9 * _sin(a), 5, 5, fill=col)
        ellipse(d, x, y, 5, 5, fill=DAISY_YELLOW)


def _cos(a):
    import math
    return math.cos(a)


def _sin(a):
    import math
    return math.sin(a)


def tail(d):
    """Wagging tail curling up on the puppy's right, behind the body.

    Drawn as overlapping circles along a curve so the tube is solid and
    smooth, ending in a cream tip.
    """
    import math
    pts = []
    for i in range(41):
        t = i / 40
        # quadratic bezier from (680, 850) through (770, 800) to (742, 686)
        x = (1 - t) ** 2 * 680 + 2 * (1 - t) * t * 776 + t ** 2 * 742
        y = (1 - t) ** 2 * 850 + 2 * (1 - t) * t * 806 + t ** 2 * 686
        pts.append((x, y))
    for i, (x, y) in enumerate(pts):
        r = 20 - 4 * (i / len(pts))
        ellipse(d, x, y, r, r, fill=FUR_DARK)
    ellipse(d, 742, 682, 30, 30, fill=FUR_LIGHT)
    ellipse(d, 742, 682, 30, 30, outline=FUR_DARK, width=3 * S)


def body(d):
    """Sitting haunches and chest."""
    ellipse(d, BODY_CX, BODY_CY, 192, 132, fill=FUR)
    # cream chest patch
    ellipse(d, 512, 800, 118, 96, fill=FUR_LIGHT)
    # haunch shading
    arc(d, (330, 700, 694, 940), 200, 340, fill=FUR_DARK, width=4 * S)
    # back paws peeking out at the sides of the haunches (darker = further)
    for cx in (348, 676):
        ellipse(d, cx, 912, 62, 32, fill=FUR_DARK)
        ellipse(d, cx, 912, 62, 32, outline=(150, 100, 48), width=3 * S)
        line(d, [(cx - 18, 896), (cx - 18, 928)], fill=(150, 100, 48),
             width=3 * S)
        line(d, [(cx + 18, 896), (cx + 18, 928)], fill=(150, 100, 48),
             width=3 * S)


def front_paws(d):
    """Two front paws planted side by side in front of the chest."""
    for cx in (446, 578):
        # leg
        poly(d, [(cx - 42, 780), (cx + 42, 780), (cx + 48, 920),
                 (cx - 48, 920)], fill=FUR)
        # paw pad
        ellipse(d, cx, 918, 56, 38, fill=FUR)
        ellipse(d, cx, 918, 56, 38, outline=FUR_DARK, width=3 * S)
        # toe lines
        line(d, [(cx - 17, 900), (cx - 17, 934)], fill=FUR_DARK, width=3 * S)
        line(d, [(cx + 17, 900), (cx + 17, 934)], fill=FUR_DARK, width=3 * S)
        # pink toe beans
        ellipse(d, cx, 940, 12, 7, fill=(244, 165, 164))


def ears(img):
    """Long floppy ears hanging down both sides of the head."""
    rot_ellipse(img, 306, 520, 72, 158, -14, EAR, FUR_DARK, 3 * S)
    rot_ellipse(img, 718, 520, 72, 158, 14, EAR, FUR_DARK, 3 * S)
    d = ImageDraw.Draw(img, "RGBA")
    # inner-ear shading, tucked close to the head
    rot_ellipse(img, 330, 520, 44, 118, -12, EAR_INNER)
    rot_ellipse(img, 694, 520, 44, 118, 12, EAR_INNER)


def head(d):
    ellipse(d, HEAD_CX, HEAD_CY, HEAD_RX, HEAD_RY, fill=FUR)
    # forehead tuft: three soft spikes of lighter fur between the ears
    poly(d, [(470, 300), (492, 262), (512, 298), (532, 262), (554, 300)],
         fill=FUR_LIGHT)
    # cream brow patch
    ellipse(d, 512, 330, 92, 34, fill=FUR_LIGHT)


def eye(d, cx, cy):
    # big round eye, gazing slightly upward
    ellipse(d, cx, cy, 50, 58, fill=(255, 255, 255))
    ellipse(d, cx, cy, 50, 58, outline=(120, 84, 52), width=3 * S)
    ellipse(d, cx, cy - 4, 36, 42, fill=EYE_BROWN)
    ellipse(d, cx, cy, 22, 30, fill=PUPIL)
    ellipse(d, cx - 14, cy - 20, 11, 13, fill=(255, 255, 255))
    ellipse(d, cx + 13, cy + 16, 6, 7, fill=(255, 255, 255))
    # happy raised eyebrow arc
    arc(d, (cx - 44, cy - 84, cx + 44, cy - 8), 200, 340, fill=FUR_DARK,
        width=5 * S)


def face(d):
    eye(d, 428, 462)
    eye(d, 596, 462)
    # muzzle: soft cream patch
    ellipse(d, 512, 592, 108, 66, fill=FUR_LIGHT)
    # nose: rounded dark triangle with shine
    poly(d, [(486, 548), (538, 548), (512, 578)], fill=NOSE)
    ellipse(d, 512, 550, 26, 12, fill=NOSE)
    ellipse(d, 500, 548, 7, 5, fill=(255, 255, 255))
    # mouth: tiny "w" under the nose
    arc(d, (478, 576, 512, 612), 10, 170, fill=INK, width=4 * S)
    arc(d, (512, 576, 546, 612), 10, 170, fill=INK, width=4 * S)
    # happy tongue sticking out, slightly to the puppy's left
    poly(d, [(496, 606), (530, 606), (536, 656), (490, 656)], fill=TONGUE)
    ellipse(d, 513, 656, 24, 18, fill=TONGUE)
    line(d, [(513, 616), (513, 656)], fill=TONGUE_DARK, width=3 * S)


def collar(d):
    """Red collar across the neck with a gold tag."""
    # collar band follows the neck curve
    arc(d, (360, 600, 664, 760), 20, 160, fill=COLLAR, width=26 * S)
    # tag loop + round gold tag with a heart
    line(d, [(512, 706), (512, 724)], fill=COLLAR_DARK, width=5 * S)
    ellipse(d, 512, 748, 26, 26, fill=TAG)
    ellipse(d, 512, 748, 26, 26, outline=(196, 150, 40), width=3 * S)
    ellipse(d, 503, 742, 7, 7, fill=COLLAR)
    ellipse(d, 521, 742, 7, 7, fill=COLLAR)
    poly(d, [(496, 746), (528, 746), (512, 762)], fill=COLLAR)


def daisy(d, cx, cy, s=1.0):
    """A small daisy tucked behind the puppy's right ear."""
    for k in range(8):
        a = 6.28318 * k / 8
        px, py = cx + 16 * s * _cos(a), cy + 16 * s * _sin(a)
        ellipse(d, px, py, 9 * s, 9 * s, fill=DAISY_WHITE)
    ellipse(d, cx, cy, 9 * s, 9 * s, fill=DAISY_YELLOW)
    ellipse(d, cx, cy, 9 * s, 9 * s, outline=(226, 170, 50), width=2 * S)


def ball(d):
    """A little red ball on the grass by the puppy's right paw."""
    ellipse(d, 822, 906, 52, 52, fill=BALL)
    ellipse(d, 822, 906, 52, 52, outline=(178, 48, 48), width=3 * S)
    arc(d, (778, 862, 866, 950), 300, 60, fill=(255, 255, 255), width=5 * S)
    ellipse(d, 800, 884, 10, 12, fill=(255, 255, 255))


def butterfly(d):
    """A tiny soft butterfly fluttering by the puppy's left ear."""
    cx, cy = 210, 300
    ellipse(d, cx - 24, cy - 12, 24, 16, fill=(196, 164, 224))
    ellipse(d, cx - 20, cy + 14, 16, 11, fill=(216, 188, 236))
    ellipse(d, cx + 24, cy - 12, 24, 16, fill=(196, 164, 224))
    ellipse(d, cx + 20, cy + 14, 16, 11, fill=(216, 188, 236))
    line(d, [(cx, cy - 14), (cx, cy + 16)], fill=(90, 70, 90), width=4 * S)
    arc(d, (cx - 14, cy - 32, cx, cy - 10), 200, 340, fill=(90, 70, 90),
        width=3 * S)
    arc(d, (cx, cy - 32, cx + 14, cy - 10), 200, 340, fill=(90, 70, 90),
        width=3 * S)
    # two tiny sparkles trailing the butterfly
    for (sx, sy, r) in [(268, 268, 7), (292, 296, 5)]:
        poly(d, [(sx, sy - r), (sx + r * 0.35, sy - r * 0.35),
                 (sx + r, sy), (sx + r * 0.35, sy + r * 0.35),
                 (sx, sy + r), (sx - r * 0.35, sy + r * 0.35),
                 (sx - r, sy), (sx - r * 0.35, sy - r * 0.35)],
             fill=(255, 255, 255))


def ground_shadow(img):
    """Soft shadow grounding the puppy on the grass."""
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(layer)
    ellipse(sd, 512, 950, 300, 34, fill=(60, 90, 50, 70))
    layer = layer.filter(ImageFilter.GaussianBlur(12 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"),
              (0, 0))


def blush(img):
    """Soft pink blush on both cheeks."""
    layer = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(layer)
    ellipse(bd, 356, 566, 44, 26, fill=(244, 150, 150, 110))
    ellipse(bd, 668, 566, 44, 26, fill=(244, 150, 150, 110))
    layer = layer.filter(ImageFilter.GaussianBlur(10 * S))
    img.paste(Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB"),
              (0, 0))


def vignette(img):
    vig = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for r in range(0, 240, 4):
        a = int(10 * (r / 240) ** 2)
        vd.ellipse([pt(-r, -r), pt(W + r, H + r)],
                   outline=(90, 50, 20, a), width=4 * S)
    img.paste(Image.alpha_composite(img.convert("RGBA"), vig).convert("RGB"),
              (0, 0))


def main():
    img = Image.new("RGB", (W * S, H * S), SKY_TOP)
    background(img)
    ground_shadow(img)
    d = ImageDraw.Draw(img, "RGBA")
    tail(d)
    body(d)
    front_paws(d)
    ears(img)
    d = ImageDraw.Draw(img, "RGBA")
    head(d)
    face(d)
    collar(d)
    daisy(d, 728, 352, 0.9)
    ball(d)
    butterfly(d)
    blush(img)
    vignette(img)
    img = img.resize((W, H), Image.LANCZOS)
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote", path)


if __name__ == "__main__":
    main()
