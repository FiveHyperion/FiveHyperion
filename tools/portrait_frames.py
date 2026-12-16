"""Build the turning ASCII portrait (art_frames.json) from webcam photos.

Only the ASCII frames go into the repo, never the photos.

    python tools/portrait_frames.py "C:/Users/<you>/Pictures/Camera Roll" 6,4,5,7 6,4,7

The first numbers pick photos (sorted by file name) from turned right, over
front, to turned left. They play back and forth with cross-faded frames in
between. The head turns quickly and rests on the poses of the second list
(here right, front, left); the others are passed through.
Needs Pillow; update_profile.py itself stays stdlib only.
"""
import glob
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

COLS, ROWS = 80, 48
FONT, LINE = 8.2, 10      # px in the card; a character is ~4.5 px wide
CROP_H = 430              # px of the 1920x1080 photo, from just above the hair
CROP_W = round(CROP_H * COLS / (ROWS * LINE / (FONT * 0.55)))
TOP = 25
BLEND = 3                 # cross-faded frames between two poses
MOVE_S = 0.12             # seconds per frame while turning
PAUSE_S = 1.5             # seconds the head rests on a pause pose
# light to dense; 70 steps tell skin, shadows, brows and glasses apart
RAMP = " .'`^\",:;Il!i><~+_-?][}{1)(|\\/tfjrxnuvczXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"


def silhouette(im):
    """Skin and hair are warmer (red > blue) than the grey wall and the black TV and chair."""
    small = im.resize((480, 270))
    r, _, b = small.split()
    warm = ImageChops.subtract(r, b).filter(ImageFilter.GaussianBlur(2))
    m = warm.point(lambda v: 255 if v > 7 else 0)
    m = m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))
    ImageDraw.floodfill(m, (0, 0), 128)          # mark the outside, everything else is the person
    ImageDraw.floodfill(m, (479, 0), 128)
    m = m.point(lambda v: 0 if v == 128 else 255).filter(ImageFilter.MinFilter(3))
    return m.resize(im.size, Image.BILINEAR)


def pose(path):
    """Grey crop + mask, aligned on the top and the centre of the head, at character resolution."""
    im = Image.open(path).convert("RGB")
    m = silhouette(im)
    px = m.load()
    top = next(y for y in range(0, im.height, 4) if any(px[x, y] > 127 for x in range(500, 1500, 6)))
    xs = [x for y in range(top, top + 300, 4) for x in range(500, 1500, 4) if px[x, y] > 127]
    cx = sum(xs) // len(xs)
    box = (cx - CROP_W // 2, top - TOP, cx + CROP_W // 2, top - TOP + CROP_H)
    g, m = im.convert("L").crop(box), m.crop(box)
    g = ImageOps.equalize(g, mask=m)  # webcam light is flat: spread the face's own tones
    g = g.filter(ImageFilter.UnsharpMask(radius=6, percent=180, threshold=2))
    m = m.filter(ImageFilter.GaussianBlur(3))
    return g.resize((COLS, ROWS), Image.LANCZOS), m.resize((COLS, ROWS), Image.BILINEAR)


def main(photo_dir, order, pauses):
    files = sorted(glob.glob(os.path.join(photo_dir, "*.jpg")))
    keys = {k: pose(files[k]) for k in order}
    vals = sorted(v for g, m in keys.values() for v, mv in zip(g.tobytes(), m.tobytes()) if mv > 127)
    lo, hi = vals[int(len(vals) * 0.03)], vals[int(len(vals) * 0.97)]

    path = order + order[-2:0:-1]  # ping-pong
    seq, durations = [], []
    for i, k in enumerate(path):
        nxt = path[(i + 1) % len(path)]
        seq.append((k, k, 0.0))
        durations.append(PAUSE_S if k in pauses else MOVE_S)
        seq += [(k, nxt, (j + 1) / (BLEND + 1)) for j in range(BLEND)]
        durations += [MOVE_S] * BLEND

    def frame(a, b, t, light):
        g = Image.blend(keys[a][0], keys[b][0], t)
        m = Image.blend(keys[a][1], keys[b][1], t)
        lines = []
        for y in range(ROWS):
            line = ""
            for x in range(COLS):
                if m.getpixel((x, y)) <= 127:
                    line += " "
                    continue
                v = min(max((g.getpixel((x, y)) - lo) / max(hi - lo, 1), 0), 1)
                line += RAMP[round((1 - v if light else v) * (len(RAMP) - 1))]
            lines.append(line.rstrip())
        return lines

    out = {"durations": durations, "font": FONT, "line": LINE,
           "dark": [frame(a, b, t, False) for a, b, t in seq],
           "light": [frame(a, b, t, True) for a, b, t in seq]}
    target = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "art_frames.json")
    with open(target, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(f"{len(seq)} frames, {sum(durations):.1f}s loop -> art_frames.json")


if __name__ == "__main__":
    order = [int(x) for x in sys.argv[2].split(",")]
    pauses = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [order[0], order[-1]]
    main(sys.argv[1], order, set(pauses))
