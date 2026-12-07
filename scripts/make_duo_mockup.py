#!/usr/bin/env python3
"""Build the farhaul.app iPhone Duo mockups: one foldable device, full inner display, subtle crease.

Source: genuine full inner-display captures from the game repo (build 4), rendered on the iPad
simulator at the assumed Duo inner-display canvas (669x951 pt book / 951x669 pt laptop, 2x =
1338x1902 / 1902x1338 px; the Duo's inner display renders at 2007x2853 px, 669x951 pt @3x).
The game paints a 16 pt (32 px) black "hinge gap" down the fold, which makes the capture read as
two separate phones. This script:
  1. closes that black gap by interpolating each row (book) / column (laptop) between the pixels
     just outside the gap, so the app spans one continuous inner display;
  2. draws a subtle crease along the fold (soft shadow + faint highlight);
  3. places the screen in a single iPhone Duo body sized from Apple's published specs:
       open body 164.6 x 117.8 mm; inner display 1878x2670 px at 430 ppi
       -> bezel (117.8 - 1878/430*25.4)/2 = 3.43 mm, (164.6 - 2670/430*25.4)/2 = 3.44 mm.
     Corner radius and the titanium rim / black bezel split are measured from Apple's product image
     (apple.com/iphone-duo, design section): outer corner radius ~10.5% of the body's short side,
     rim ~1/3 of the bezel thickness.
Outputs WebP (lossless) with transparency outside the device, plus -800 variants.
Usage: python3 scripts/make_duo_mockup.py <game-repo-dir>
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

game = Path(sys.argv[1] if len(sys.argv) > 1 else "/workspace/farhaul")
site = Path(__file__).resolve().parents[1]
out_dir = site / "images" / "screenshots"

# Apple tech specs (https://www.apple.com/iphone-duo/specs/)
BODY_LONG_MM, BODY_SHORT_MM = 164.6, 117.8
INNER_SHORT_PX, INNER_LONG_PX, INNER_PPI = 1878, 2670, 430
MM = 25.4
screen_short_mm = INNER_SHORT_PX / INNER_PPI * MM
screen_long_mm = INNER_LONG_PX / INNER_PPI * MM
bezel_short_mm = (BODY_SHORT_MM - screen_short_mm) / 2
bezel_long_mm = (BODY_LONG_MM - screen_long_mm) / 2
SS = 4  # supersampling for smooth frame edges
CORNER_FRAC_SHORT = 0.105   # outer corner radius / body short side (measured on Apple image)
RIM_FRAC_OF_BEZEL = 0.22     # titanium rim thickness / total bezel (measured on Apple image)


def close_hinge_gap(im: Image.Image, vertical: bool):
    """Replace the pure-black hinge band with an interpolation across it. Returns (image, fold_center)."""
    a = np.asarray(im.convert("RGB")).astype(np.float64)
    H, W, _ = a.shape
    if vertical:   # band runs top-to-bottom (book): look at columns
        black = [(im_col.mean(axis=1) < 8).mean() > 0.97 for im_col in np.moveaxis(a, 1, 0)]
    else:          # band runs left-to-right (laptop): look at rows
        black = [(row.mean(axis=1) < 8).mean() > 0.97 for row in a]
    idx = [i for i, b in enumerate(black) if b]
    lo, hi = min(idx), max(idx)          # inclusive band
    n = (hi + 1) - (lo - 1)             # steps between the pixels just outside the band
    if vertical:
        left, right = a[:, lo - 1], a[:, hi + 1]
        for x in range(lo, hi + 1):
            t = (x - (lo - 1)) / n
            a[:, x] = (1 - t) * left + t * right
    else:
        top, bot = a[lo - 1, :], a[hi + 1, :]
        for y in range(lo, hi + 1):
            t = (y - (lo - 1)) / n
            a[y, :] = (1 - t) * top + t * bot
    center = (lo + hi + 1) / 2
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8)), center, (lo, hi)


def subtle_crease(im: Image.Image, center: float, vertical: bool, px_per_mm: float):
    """Soft shadow + faint highlight along the fold, ~1.5 mm wide in total."""
    a = np.asarray(im).astype(np.float64)
    H, W, _ = a.shape
    length = W if vertical else H
    pos = np.arange(length) + 0.5
    d = pos - center
    sigma_shadow = 0.45 * px_per_mm
    sigma_high = 0.30 * px_per_mm
    shadow = 0.16 * np.exp(-(d ** 2) / (2 * sigma_shadow ** 2))
    highlight = 0.05 * np.exp(-((d - 1.1 * px_per_mm) ** 2) / (2 * sigma_high ** 2))
    factor = (1 - shadow) * (1 + highlight)
    if vertical:
        a *= factor[None, :, None]
    else:
        a *= factor[:, None, None]
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8))


def rounded_mask(size, box, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=255)
    return m


def build(src: Path, vertical_fold: bool, name: str):
    screen = Image.open(src).convert("RGB")
    W, H = screen.size
    screen, center, band = close_hinge_gap(screen, vertical_fold)
    short_px = min(W, H)
    px_per_mm = short_px / screen_short_mm
    screen = subtle_crease(screen, center, vertical_fold, px_per_mm)

    bezel = ((bezel_short_mm + bezel_long_mm) / 2) * px_per_mm
    rim = bezel * RIM_FRAC_OF_BEZEL
    BW, BH = W + 2 * bezel, H + 2 * bezel
    r_outer = CORNER_FRAC_SHORT * min(BW, BH)
    r_screen = max(r_outer - bezel, 0)

    cw, ch = int(round(BW * SS)), int(round(BH * SS))
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    # titanium rim (slight vertical gradient, brushed look)
    rim_mask = rounded_mask((cw, ch), (0, 0, cw - 1, ch - 1), r_outer * SS)
    grad = np.zeros((ch, cw, 3), dtype=np.float64)
    t = np.linspace(0, 1, ch)[:, None]
    top_c, bot_c = np.array([214, 215, 218]), np.array([150, 151, 156])
    grad[:] = (1 - t)[..., None] * top_c + t[..., None] * bot_c
    canvas.paste(Image.fromarray(grad.astype(np.uint8)).convert("RGBA"), (0, 0), rim_mask)
    # black bezel inside the rim
    bz_mask = rounded_mask((cw, ch), (rim * SS, rim * SS, cw - 1 - rim * SS, ch - 1 - rim * SS),
                           (r_outer - rim) * SS)
    canvas.paste(Image.new("RGBA", (cw, ch), (14, 15, 18, 255)), (0, 0), bz_mask)
    # screen
    scr = screen.resize((int(round(W * SS)), int(round(H * SS))), Image.LANCZOS).convert("RGBA")
    scr_layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    scr_layer.paste(scr, (int(round(bezel * SS)), int(round(bezel * SS))))
    scr_mask = rounded_mask((cw, ch), (bezel * SS, bezel * SS, bezel * SS + W * SS - 1, bezel * SS + H * SS - 1),
                            r_screen * SS)
    canvas.paste(scr_layer, (0, 0), scr_mask)

    full_w = int(round(BW))
    full_h = int(round(BH))
    full = canvas.resize((full_w, full_h), Image.LANCZOS)
    p_full = out_dir / f"{name}.webp"
    full.save(p_full, "WEBP", quality=88, method=6)
    scale = 800 / full_h if full_h >= full_w else 800 / full_w
    small = full.resize((int(round(full_w * scale)), int(round(full_h * scale))), Image.LANCZOS)
    p_small = out_dir / f"{name}-800.webp"
    small.save(p_small, "WEBP", quality=86, method=6)
    print(f"{name}: source {src.name} {W}x{H}, black band {band}, fold center {center:.1f}, "
          f"bezel {bezel:.1f}px (rim {rim:.1f}), body {full_w}x{full_h} ratio {full_w/full_h:.4f}, "
          f"corner r {r_outer:.1f}px; small {small.size}")


build(game / "screenshots-build4" / "report-book.png", True, "duo-book-device")
build(game / "screenshots-build4" / "report-laptop.png", False, "duo-laptop-device")
