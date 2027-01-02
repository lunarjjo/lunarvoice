#!/usr/bin/env python3
"""Draw the Lunarvoice launcher icon: crescent moon + three subtitle bars.

Run from the repository root:

    python3 tools/make_icons.py

Outputs Android mipmap PNGs (legacy, round, adaptive foreground), the adaptive
icon XML files, and assets/icon.png for the README.
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "app" / "src" / "main" / "res"
S = 1024

# Palette shared with the promo video.
INK_TOP = (21, 27, 45)
INK_BOTTOM = (11, 11, 18)
MOON_TOP = (240, 247, 255)
MOON_BOTTOM = (183, 210, 244)
BAR_LIGHT = (255, 255, 255)
BAR_DIM = (195, 206, 240)
ACCENT = (255, 31, 61)


def vgrad(size, top, bottom):
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        t = y / (size - 1)
        c = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(size):
            px[x, y] = c
    return img


def crescent_mask(box_outer, box_inner):
    mask = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse(box_outer, fill=255)
    d.ellipse(box_inner, fill=0)
    return mask


def draw_symbol(img, outer, inner, bars):
    """Paste the crescent and the subtitle bars on an RGBA image."""
    mask = crescent_mask(outer, inner)
    moon = vgrad(S, MOON_TOP, MOON_BOTTOM).convert("RGBA")
    img.alpha_composite(Image.composite(moon, Image.new("RGBA", (S, S), (0, 0, 0, 0)), mask))

    d = ImageDraw.Draw(img)
    for width, y, h, color in bars:
        x0 = (S - width) // 2
        d.rounded_rectangle((x0, y, x0 + width, y + h), radius=h // 2, fill=color + (255,))


def legacy_master(round_icon=False):
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bg = vgrad(S, INK_TOP, INK_BOTTOM).convert("RGBA")
    mask = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(mask)
    if round_icon:
        d.ellipse((0, 0, S - 1, S - 1), fill=255)
    else:
        d.rounded_rectangle((0, 0, S - 1, S - 1), radius=230, fill=255)
    base.paste(bg, (0, 0), mask)
    draw_symbol(
        base,
        outer=(512 - 210, 392 - 210, 512 + 210, 392 + 210),
        inner=(590 - 188, 342 - 188, 590 + 188, 342 + 188),
        bars=[
            (500, 620, 58, BAR_LIGHT),
            (350, 704, 58, BAR_DIM),
            (210, 788, 58, ACCENT),
        ],
    )
    return base


def foreground_master():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw_symbol(
        img,
        outer=(512 - 185, 398 - 185, 512 + 185, 398 + 185),
        inner=(576 - 166, 350 - 166, 576 + 166, 350 + 166),
        bars=[
            (410, 590, 46, BAR_LIGHT),
            (290, 657, 46, BAR_DIM),
            (170, 724, 46, ACCENT),
        ],
    )
    return img


def save(img, path, size):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((size, size), Image.LANCZOS).save(path, "PNG", optimize=True)


def write_xml():
    values = RES / "values"
    values.mkdir(parents=True, exist_ok=True)
    (values / "colors.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<resources>\n"
        '    <color name="ic_launcher_background">#0B0B12</color>\n'
        "</resources>\n"
    )
    anydpi = RES / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    adaptive = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@color/ic_launcher_background"/>\n'
        '    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>\n'
        "</adaptive-icon>\n"
    )
    (anydpi / "ic_launcher.xml").write_text(adaptive)
    (anydpi / "ic_launcher_round.xml").write_text(adaptive)


def main():
    square = legacy_master(False)
    round_icon = legacy_master(True)
    fg = foreground_master()

    for name, px in [("mdpi", 48), ("hdpi", 72), ("xhdpi", 96), ("xxhdpi", 144), ("xxxhdpi", 192)]:
        folder = RES / f"mipmap-{name}"
        save(square, folder / "ic_launcher.png", px)
        save(round_icon, folder / "ic_launcher_round.png", px)
    for name, px in [
        ("mdpi", 108), ("hdpi", 162), ("xhdpi", 216), ("xxhdpi", 324), ("xxxhdpi", 432)
    ]:
        save(fg, RES / f"mipmap-{name}" / "ic_launcher_foreground.png", px)

    write_xml()

    assets = ROOT / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    save(square, assets / "icon.png", 512)
    save(square, ROOT / "docs" / "icon.png", 512) if (ROOT / "docs").exists() else None
    print("icons written")


if __name__ == "__main__":
    main()
