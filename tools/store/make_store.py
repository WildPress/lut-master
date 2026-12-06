"""Google Play listing graphics for LUT Master, written to store/.

- icon-512.png: the Play icon, the brand cube on the app's dark background (from make_brand).
- feature-graphic-1024x500.png: the cube, the wordmark and a tagline.
- screenshot-N.png: 1080x1920 (9:16) phone screenshots. Play rejects a side more than twice the
  other, so the 1080x2400 emulator captures in store/source/ are framed under a caption instead
  of being uploaded as they are.

Run from the repo root (needs fontTools, numpy and Pillow, like make_brand):
    python3 tools/store/make_store.py
"""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "brand"))
import make_brand as brand  # noqa: E402

OUT = os.path.join(ROOT, "store")
SRC = os.path.join(OUT, "source")
FONTS = os.path.join(ROOT, "tools", "brand", "fonts")
BG = brand.BG_RGB
WHITE, DIM = (236, 236, 236), (150, 150, 150)

TAGLINE = "Professional colour grading on your phone"
SCREENS = [
    ("01-graded.png", "Turn flat log footage", "into a finished grade"),
    ("02-looks.png", "Over 100 looks", "in 19 categories"),
    ("03-layers.png", "Stack looks and set", "the strength of each"),
    ("04-compare.png", "Hold the video", "to see the original"),
    ("05-batch.png", "Batch export", "a whole shoot at once"),
]


def load(name, px, **axes):
    buf = io.BytesIO()
    instancer.instantiateVariableFont(TTFont(os.path.join(FONTS, name)), axes).save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, px)


def tracked(draw, xy, text, fnt, fill, track):
    """Draws text with extra space after each letter; returns the width drawn."""
    x, y = xy
    for i, ch in enumerate(text):
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + (track if i < len(text) - 1 else 0)
    return x - xy[0]


def tracked_width(draw, text, fnt, track):
    return sum(draw.textlength(ch, font=fnt) for ch in text) + track * (len(text) - 1)


def save(img, name):
    path = os.path.join(OUT, name)
    img.save(path, optimize=True)
    print("wrote", os.path.relpath(path, ROOT), img.size)


def icon():
    save(brand.render_cube(512, 0.34, bg=BG).convert("RGB"), "icon-512.png")


def feature_graphic():
    w, h = 1024, 500
    img = Image.new("RGB", (w, h), BG)
    cube = brand.render_cube(380, 0.40)
    img.paste(cube, (50, (h - 380) // 2), cube)
    d = ImageDraw.Draw(img)
    x, right = 450, w - 64
    # The title is sized so it spans the text column; the tagline sits under it.
    probe = load("Archivo-Variable.ttf", 100, wdth=125, wght=800)
    px = int(100 * (right - x) / tracked_width(d, "LUT MASTER", probe, 16))
    title = load("Archivo-Variable.ttf", px, wdth=125, wght=800)
    track = px * 0.16
    tw = tracked_width(d, "LUT MASTER", title, track)
    tag = load("Inter-Variable.ttf", 23, wght=400, slnt=0)
    # Title and tagline as one block, centred on the cube's middle.
    tb = title.getbbox("L")
    cap = tb[3] - tb[1]
    gap = 30
    tag_h = tag.getbbox("Pg")[3] - tag.getbbox("Pg")[1]
    top = (h - (cap + gap + tag_h)) / 2
    tracked(d, (x, top - tb[1]), "LUT MASTER", title, WHITE, track)
    d.text((x, top + cap + gap - tag.getbbox("P")[1]), TAGLINE, font=tag, fill=DIM)
    assert x + max(tw, d.textlength(TAGLINE, font=tag)) <= w - 60, "feature graphic text runs off the edge"
    save(img, "feature-graphic-1024x500.png")


def rounded(img, radius):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius, fill=255)
    out = Image.new("RGBA", img.size)
    out.paste(img, (0, 0), mask)
    return out


def screenshots():
    w, h = 1080, 1920
    head = load("Inter-Variable.ttf", 60, wght=650, slnt=0)
    shot_h = 1500
    for i, (src, line1, line2) in enumerate(SCREENS, 1):
        img = Image.new("RGB", (w, h), BG)
        d = ImageDraw.Draw(img)
        y = 110
        for line, col in ((line1, WHITE), (line2, DIM)):
            d.text(((w - d.textlength(line, font=head)) / 2, y), line, font=head, fill=col)
            y += 82
        shot = Image.open(os.path.join(SRC, src)).convert("RGB")
        sw = round(shot.width * shot_h / shot.height)
        shot = rounded(shot.resize((sw, shot_h), Image.LANCZOS), 36)
        sx, sy = (w - sw) // 2, h - shot_h - 70
        # A thin outline keeps the dark app UI from merging into the dark background.
        d.rounded_rectangle((sx - 3, sy - 3, sx + sw + 2, sy + shot_h + 2), 39, outline=(70, 70, 70), width=3)
        img.paste(shot, (sx, sy), shot)
        save(img, f"screenshot-{i}.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    icon()
    feature_graphic()
    screenshots()
