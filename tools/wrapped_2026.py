"""2026 Wrapped: a turning 3D rope coil drawn in ASCII.

One rigid turn of a helix looks the same as the coil moved down by one pitch, so
only UNIQ different pictures of a single pitch are needed.  Each picture is
stacked over the whole height with <use>, moved row by row and shown in turn:
UNIQ * ROWS real frames for the price of UNIQ.

usage: python tools/wrapped_2026.py
reads wrapped/wrapped_2026.json, writes wrapped/wrapped_2026_{dark,light}.svg and
the fold-out button wrapped/wrapped_2026_button_{dark,light}.svg
"""
import json
import os
from datetime import date, timedelta
from math import sin, cos, pi, sqrt, hypot, floor, ceil

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wrapped")
DATA = json.load(open(os.path.join(HERE, "wrapped_2026.json"), encoding="utf-8"))

W = 860
CX = 422
CW, CH = 5, 8                 # character cell in px
SX, SY = 2, 3                 # sub samples per cell
ROWS = 18                     # rows per pitch
PITCH = ROWS * CH
UNIQ = 6                      # sub frames per row step
FPS = 10.0
TURN = UNIQ * ROWS / FPS      # seconds per turn
RAD, TUBE = 83, 27            # coil radius and rope radius
EDGE = RAD + TUBE
TILT = 0.29
ST, CT = sin(TILT), cos(TILT)
DAY = 12                      # px per day
RAMP = ".:-=+*#%@"
MONTHS = {6: "Juni", 7: "Juli", 8: "August", 9: "September", 10: "Oktober", 11: "November", 12: "Dezember"}
SHORT = {6: "Jun", 7: "Jul", 8: "Aug", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Dez"}
DAYS = {6: 30, 7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}
LEFT, RIGHT = 22, 574         # text columns

THEMES = {
    "dark": dict(
        bg="#0d1117", border="#30363d", text="#c9d1d9", title="#f0f6fc", muted="#8b949e", faint="#3d444d",
        back=("#2c4a6e",), front=("#3f78b5", "#79c0ff", "#e2f2ff"),
        core=("#8a5524", "#e08f45", "#ffd2a1"), ring=("#4b5563", "#8b949e", "#d5dde5"), ringback="#30363d",
        digit=("#3f78b5", "#79c0ff", "#e2f2ff"), t_front="#0f2843", t_back="#0d1826", t_core="#2b1a0b", t_ring="#1a2029", accent="#ffa657", blue="#a5d6ff",
        kat=dict(start="#a5d6ff", cpp="#79c0ff", ki="#d2a8ff", app="#7ee787", spiel="#ff9b8e", tool="#e3b341",
                 web="#56d4dd", rekord="#ffa657")),
    "light": dict(
        bg="#ffffff", border="#d0d7de", text="#32383f", title="#1f2328", muted="#57606a", faint="#c3cbd4",
        back=("#b3cbe6",), front=("#0a3069", "#0969da", "#5cabf5"),
        core=("#8a3a00", "#cf6a14", "#f0a35e"), ring=("#32383f", "#6e7781", "#a5aeb8"), ringback="#d0d7de",
        digit=("#0a3069", "#0969da", "#5cabf5"), t_front="#dcecfb", t_back="#f3f8fd", t_core="#fdeede", t_ring="#eef1f4", accent="#953800", blue="#0550ae",
        kat=dict(start="#0550ae", cpp="#0969da", ki="#8250df", app="#1a7f37", spiel="#c4321c", tool="#7d5600",
                 web="#0b7285", rekord="#953800")),
}


def esc(s):
    out = []
    for c in s:
        if c in "&<>":
            out.append({"&": "&amp;", "<": "&lt;", ">": "&gt;"}[c])
        else:
            out.append(c if ord(c) < 128 else "&#%d;" % ord(c))
    return "".join(out)


def num(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


# ---------------------------------------------------------------- renderer
class Canvas:
    """Character grid with a z-buffer on a finer sub grid."""

    def __init__(self, x0, y0, cols, rows):
        self.x0, self.y0, self.cols, self.rows = x0, y0, cols, rows
        self.w, self.h = cols * SX, rows * SY
        self.z = [-1e9] * (self.w * self.h)
        self.v = [None] * (self.w * self.h)

    def plot(self, x, y, z, value, tag):
        i = int(floor((x - self.x0) * SX / CW))
        j = int(floor((y - self.y0) * SY / CH))
        if 0 <= i < self.w and 0 <= j < self.h:
            k = j * self.w + i
            if z > self.z[k]:
                self.z[k] = z
                self.v[k] = (value, tag)

    def cells(self):
        """yield row, col, tag, mean value, coverage"""
        full = SX * SY
        for r in range(self.rows):
            for c in range(self.cols):
                got = {}
                for b in range(SY):
                    for a in range(SX):
                        q = self.v[(r * SY + b) * self.w + c * SX + a]
                        if q:
                            got.setdefault(q[1], []).append(q[0])
                if not got:
                    continue
                tag = max(sorted(got), key=lambda t: len(got[t]))
                vals = got[tag]
                cover = sum(len(x) for x in got.values()) / full
                if cover < 0.34:
                    continue
                yield r, c, tag, sum(vals) / len(vals), cover


LIGHT = (-0.40, -0.58, 0.71)


def shade(nx, ny, nz, groove):
    d = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    hx, hy, hz = LIGHT[0], LIGHT[1], LIGHT[2] + 1
    hl = sqrt(hx * hx + hy * hy + hz * hz)
    s = max(0.0, (nx * hx + ny * hy + nz * hz) / hl) ** 22
    rim = (1 - max(0.0, nz)) ** 3 * 0.16 * (1 if nx > 0 else 0.4)
    v = 0.13 + 0.60 * max(0.0, d) ** 1.25 + 0.42 * s + rim
    return max(0.0, min(1.0, v * (0.50 + 0.50 * groove)))


def tube(cv, path, radius, twist, phase, tagger, step=1.2):
    """path: list of (x, y, z, arc) in view space; rope grooves run diagonally"""
    n = max(12, int(2 * pi * radius / step))
    ring = [(cos(2 * pi * k / n), sin(2 * pi * k / n), k / n) for k in range(n)]
    for i in range(len(path) - 1):
        x, y, z, u = path[i]
        x2, y2, z2, _ = path[i + 1]
        tx, ty, tz = x2 - x, y2 - y, z2 - z
        tl = sqrt(tx * tx + ty * ty + tz * tz) or 1
        tx, ty, tz = tx / tl, ty / tl, tz / tl
        # frame: a = any vector perpendicular to t that points to the viewer, b = t x a
        ax, ay, az = -tz * tx, -tz * ty, 1 - tz * tz
        al = sqrt(ax * ax + ay * ay + az * az)
        if al < 1e-3:
            continue
        ax, ay, az = ax / al, ay / al, az / al
        bx, by, bz = ty * az - tz * ay, tz * ax - tx * az, tx * ay - ty * ax
        tag = tagger(i)
        for c, s, w in ring:
            nz = c * az + s * bz
            if nz < -0.05:
                continue
            nx, ny = c * ax + s * bx, c * ay + s * by
            f = (u * twist + phase + (w if w < 0.5 else w - 1) * 1.6) % 1.0
            g = min(1.0, (sin(pi * f)) ** 0.7 * 1.15)
            cv.plot(x + radius * nx, y + radius * ny, z + radius * nz, shade(nx, ny, nz, g), tag)


def char_for(v, cover, light):
    if light:
        k = (1 - v) * 0.86 + 0.10
    else:
        k = 0.06 + v * 0.98
    k *= 0.55 + 0.45 * cover
    return RAMP[max(0, min(len(RAMP) - 1, int(k * len(RAMP))))]


def level(v):
    return 0 if v < 0.34 else (1 if v < 0.70 else 2)


def rows_to_text(cells, x0, y0, light, gap=7):
    """cells: {(row, col): (value, cover)} -> list of <text>, runs split at wide gaps"""
    rows = {}
    for (r, c), q in cells.items():
        rows.setdefault(r, {})[c] = q
    out = []
    for r in sorted(rows):
        cols = sorted(rows[r])
        runs, run = [], [cols[0]]
        for c in cols[1:]:
            if c - run[-1] > gap:
                runs.append(run)
                run = []
            run.append(c)
        runs.append(run)
        for run in runs:
            s = "".join(char_for(*rows[r][c], light) if c in rows[r] else " " for c in range(run[0], run[-1] + 1))
            out.append('<text x="%s" y="%s">%s</text>' % (num(x0 + run[0] * CW), num(y0 + r * CH + 6.5), s))
    return out


def silhouette(cells, x0, y0):
    """path that covers the given cells, one rect per run"""
    rows = {}
    for r, c in cells:
        rows.setdefault(r, []).append(c)
    d = []
    for r in sorted(rows):
        cols = sorted(rows[r])
        a = b = cols[0]
        for c in cols[1:] + [10 ** 6]:
            if c - b > 1:
                d.append("M%d %dh%dv%dh-%dz" % (x0 + a * CW, y0 + r * CH, (b - a + 1) * CW, CH, (b - a + 1) * CW))
                a = c
            b = c
    return "".join(d)


# ---------------------------------------------------------------- pieces
def coil_frame(frame, light):
    """one pitch of the coil; returns back layer, mask path, three front layers"""
    alpha = 2 * pi * frame / (UNIQ * ROWS)
    cols = 2 * ((EDGE + CW) // CW + 1)
    x0 = CX - cols // 2 * CW
    cv = Canvas(x0, 0, cols, ROWS)
    lift = PITCH / CT / (2 * pi)
    n = 560
    path = []
    for i in range(-n, 2 * n + 1):
        th = 2 * pi * i / n
        y3 = lift * (th + alpha)
        x3, z3 = RAD * sin(th), RAD * cos(th)
        y = y3 * CT + z3 * ST
        path.append((CX + x3, y, z3 * CT - y3 * ST, (th - alpha) / (2 * pi)))
    keep = [i for i in range(len(path) - 1) if -40 < path[i][1] < PITCH + 40]
    # draw contiguous stretches only
    seg = []
    for i in keep:
        if seg and i != seg[-1] + 1:
            tube(cv, [path[k] for k in seg], TUBE, ROWS, 0, lambda k, s=seg: tag_of(s[k], n))
            seg = []
        seg.append(i)
    tube(cv, [path[k] for k in seg], TUBE, ROWS, 0, lambda k, s=seg: tag_of(s[k], n))
    back, front, fl = {}, set(), [{}, {}, {}]
    for r, c, tag, v, cover in cv.cells():
        if tag == "b":
            back[(r, c)] = (v * 0.8, cover)
        else:
            front.add((r, c))
            fl[level(v)][(r, c)] = (v, cover)
    return (rows_to_text(back, x0, 0, light), silhouette(back, x0, 0), silhouette(front, x0, 0),
            [rows_to_text(q, x0, 0, light) for q in fl])


def tag_of(i, n):
    return "f" if cos(2 * pi * (i - n) / n) > 0 else "b"


def digit_paths():
    """centre lines of 2 0 2 6 in a 100 x 140 box"""
    def arc(cx, cy, rx, ry, a0, a1, z0=0.0, z1=0.0, n=90):
        return [(cx + rx * cos(a0 + (a1 - a0) * i / n), cy + ry * sin(a0 + (a1 - a0) * i / n),
                 z0 + (z1 - z0) * i / n) for i in range(n + 1)]

    def line(p, q, n=60):
        return [tuple(p[k] + (q[k] - p[k]) * i / n for k in range(3)) for i in range(n + 1)]
    two = arc(50, 38, 42, 38, pi * 1.04, pi * 2.16)
    x, y, _ = two[-1]
    two += line((x, y, 0), (8, 140, 0))[1:] + line((8, 140, 6), (98, 140, 6))
    zero = arc(50, 70, 44, 70, -pi / 2, pi * 1.5, n=300)
    six = arc(92, 98, 84, 100, -pi * 0.56, -pi * 0.985, 0, 0, 120)
    six += arc(50, 99, 42, 41, pi * 1.0, pi * 3.06, 0, 26, 220)
    return [two, zero, two, six]


def digits(light, x0, y0, sx, sy, step, radius):
    cols, rows = (W - 40) // CW, int((140 * sy + 2 * radius) / CH) + 3
    gy = y0 - radius - CH
    cv = Canvas(20, gy, cols, rows)
    for k, raw in enumerate(digit_paths()):
        # resample evenly, about 1 px
        pts = [(x0 + k * step + p[0] * sx, y0 + p[1] * sy, p[2]) for p in raw]
        path, arc = [], 0.0
        for a, b in zip(pts, pts[1:]):
            d = hypot(b[0] - a[0], b[1] - a[1])
            m = max(1, int(d / 1.0))
            for i in range(m):
                t = i / m
                path.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t,
                             (arc + d * t)))
            arc += d
        path.append((*pts[-1], arc))
        tube(cv, path, radius, 1 / 30.0, 0.25, lambda i: "f", 1.0)
        for end in (path[0], path[-1]):       # round caps
            for a in range(0, 90, 4):
                for b in range(0, 360, 4):
                    ca, sa = cos(a * pi / 180), sin(a * pi / 180)
                    nx, ny, nz = sa * cos(b * pi / 180), sa * sin(b * pi / 180), ca
                    cv.plot(end[0] + radius * nx, end[1] + radius * ny, end[2] + radius * nz - 1.5,
                            shade(nx, ny, nz, 0.8), "f")
    fl = [{}, {}, {}]
    for r, c, _, v, cover in cv.cells():
        fl[level(v)][(r, c)] = (v, cover)
    return silhouette([k for q in fl for k in q], 20, gy), [rows_to_text(q, 20, gy, light) for q in fl]


def drum(radius, height, light, lid, clear=0):
    """ring around the coil at y = 0 (top edge centre); returns back layer, mask path, front layers"""
    cols = 2 * (radius // CW + 2)
    x0 = CX - cols // 2 * CW
    ry = radius * ST
    top = -int(ceil(ry / CH)) * CH
    rows = int(ceil((height + ry - top) / CH)) + 1
    back, front, fl = {}, set(), [{}, {}, {}]
    for r in range(rows):
        y = top + r * CH + CH / 2
        for c in range(cols):
            x = x0 + c * CW + CW / 2 - CX
            if abs(x) > radius:
                continue
            nx = x / radius
            nz = sqrt(1 - nx * nx)
            up, down = -ry * nz, ry * nz
            if down <= y <= height + down:                      # outer front wall
                edge = min(y - down, height + down - y)
                v = 0.16 + 0.62 * max(0.0, -nx * 0.55 + nz * 0.62) + (0.30 if edge < CH * 0.8 else 0)
                stave = ((x * 1.0 / radius) * 9) % 1.0
                if edge >= CH * 0.8:
                    v *= 0.78 if stave < 0.16 else 0.92
                front.add((r, c))
                if clear and abs(x) < clear and edge > CH * 0.8:
                    continue
                fl[level(v)][(r, c)] = (min(1, v), 1)
            elif up <= y < down:
                if lid:
                    q = hypot(x, y / ST) / radius
                    v = 0.30 + 0.38 * (0.5 - 0.5 * nx) + (0.25 if 0.80 < q < 0.90 else 0) - (0.2 if q < 0.35 else 0)
                    front.add((r, c))
                    fl[level(v)][(r, c)] = (max(0.05, min(1, v)), 1)
                elif y < up + height * 0.62:                    # inner back wall
                    back[(r, c)] = (0.25 + 0.35 * max(0, nx), 1)
    return (rows_to_text(back, x0, top, light), silhouette(front, x0, top),
            [rows_to_text(q, x0, top, light) for q in fl])


def core(light, y0, y1, radius_at):
    """turned spindle on the axis: radius = commits of the day"""
    cols = 30
    x0 = CX - cols // 2 * CW
    fl, mask = [{}, {}, {}], set()
    for r in range(int((y1 - y0) / CH)):
        y = y0 + r * CH + CH / 2
        rad = radius_at(y)
        slope = (radius_at(y - CH) - radius_at(y + CH)) / (2 * CH)
        for c in range(cols):
            x = x0 + c * CW + CW / 2 - CX
            if abs(x) > rad:
                continue
            nx = x / rad
            nz = sqrt(1 - nx * nx)
            ny = max(-0.9, min(0.9, slope))
            v = 0.16 + 0.7 * max(0.0, -0.5 * nx + 0.75 * nz + 0.35 * ny) + 0.3 * max(0.0, -nx * 0.45 + nz * 0.9) ** 14
            v = max(0.05, min(1, v * 0.95))
            mask.add((r, c))
            fl[level(v)][(r, c)] = (v, 1)
    return silhouette(mask, x0, y0), [rows_to_text(q, x0, y0, light) for q in fl]


# ---------------------------------------------------------------- layout
def wrap(s, width):
    """balanced two line wrap, breaks after a comma where possible"""
    if len(s) <= width:
        return [s]
    best = None
    for i, ch in enumerate(s):
        if ch == " " and i <= width and len(s) - i - 1 <= width:
            cost = abs(i - (len(s) - i)) - (8 if s[i - 1] == "," else 0) + (30 if s[i - 1] == "-" or s[i + 1].isdigit() else 0)
            if best is None or cost < best[0]:
                best = (cost, i)
    return [s[:best[1]], s[best[1] + 1:]]


def spread(items):
    """push blocks apart, keep them close to their day"""
    ys = [m["y"] for m in items]
    for _ in range(4000):
        moved = False
        for i in range(len(ys) - 1):
            lack = ys[i] + items[i]["h"] - ys[i + 1]
            if lack > 0.05:
                ys[i] -= lack / 2
                ys[i + 1] += lack / 2
                moved = True
        if not moved:
            break
    for m, y in zip(items, ys):
        m["ty"] = round(y)


def build(name):
    t = THEMES[name]
    light = name == "light"
    o, defs = [], []
    # vertical plan
    top = 424
    sect = 92
    y, month_y, day_y = top, {}, {}
    for mo in MONTHS:
        month_y[mo] = y
        y += sect
        for d in range(1, DAYS[mo] + 1):
            day_y[(mo, d)] = y + (d - 0.5) * DAY
        y += DAYS[mo] * DAY
    base = y + 44
    total = base + 382

    # commits per day -> spindle radius
    per_day = {tuple(int(q) for q in k.split("-")): v for k, v in DATA["commits_je_tag"].items()}
    marks = sorted((day_y[k], 5 + 57 * sqrt(per_day.get(k, 0) / 116.0)) for k in day_y)

    def radius_at(yy):
        near = [r * (1 - abs(yy - q) / DAY * 0.75) for q, r in marks if abs(yy - q) < DAY]
        return max([5] + near)

    # milestones, alternating sides
    ms = []
    for i, m in enumerate(DATA["meilensteine"]):
        mo, d = (int(q) for q in m["datum"].split("-"))
        lines = wrap(m["text"], 31)
        ms.append(dict(m, mo=mo, d=d, y=day_y[(mo, d)], left=i % 2 == 0, lines=lines, h=62 + 18 * len(lines)))
    spread([m for m in ms if m["left"]])
    spread([m for m in ms if not m["left"]])

    # animation: groups u = 0..UNIQ-1, each visible one frame in UNIQ and stepping one row per cycle
    cyc = UNIQ / FPS
    css = [
        "text{white-space:pre}",
        # every font in this stack is 0.60 em wide, so the grid fits without textLength (slow to paint)
        ".a{font-size:8.31px;font-family:'Lucida Console',Menlo,'DejaVu Sans Mono','Liberation Mono',monospace}",
        ".v{visibility:hidden;animation:v %.2fs steps(1,end) infinite}" % cyc,
        "@keyframes v{0%%{visibility:visible}%.3f%%{visibility:hidden}100%%{visibility:hidden}}" % (100.0 / UNIQ),
        ".r{animation:r %.2fs steps(%d,end) infinite;animation-delay:0s}" % (TURN, ROWS),
        "@keyframes r{to{transform:translateY(%dpx)}}" % PITCH,
        ".g{opacity:0;animation:g %.2fs linear infinite}" % TURN,
        "@keyframes g{0%{opacity:1}7%{opacity:.85}30%{opacity:0}92%{opacity:0}100%{opacity:1}}",
        ".t{font-size:17px;font-weight:bold;fill:%s}.b{font-size:14px;fill:%s}.d{font-size:14px;fill:%s}"
        % (t["title"], t["text"], t["muted"]),
        ".c{font-size:11px;fill:%s}.n{font-size:13px;font-weight:bold}" % t["muted"],
    ]
    for u in range(UNIQ):
        css.append(".v%d{animation-delay:%.2fs}" % (u, u / FPS - cyc))
    css.append("@media (prefers-reduced-motion:reduce){.v,.r,.g{animation:none}.v0{visibility:visible}.g{opacity:.75}}")

    # one pitch per sub frame, stacked
    clip_top, clip_bot = top + 10, base + 48
    copies = int(ceil((clip_bot - clip_top) / PITCH)) + 1
    fronts, backs = [], []
    for u in range(UNIQ):
        back, bmask, mask, fl = coil_frame(u, light)
        defs.append('<g id="b%d"><path d="%s" fill="%s"/>%s</g>' % (u, bmask, t["t_back"], "".join(back)))
        defs.append('<g id="f%d"><path d="%s" fill="%s"/>%s</g>' % (u, mask, t["t_front"], "".join(
            '<g fill="%s">%s</g>' % (t["front"][k], "".join(fl[k])) for k in range(3))))
        for ident, dest in (("b", backs), ("f", fronts)):
            uses = "".join('<use href="#%s%d" y="%d"/>' % (ident, u, clip_top + (k - 1) * PITCH) for k in range(copies))
            dest.append('<g class="v v%d"><g class="r">%s</g></g>' % (u, uses))
    defs.append('<clipPath id="k"><path d="M0 %dH%dV%dH0z"/></clipPath>' % (clip_top, W, clip_bot))

    # month rings
    ring_r, ring_h = 130, 52
    ry = ring_r * ST
    for ident, lid in (("m", False), ("l", True)):
        back, mask, fl = drum(ring_r, ring_h, light, lid, 72)
        defs.append('<g id="%sb" fill="%s">%s</g>' % (ident, t["ringback"], "".join(back)))
        defs.append('<g id="%sf"><path d="%s" fill="%s"/>%s</g>' % (ident, mask, t["t_ring"], "".join(
            '<g fill="%s">%s</g>' % (t["ring"][k], "".join(fl[k])) for k in range(3))))
    foot = []
    for rr, hh, dy, lid in ((186, 24, 42, True),):
        _, mask, fl = drum(rr, hh, light, lid)
        foot.append('<g transform="translate(0 %d)"><path d="%s" fill="%s"/>%s</g>' % (base + dy, mask, t["t_ring"], "".join(
            '<g fill="%s">%s</g>' % (t["ring"][k], "".join(fl[k])) for k in range(3))))
    back, mask, fl = drum(150, 36, light, False)
    base_back = '<g fill="%s" transform="translate(0 %d)">%s</g>' % (t["ringback"], base, "".join(back))
    base_front = '<g transform="translate(0 %d)"><path d="%s" fill="%s"/>%s</g>' % (base, mask, t["t_ring"], "".join(
        '<g fill="%s">%s</g>' % (t["ring"][k], "".join(fl[k])) for k in range(3)))

    # ---- header
    dmask, dl = digits(light, 134, 62, 1.10, 1.02, 162, 21)
    o.append('<g class="a"><path d="%s" fill="%s"/>%s</g>' % (dmask, t["t_front"], "".join('<g fill="%s">%s</g>' % (t["digit"][k], "".join(dl[k])) for k in range(3))))
    o.append('<text x="%d" y="284" text-anchor="middle" font-size="28" font-weight="bold" letter-spacing="13" fill="%s">'
             'Wrapped</text>' % (W // 2 + 6, t["title"]))
    o.append('<text x="%d" y="312" text-anchor="middle" font-size="14" fill="%s">%s</text>'
             % (W // 2, t["accent"], esc(DATA["name"])))
    o.append('<text x="%d" y="342" text-anchor="middle" font-size="15" fill="%s">%s</text>'
             % (W // 2, t["text"], esc("Nur eine Auswahl - nicht alle meine Projekte sind hier zu sehen")))

    # ---- coil, spindle, rings
    o.append('<g class="a">')
    for mo in list(MONTHS)[1:]:
        o.append('<use href="#mb" y="%d"/>' % month_y[mo])
    o += foot
    o.append(base_back)
    o.append('<g clip-path="url(#k)" fill="%s">%s</g>' % (t["back"][0], "".join(backs)))
    mask, fl = core(light, top + 9, base + 10, radius_at)
    o.append('<path d="%s" fill="%s"/>' % (mask, t["t_core"]))
    o += ['<g fill="%s">%s</g>' % (t["core"][k], "".join(fl[k])) for k in range(3)]
    o.append('<g clip-path="url(#k)">%s</g>' % "".join(fronts))
    for mo in MONTHS:
        o.append('<use href="#%sf" y="%d"/>' % ("l" if mo == 6 else "m", month_y[mo]))
    o.append(base_front)
    o.append('</g>')
    for mo in MONTHS:
        yy = month_y[mo] + ry
        o.append('<text x="%d" y="%d" text-anchor="middle" font-size="17" font-weight="bold" letter-spacing="2" fill="%s">'
                 '%s</text>' % (CX + 1, yy + 20, t["title"], MONTHS[mo].upper()))
        o.append('<text x="%d" y="%d" text-anchor="middle" font-size="13" fill="%s">%d Commits</text>'
                 % (CX, yy + 37, t["accent"], DATA["commits_je_monat"][str(mo)]))

    # ---- milestones
    for m in ms:
        col = t["kat"][m["kat"]]
        side = -1 if m["left"] else 1
        x = LEFT if m["left"] else RIGHT
        node = CX + side * (EDGE + 8)
        ny, ty = m["y"], m["ty"]
        date = "%d. %s" % (m["d"], SHORT[m["mo"]])
        badge = "[%s]" % DATA["kategorien"][m["kat"]]
        # time at which the coil touches this node
        th = pi / 2 * side
        phase = ((ny - clip_top) - PITCH * th / (2 * pi)) / PITCH % 1.0
        delay = phase * TURN - TURN
        # connector in ASCII
        wire = []

        def run(xa, xb, yy, ch="-"):
            n = int(round((xb - xa) / 6.0))
            if n > 0:
                wire.append('<text x="%s" y="%s" textLength="%d">%s</text>' % (num(xa), num(yy + 4), n * 6, ch * n))
        text_w = (len(date) + 1 + len(badge)) * 8.5 + 8
        bend = node + side * 17
        tip = node + side * 9
        if m["left"]:
            start = LEFT + text_w
            if abs(ny - ty) < 5:
                run(start, tip, ty)
                ny = ty
            else:
                run(start, bend - 3, ty)
                run(bend + 3, tip, ny)
        else:
            if abs(ny - ty) < 5:
                run(tip, x - 4, ty)
                ny = ty
            else:
                run(tip, bend - 3, ny)
        if ny != ty:
            s = 1 if ny > ty else -1
            wire.append('<text x="%s" y="%s">%s</text>' % (num(bend - 3), num(ty + 4), "." if s > 0 else "'"))
            wire.append('<text x="%s" y="%s">%s</text>' % (num(bend - 3), num(ny + 4), "'" if s > 0 else "."))
            yy = min(ty, ny) + 9
            while yy < max(ty, ny) - 3:
                wire.append('<text x="%s" y="%s">|</text>' % (num(bend - 3), num(yy + 4)))
                yy += 9
        wires = "".join(wire)
        o.append('<g class="c">%s</g>' % wires)
        node_t = '<text class="n" x="%s" y="%s" text-anchor="middle">(o)</text>' % (num(node), num(ny + 4))
        o.append('<g fill="%s">%s</g>' % (col, node_t))
        o.append('<g class="g" style="animation-delay:%.2fs" fill="%s"><circle cx="%s" cy="%s" r="26" fill="url(#h%s)"/>'
                 '<g font-size="11">%s</g>%s</g>' % (delay, col, num(node), num(ny), m["kat"], wires, node_t))
        o.append('<text class="d" x="%d" y="%d">%s <tspan fill="%s">%s</tspan></text>' % (x, ty + 5, date, col, esc(badge)))
        o.append('<text class="t" x="%d" y="%d">%s</text>' % (x, ty + 28, esc(m["titel"])))
        o.append('<text class="b" x="%d" y="%d">%s</text>' % (x, ty + 48, " ".join(
            '<tspan x="%d" dy="%d">%s</tspan>' % (x, 0 if k == 0 else 18, esc(s)) for k, s in enumerate(m["lines"]))))
    for k, col in t["kat"].items():
        defs.append('<radialGradient id="h%s"><stop offset="0" stop-color="%s" stop-opacity=".55"/>'
                    '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (k, col, col))

    # ---- strongest days that have no milestone, only where a column is free
    taken = {(m["mo"], m["d"]) for m in ms}
    for mo in MONTHS:
        best = max(v for k, v in per_day.items() if k[0] == mo)
        for k in sorted(k for k in per_day if k[0] == mo and (per_day[k] == best or per_day[k] >= 50)):
            yy = day_y[k]
            for side in (1, -1):
                near = [m for m in ms if m["left"] == (side < 0) and m["ty"] - 34 < yy < m["ty"] + m["h"] + 4]
                if k in taken or near:
                    continue
                x = CX + side * (EDGE + 8)
                xa = x + 9 if side > 0 else x - 27
                o.append('<text x="%d" y="%s" text-anchor="middle" font-size="12" fill="%s">+</text>' % (x, num(yy + 4), t["muted"]))
                o.append('<text x="%d" y="%s" textLength="18" font-size="11" fill="%s">---</text>' % (xa, num(yy + 4), t["muted"]))
                o.append('<text x="%d" y="%s"%s font-size="13" fill="%s">%d. %s, %d Commits</text>'
                         % (RIGHT if side > 0 else x - 33, num(yy + 4), "" if side > 0 else ' text-anchor="end"',
                            t["muted"], k[1], SHORT[mo], per_day[k]))
                taken.add(k)
                ms.append(dict(left=side < 0, ty=yy, h=16))
    # ---- totals, set like the card above
    z = DATA["zahlen"]
    bd = [int(q) for q in z["bester_tag"]["datum"].split("-")]
    dot = lambda n: "{:,}".format(n).replace(",", ".")
    rows = [("Commits", dot(z["commits"])), ("Pull Requests", dot(z["pull_requests"])),
            ("Aktive Tage", str(z["aktive_tage"])),
            ("Repos", str(z["repos"])), ("L\u00e4ngste Serie", "%d Tage" % z["laengste_serie_tage"]),
            ("Bester Tag", "%d. %s, %d Commits" % (bd[1], SHORT[bd[0]], z["bester_tag"]["commits"]))]
    fy = base + 178
    for i, (k, v) in enumerate(rows):
        x = 40 if i < 3 else 446
        yy = fy + (i % 3) * 30
        width = 374
        a, b = x + (len(k) + 1) * 9.1 + 8, x + width - len(v) * 9.1 - 8
        n = int((b - a) / 9)
        o.append('<text x="%d" y="%d" font-size="15" fill="%s">%s:</text>' % (x, yy, t["accent"], esc(k)))
        o.append('<text x="%s" y="%d" font-size="15" fill="%s" textLength="%d">%s</text>'
                 % (num(b - n * 9), yy, t["faint"], n * 9, "." * n))
        o.append('<text x="%d" y="%d" font-size="15" text-anchor="end" fill="%s">%s</text>'
                 % (x + width, yy, t["title"], esc(v)))

    # ---- closing line: contributions of the year
    ly = fy + 88
    o.append('<path d="M40 %dH820" stroke="%s"/>' % (ly, t["border"]))
    o.append('<text x="%d" y="%d" font-size="40" font-weight="bold" text-anchor="end" fill="url(#hc)">%s</text>'
             % (W // 2 - 36, ly + 56, dot(z["contributions"])))
    o.append('<text x="%d" y="%d" font-size="19" font-weight="bold" fill="%s">Contributions dieses Jahr</text>'
             % (W // 2 - 16, ly + 42, t["title"]))
    o.append('<text x="%d" y="%d" font-size="13" fill="%s">%s</text>'
             % (W // 2 - 16, ly + 63, t["muted"], esc("Commits, Pull Requests, Issues - mit privaten Repos")))
    o.append('<text x="%d" y="%d" text-anchor="middle" font-size="13" fill="%s">Stand: 31. Dezember 2026</text>'
             % (W // 2, ly + 94, t["muted"]))
    defs.append('<linearGradient id="hc"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
                % (t["accent"], t["kat"]["ki"]))

    H = total
    head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'font-family="Consolas, Menlo, \'DejaVu Sans Mono\', monospace" xml:space="preserve">' % (W, H, W, H))
    svg = head + "\n<title>2026 Wrapped - FiveHyperion</title>\n<style>%s</style>\n<defs>%s</defs>\n" % ("".join(css), "\n".join(defs))
    svg += '<rect x=".5" y=".5" width="%d" height="%d" rx="10" fill="%s" stroke="%s"/>\n' % (W - 1, H - 1, t["bg"], t["border"])
    svg += "\n".join(o) + "\n</svg>\n"
    fn = os.path.join(HERE, "wrapped_2026_%s.svg" % name)
    open(fn, "w", encoding="ascii", newline="\n").write(svg)
    print(fn, H, len(svg) // 1024, "KB")


# ---------------------------------------------------------------- fold-out button
BUTTON_THEMES = {
    "dark": dict(bg0="#0d1117", bg1="#161b22", line="#30363d", text="#f0f6fc", mute="#8b949e",
                 a="#ffa657", b="#a5d6ff", c="#d2a8ff", shine="#ffffff", so=".10"),
    "light": dict(bg0="#ffffff", bg1="#f6f8fa", line="#d0d7de", text="#1f2328", mute="#59636e",
                  a="#bc4c00", b="#0969da", c="#8250df", shine="#ffffff", so=".75"),
}
BW, BH = 860, 116


def button_bars(t):
    days, d, out = DATA["commits_je_tag"], date(2026, 6, 3), []
    end = date(2026, 12, 31)
    n = (end - d).days + 1
    step = 380 / n
    top = max(days.values())
    for i in range(n):
        c = days.get((d + timedelta(i)).strftime("%m-%d"), 0)
        h = 2 + 50 * (c / top) ** 0.6 if c else 1.2
        out.append(f'<rect x="{392 + i * step:.1f}" y="{84 - h:.1f}" width="{step * 0.68:.2f}" height="{h:.1f}"/>')
    return "".join(out)


def button(name):
    t = BUTTON_THEMES[name]
    z = DATA["zahlen"]
    commits = f'{z["commits"]:,}'.replace(",", ".")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{BW}" height="{BH}" viewBox="0 0 {BW} {BH}" font-family="Consolas, Menlo, monospace">
<title>2026 Wrapped - aufklappen</title>
<defs>
<linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{t['a']}"/><stop offset=".5" stop-color="{t['c']}"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
<linearGradient id="gb" gradientUnits="userSpaceOnUse" x1="392" x2="772" y1="0" y2="0"><stop offset="0" stop-color="{t['a']}"/><stop offset=".5" stop-color="{t['c']}"/><stop offset="1" stop-color="{t['b']}"/></linearGradient>
<linearGradient id="p" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{t['bg1']}"/><stop offset="1" stop-color="{t['bg0']}"/></linearGradient>
<linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="{t['shine']}" stop-opacity="0"/><stop offset=".5" stop-color="{t['shine']}" stop-opacity="{t['so']}"/><stop offset="1" stop-color="{t['shine']}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect x="2" y="2" width="{BW - 4}" height="{BH - 4}" rx="10"/></clipPath>
</defs>
<style>
.s{{animation:s 7s ease-in-out infinite}}@keyframes s{{0%,35%{{transform:translateX(-260px)}}80%,100%{{transform:translateX(900px)}}}}
.v{{animation:v 1.8s ease-in-out infinite}}@keyframes v{{0%,100%{{transform:translateY(-3px)}}50%{{transform:translateY(4px)}}}}
.o{{animation:o 3.6s ease-in-out infinite}}@keyframes o{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.s,.v,.o{{animation:none}}.s{{display:none}}}}
</style>
<rect x="1.5" y="1.5" width="{BW - 3}" height="{BH - 3}" rx="10" fill="url(#p)" stroke="{t['line']}"/>
<g clip-path="url(#c)">
<rect x="2" y="2" width="5" height="{BH - 4}" fill="url(#g)"/>
<text x="30" y="58" font-size="44" font-weight="700" fill="url(#g)" textLength="104">2026</text>
<text x="150" y="58" font-size="30" font-weight="700" fill="{t['text']}" letter-spacing="3" textLength="190">WRAPPED</text>
<text x="31" y="89" font-size="14.5" fill="{t['mute']}">Nur eine Auswahl meiner Projekte</text>
<g fill="url(#gb)">{button_bars(t)}</g>
<g font-size="12" fill="{t['mute']}"><text x="392" y="102">Juni</text><text x="582" y="102" text-anchor="middle">{commits} Commits</text><text x="772" y="102" text-anchor="end">Dezember</text></g>
<circle class="o" cx="816" cy="58" r="23" fill="none" stroke="url(#g)" stroke-width="2"/>
<path class="v" d="M806 53l10 10 10-10" fill="none" stroke="{t['text']}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
<g class="s"><path d="M0 0h90l-50 {BH}h-90z" fill="url(#s)" transform="scale(2 1)"/></g>
</g>
</svg>
'''


if __name__ == "__main__":
    for theme in THEMES:
        build(theme)
        with open(os.path.join(HERE, "wrapped_2026_button_%s.svg" % theme), "w", encoding="ascii", newline="\n") as f:
            f.write(button(theme))
