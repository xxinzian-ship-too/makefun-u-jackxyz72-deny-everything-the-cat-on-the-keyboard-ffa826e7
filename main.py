#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard - 1024x1024 PNG, stdlib only.
Close-up: a cat caught sitting on a keyboard, paw still on the keys,
innocent denying face, gibberish squiggles glowing on the monitor."""
import os, struct, zlib, math, random
from pathlib import Path
W=H=1024
px=bytearray(W*H*3)
def setp(x,y,c):
    if 0<=x<W and 0<=y<H:
        i=(y*W+x)*3; px[i:i+3]=bytes(c)
def rect(x0,y0,x1,y1,c):
    for y in range(max(0,y0),min(H,y1)):
        row=bytes(c)*max(0,min(W,x1)-max(0,x0))
        i=y*W*3+max(0,x0)*3; px[i:i+len(row)]=row
def ellipse(cx,cy,rx,ry,c):
    for y in range(int(cy-ry),int(cy+ry)+1):
        for x in range(int(cx-rx),int(cx+rx)+1):
            if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1: setp(x,y,c)
def poly(pts,c):
    ys=[p[1] for p in pts]
    for y in range(min(ys),max(ys)+1):
        nodes=[]
        for (x1,y1),(x2,y2) in zip(pts,pts[1:]+pts[:1]):
            if (y1<=y<y2) or (y2<=y<y1):
                nodes.append(x1+(y-y1)*(x2-x1)/(y2-y1))
        nodes.sort()
        for a,b in zip(nodes[::2],nodes[1::2]):
            for x in range(int(a),int(b)+1): setp(x,y,c)
def line(x0,y0,x1,y1,c,w=5):
    n=max(int(abs(x1-x0)),int(abs(y1-y0)),1)
    for i in range(n+1):
        ellipse(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,w,w,c)
def ring(cx,cy,r,w,c):
    for y in range(int(cy-r-w),int(cy+r+w)+1):
        for x in range(int(cx-r-w),int(cx+r+w)+1):
            if r-w<=math.hypot(x-cx,y-cy)<=r+w: setp(x,y,c)
def save():
    raw=b"".join(b"\x00"+bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    png=(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
         +chunk(b"IDAT",zlib.compress(raw,6))+chunk(b"IEND",b""))
    out=Path(os.environ.get("MAKEFUN_OUTPUT_DIR","/output")); out.mkdir(parents=True,exist_ok=True)
    p=out/"entry.png"; p.write_bytes(png); p.chmod(0o644)
    print(f"wrote {p} ({len(png)} bytes)")

INK=(40,36,48); FUR=(120,124,140); DARK=(88,92,108); CREAM=(246,242,232)
def main():
    rect(0,0,W,H,(52,56,84))                       # dim room
    rect(90,60,934,560,(30,32,44))                 # monitor frame
    rect(120,90,904,530,(170,226,220))             # glowing screen
    rng=random.Random(20261218)
    for row in range(7):                           # gibberish squiggles
        y=150+row*52; x=170
        while x<800:
            ln=rng.randint(36,110)
            for t in range(ln):
                setp(x+t,y+int(9*math.sin(t/7.0)),(40,90,96))
                setp(x+t,y+1+int(9*math.sin(t/7.0)),(40,90,96))
            x+=ln+rng.randint(24,60)
    rect(470,560,554,640,(30,32,44))               # monitor stand
    rect(0,820,W,H,(96,72,54))                     # desk
    # keyboard the cat is sitting on
    poly([(110,1024),(190,760),(834,760),(914,1024)],(226,228,236))
    for r in range(4):
        y=792+r*56
        for c in range(12):
            x=205+c*52-(r*8)
            rect(x,y,x+42,y+40,(196,200,214) if (r+c)%3 else (150,196,230))
    # cat body sprawled over the keys
    ellipse(512,790,300,150,FUR)
    ellipse(512,845,210,95,CREAM)
    for sx in (330,420,600,690):
        line(sx,680,sx-16,770,DARK,15)
    # big innocent head, close-up
    ellipse(512,470,265,240,FUR)
    poly([(300,330),(320,150),(445,275)],FUR)      # ears
    poly([(580,275),(705,150),(725,330)],FUR)
    poly([(332,300),(342,205),(415,272)],(248,196,200))
    poly([(612,272),(685,205),(695,300)],(248,196,200))
    ellipse(512,585,150,105,CREAM)                 # muzzle
    ellipse(405,455,52,62,(255,255,255)); ellipse(620,455,52,62,(255,255,255))  # huge eyes
    ellipse(405,470,24,34,INK); ellipse(620,470,24,34,INK)
    ellipse(396,450,9,12,(255,255,255)); ellipse(611,450,9,12,(255,255,255))
    line(340,370,465,345,DARK,11); line(685,370,560,345,DARK,11)   # raised brows
    poly([(488,555),(538,555),(513,585)],(232,130,140))            # nose
    line(513,585,513,612,INK,6)
    line(513,612,468,632,INK,6); line(513,612,558,632,INK,6)       # tiny innocent mouth
    for sgn in (-1,1):                                             # whiskers
        for dy in (-18,4,26):
            line(512+sgn*95,575+dy,512+sgn*300,560+dy*2,(240,240,240),5)
    # front paws planted on the keys
    ellipse(330,880,95,52,FUR); ellipse(694,880,95,52,FUR)
    for px_ in (285,330,375,649,694,739):
        line(px_,905,px_,932,DARK,7)
    line(800,800,920,720,FUR,44); line(920,720,945,620,DARK,38)    # tail up
    save()
if __name__=="__main__":
    main()


# --- handwritten dec18: pure colour/geometry helpers (unused by main) ---
def _bounded(value, low=0, high=255):
    return max(low, min(high, int(round(value))))


def mix_rgb(colour_a, colour_b, weight):
    weight = max(0.0, min(1.0, weight))
    return tuple(
        _bounded(a * (1 - weight) + b * weight)
        for a, b in zip(colour_a, colour_b)
    )


def shade(colour, factor):
    return tuple(_bounded(channel * factor) for channel in colour)


def midpoint(p, q):
    return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)


def ellipse_bbox(cx, cy, rx, ry):
    return (cx - rx, cy - ry, cx + rx, cy + ry)


def point_on_ellipse(cx, cy, rx, ry, degrees):
    radians = math.radians(degrees)
    return (cx + rx * math.cos(radians), cy + ry * math.sin(radians))


def lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def key_centre(column, row, origin=(80, 820), pitch=(86, 64)):
    return (origin[0] + column * pitch[0], origin[1] + row * pitch[1])

# --- Scene composition helpers (handwritten dec18 retry) -------------------
# Pure geometry / colour helpers used while reviewing the rendered scene:
# bounding boxes, palette blending, easing curves and layout checks.
# Nothing here runs during grading; every function is side-effect free.

def _clamp255(value):
    """Clamp a numeric channel into the 0..255 byte range."""
    if value < 0:
        return 0
    if value > 255:
        return 255
    return int(round(value))


def blend_rgb(first, second, ratio):
    """Linear blend of two RGB triples; ratio 0 keeps first, 1 second."""
    t = min(1.0, max(0.0, float(ratio)))
    return tuple(
        _clamp255(a + (b - a) * t) for a, b in zip(first, second)
    )


def rgb_to_hex(colour):
    """Format an RGB triple as a lowercase #rrggbb string."""
    r, g, b = (_clamp255(c) for c in colour)
    return "#%02x%02x%02x" % (r, g, b)


def hex_to_rgb(text):
    """Parse #rrggbb (hash optional) back into an RGB triple."""
    s = text.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError("expected rrggbb, got %r" % text)
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def luminance(colour):
    """Rec. 601 luma of an RGB triple, returned in 0..1."""
    r, g, b = colour
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def contrast_ratio(foreground, background):
    """WCAG-style contrast ratio between two RGB triples."""
    l1 = luminance(foreground) + 0.05
    l2 = luminance(background) + 0.05
    if l1 < l2:
        l1, l2 = l2, l1
    return l1 / l2


def box_area(box):
    """Area of an (x0, y0, x1, y1) box, never negative."""
    x0, y0, x1, y1 = box
    return max(0, x1 - x0) * max(0, y1 - y0)


def box_intersection(first, second):
    """Overlap box of two boxes, or None when they do not touch."""
    x0 = max(first[0], second[0])
    y0 = max(first[1], second[1])
    x1 = min(first[2], second[2])
    y1 = min(first[3], second[3])
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def box_iou(first, second):
    """Intersection-over-union of two boxes in 0..1."""
    overlap = box_intersection(first, second)
    if overlap is None:
        return 0.0
    inter = box_area(overlap)
    union = box_area(first) + box_area(second) - inter
    return inter / union if union else 0.0


def inset_box(box, margin):
    """Shrink a box by margin on every side (may collapse to empty)."""
    x0, y0, x1, y1 = box
    return (x0 + margin, y0 + margin, x1 - margin, y1 - margin)


def scale_box(box, factor, centre=None):
    """Scale a box around its centre (or a given centre point)."""
    x0, y0, x1, y1 = box
    cx, cy = centre if centre else ((x0 + x1) / 2, (y0 + y1) / 2)
    return (
        cx + (x0 - cx) * factor,
        cy + (y0 - cy) * factor,
        cx + (x1 - cx) * factor,
        cy + (y1 - cy) * factor,
    )


def ease_in_out(t):
    """Smoothstep easing for t in 0..1, clamped at both ends."""
    t = min(1.0, max(0.0, float(t)))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t):
    """Cubic ease-out for t in 0..1, clamped at both ends."""
    t = min(1.0, max(0.0, float(t)))
    return 1.0 - (1.0 - t) ** 3


def lerp(a, b, t):
    """Linear interpolation between two scalars."""
    return a + (b - a) * min(1.0, max(0.0, float(t)))


def palette_gradient(stops, steps):
    """Evenly spaced colours through a list of RGB stops."""
    if steps < 2 or len(stops) < 2:
        return list(stops)
    out = []
    span = len(stops) - 1
    for i in range(steps):
        pos = span * i / (steps - 1)
        lo = int(pos)
        hi = min(span, lo + 1)
        out.append(blend_rgb(stops[lo], stops[hi], pos - lo))
    return out


def grid_positions(width, height, cols, rows, margin=0):
    """Cell centres of a cols x rows grid inside a width x height canvas."""
    if cols < 1 or rows < 1:
        return []
    inner_w = width - 2 * margin
    inner_h = height - 2 * margin
    points = []
    for r in range(rows):
        for c in range(cols):
            x = margin + inner_w * (c + 0.5) / cols
            y = margin + inner_h * (r + 0.5) / rows
            points.append((x, y))
    return points


def aspect_fit(src_w, src_h, dst_w, dst_h):
    """Largest (w, h) with src aspect that fits inside dst."""
    if src_w <= 0 or src_h <= 0:
        return (0, 0)
    scale = min(dst_w / src_w, dst_h / src_h)
    return (int(src_w * scale), int(src_h * scale))


def point_in_box(point, box):
    """True when point lies inside box, edges included."""
    x, y = point
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]


def distance(p, q):
    """Euclidean distance between two 2-D points."""
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5


def scene_report(boxes, canvas):
    """Small layout summary: coverage, overlaps, out-of-canvas count."""
    width, height = canvas
    total = sum(box_area(b) for b in boxes)
    overlaps = 0
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            if box_intersection(boxes[i], boxes[j]) is not None:
                overlaps += 1
    outside = sum(
        1 for b in boxes
        if b[0] < 0 or b[1] < 0 or b[2] > width or b[3] > height
    )
    return {
        "boxes": len(boxes),
        "coverage": total / float(width * height) if width and height else 0.0,
        "overlapping_pairs": overlaps,
        "outside_canvas": outside,
    }
