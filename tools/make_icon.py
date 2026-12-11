"""Generate the brand icons for Plant Sensor Replacer (sprout in soil + water drop).

Usage (needs Pillow):
    python tools/make_icon.py [output_dir]

Writes icon.png (256 px) and icon@2x.png (512 px) to output_dir, by default
custom_components/plant_sensor_replacer/brand/.
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

S = 2048  # supersampled canvas, downscaled at the end for smooth edges
DEFAULT_OUT = (
    Path(__file__).resolve().parent.parent
    / "custom_components"
    / "plant_sensor_replacer"
    / "brand"
)

LEAF = (67, 160, 71)
LEAF_DARK = (46, 125, 50)
STEM = (56, 142, 60)
SOIL = (121, 85, 72)
DROP = (41, 182, 246)
DROP_HI = (179, 229, 252)


def bezier(p0, p1, p2, p3, n=80):
    """Points along a cubic Bézier curve."""
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        pts.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return pts


def leaf(base, tip, bulge):
    """Leaf polygon between base and tip, bulging by `bulge` on both sides."""
    bx, by = base
    tx, ty = tip
    dx, dy = tx - bx, ty - by
    length = math.hypot(dx, dy)
    nx, ny = -dy / length * bulge, dx / length * bulge
    c1 = (bx + dx * 0.25 + nx, by + dy * 0.25 + ny)
    c2 = (bx + dx * 0.75 + nx, by + dy * 0.75 + ny)
    c3 = (bx + dx * 0.75 - nx, by + dy * 0.75 - ny)
    c4 = (bx + dx * 0.25 - nx, by + dy * 0.25 - ny)
    return bezier(base, c1, c2, tip) + bezier(tip, c3, c4, base)


def draw(img):
    d = ImageDraw.Draw(img)

    # Soil mound: top half of an ellipse
    d.ellipse((260, 1500, 1790, 2200), fill=SOIL)
    d.rectangle((0, 1880, S, S), fill=(0, 0, 0, 0))

    # Stem: stamp circles along the curve for smooth edges
    for x, y in bezier((1020, 1700), (1000, 1450), (1060, 1250), (1020, 1000), n=400):
        d.ellipse((x - 45, y - 45, x + 45, y + 45), fill=STEM)

    # Leaves with a darker midrib
    d.polygon(leaf((1010, 1180), (360, 760), 230), fill=LEAF)
    d.line([(1010, 1180), (520, 870)], fill=LEAF_DARK, width=34)
    d.polygon(leaf((1030, 1000), (1480, 420), 200), fill=LEAF)
    d.line([(1030, 1000), (1380, 550)], fill=LEAF_DARK, width=34)

    # Water drop: tip on top, round body below, with a highlight
    cx, cy, r = 520, 420, 230
    drop = [(cx, cy - r * 2.0)] + [
        (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
        for a in range(-30, 211, 3)
    ]
    d.polygon(drop, fill=DROP)
    d.ellipse((cx - 120, cy - 40, cx - 50, cy + 110), fill=DROP_HI)


def main():
    out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_OUT
    out_dir.mkdir(parents=True, exist_ok=True)

    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    draw(img)

    # Trim to content and centre in a square (brand image guideline).
    cropped = img.crop(img.getbbox())
    side = max(cropped.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(cropped, ((side - cropped.width) // 2, (side - cropped.height) // 2))

    for size, name in ((256, "icon.png"), (512, "icon@2x.png")):
        square.resize((size, size), Image.LANCZOS).save(out_dir / name, optimize=True)
        print(f"wrote {out_dir / name}")


if __name__ == "__main__":
    main()
