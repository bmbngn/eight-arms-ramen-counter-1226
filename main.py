#!/usr/bin/env python3
"""Eight arms, eight jobs -- one octopus runs the ramen counter.

A stdlib-only 1024x1024 PNG renderer. Composition (readable in two
seconds): one huge coral octopus fills the centre in a white chef
headband with a red dot, brows down in concentration, while all eight
arms work at once -- ladling broth, lifting noodles on chopsticks,
holding a bowl, sliding a bowl along the counter, shaking seasoning,
cracking an egg, gripping a nori sheet and ringing the service bell.
Warm amber wall, indigo noren curtain, glowing paper lanterns and
three steaming bowls on the wooden counter sell the busy kitchen.
Saturated flat shapes with dark outlines keep every element legible
at thumbnail size.
"""

import math
import os
import struct
import zlib

W = H = 1024
BUF = bytearray(W * H * 3)


def px(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        BUF[i:i + 3] = bytes(rgb)


def rect(x0, y0, x1, y1, rgb):
    for y in range(max(0, y0), min(H, y1)):
        row = (y * W) * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            BUF[i:i + 3] = bytes(rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            px(x, y, rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            for x in range(int(a), int(b) + 1):
                px(x, y, rgb)


def stroke(points, width, rgb, taper=0.45):
    """Thick polyline/bezier-sample stroke, tapering toward the tip."""
    total = len(points)
    for i, (x, y) in enumerate(points):
        r = width * (1 - taper * i / max(1, total - 1)) / 2
        circle(int(x), int(y), max(2, int(r)), rgb)


def bezier(p0, p1, p2, p3, steps=90):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def line(x0, y0, x1, y1, width, rgb):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0)))
    stroke([(x0 + (x1 - x0) * i / steps, y0 + (y1 - y0) * i / steps)
            for i in range(steps + 1)], width, rgb, taper=0)


def wave(x, y0, y1, amp, width, rgb, phase=0.0):
    pts = [(x + amp * math.sin(phase + (y - y0) / 46.0), y)
           for y in range(y0, y1, 4)]
    stroke(pts, width, rgb, taper=0.25)


# palette
INK = (74, 28, 32)
CORAL = (240, 92, 66)
CORAL_D = (205, 62, 52)
CREAM = (255, 240, 214)
INDIGO = (38, 58, 120)
RED = (214, 40, 44)
GOLD = (255, 190, 64)
BROTH = (255, 166, 66)
NOODLE = (255, 214, 110)
GREEN = (64, 170, 84)
WOOD = (146, 84, 44)
WOOD_D = (110, 58, 30)


def background():
    for y in range(H):  # warm amber wall gradient
        t = y / H
        rect(0, y, W, y + 1,
             (int(255 - 60 * t), int(196 - 84 * t), int(110 - 52 * t)))
    # indigo noren curtain with slits and white rings
    rect(0, 0, W, 148, INDIGO)
    for x in range(170, W, 170):
        rect(x, 60, x + 10, 148, (255, 196, 110))
    for x in (90, 260, 430, 600, 770, 940):
        circle(x, 62, 30, CREAM)
        circle(x, 62, 19, INDIGO)
    rect(0, 148, W, 160, INK)
    # glowing paper lanterns
    for cx in (128, 896):
        line(cx, 160, cx, 196, 6, INK)
        circle(cx, 262, 74, (255, 214, 120))
        circle(cx, 262, 62, (255, 176, 84))
        ellipse(cx, 262, 30, 60, (255, 196, 96))
        rect(cx - 26, 188, cx + 26, 202, INK)
        rect(cx - 26, 322, cx + 26, 336, INK)


def bowl(cx, cy, scale=1.0, steam=True):
    """A steaming ramen bowl: dark shell, broth, noodles, toppings."""
    rx, ry = int(118 * scale), int(52 * scale)
    ellipse(cx, cy + int(16 * scale), rx + 8, ry + 8, INK)
    polygon([(cx - rx, cy), (cx + rx, cy),
             (cx + int(rx * 0.55), cy + int(78 * scale)),
             (cx - int(rx * 0.55), cy + int(78 * scale))], (36, 72, 140))
    rect(cx - int(rx * 0.55), cy + int(78 * scale),
         cx + int(rx * 0.55), cy + int(92 * scale), INK)
    ellipse(cx, cy, rx, ry, CREAM)
    ellipse(cx, cy, rx - int(14 * scale), ry - int(10 * scale), BROTH)
    for dx in (-52, -18, 18, 52):  # noodle swirls
        ellipse(cx + int(dx * scale), cy + int(4 * scale),
                int(30 * scale), int(13 * scale), NOODLE)
    circle(cx - int(58 * scale), cy - int(8 * scale), int(24 * scale), CREAM)
    circle(cx - int(58 * scale), cy - int(8 * scale), int(13 * scale), (255, 170, 40))
    circle(cx + int(62 * scale), cy - int(10 * scale), int(22 * scale), (255, 240, 240))
    circle(cx + int(62 * scale), cy - int(10 * scale), int(12 * scale), (244, 120, 150))
    for dx, dy in ((-8, -18), (26, -6), (-30, 14), (44, 16)):
        circle(cx + int(dx * scale), cy + int(dy * scale), int(8 * scale), GREEN)
    if steam:
        for dx, ph in ((-52, 0.0), (0, 2.1), (52, 4.2)):
            wave(cx + int(dx * scale), cy - int(150 * scale),
                 cy - int(38 * scale), 17, int(11 * scale),
                 (255, 248, 232), phase=ph)


def arm(p0, p1, p2, p3, width=62):
    pts = bezier(p0, p1, p2, p3)
    stroke(pts, width + 16, INK)
    stroke(pts, width, CORAL)
    for i in range(14, len(pts) - 8, 13):  # pale suckers
        x, y = pts[i]
        circle(int(x), int(y + width * 0.16), 8, (255, 196, 170))
    return pts[-1]


def octopus():
    # eight arms first (behind the head), each ending in a job
    arm((360, 560), (180, 540), (110, 450), (128, 340))          # ladle
    arm((340, 470), (190, 400), (200, 290), (272, 216))          # chopsticks
    arm((350, 640), (200, 700), (140, 680), (158, 628))          # held bowl
    arm((400, 720), (300, 800), (250, 820), (196, 818))          # slide bowl
    arm((664, 470), (830, 400), (830, 290), (756, 216))          # shaker
    arm((680, 560), (840, 530), (900, 450), (874, 352))          # egg
    arm((674, 640), (830, 680), (890, 640), (864, 572))          # nori
    arm((624, 720), (730, 800), (790, 820), (838, 814))          # bell

    # head: big coral dome with dark outline and a modest pale belly
    ellipse(512, 500, 252, 258, INK)
    ellipse(512, 496, 238, 244, CORAL)
    ellipse(512, 672, 126, 76, (255, 168, 138))
    for dx, dy, r in ((-150, 350, 20), (160, 380, 16), (-96, 300, 13)):
        circle(512 + dx, dy, r, CORAL_D)  # spots

    # chef headband: white band, red disc, fluttering tails
    polygon([(282, 330), (742, 330), (726, 238), (298, 238)], INK)
    polygon([(292, 322), (732, 322), (718, 248), (306, 248)], CREAM)
    circle(512, 284, 42, RED)
    polygon([(296, 302), (228, 340), (248, 396), (302, 350)], CREAM)
    polygon([(728, 302), (796, 340), (776, 396), (722, 350)], CREAM)

    # focused face: brows down, eyes on the work, set mouth, blush
    line(356, 402, 472, 438, 22, INK)
    line(668, 402, 552, 438, 22, INK)
    for cx in (424, 600):
        ellipse(cx, 478, 52, 58, INK)
        ellipse(cx, 478, 44, 50, (255, 255, 255))
        circle(cx, 492, 24, INK)
        circle(cx - 8, 482, 8, (255, 255, 255))
    ellipse(512, 600, 46, 30, INK)  # open, determined mouth
    ellipse(512, 592, 46, 24, (150, 40, 44))
    ellipse(512, 612, 28, 13, (255, 130, 140))  # tongue
    polygon([(484, 580), (504, 580), (494, 606)], (255, 255, 255))  # fang
    ellipse(348, 556, 40, 24, (255, 140, 130))
    ellipse(676, 556, 40, 24, (255, 140, 130))


def props():
    # ladle over a broth pot (top-left arm)
    line(128, 340, 96, 252, 14, WOOD_D)
    ellipse(92, 244, 44, 30, INK)
    ellipse(92, 238, 36, 23, BROTH)
    polygon([(40, 452), (236, 452), (214, 572), (64, 572)], INK)
    polygon([(50, 458), (226, 458), (206, 562), (72, 562)], (70, 76, 92))
    ellipse(138, 458, 88, 26, BROTH)
    wave(104, 356, 428, 12, 12, (255, 248, 232))
    wave(176, 356, 428, 12, 12, (255, 248, 232), phase=2.4)
    # chopsticks lifting a curtain of noodles, clear of the headband
    line(272, 216, 348, 122, 13, WOOD_D)
    line(290, 232, 378, 146, 13, WOOD_D)
    for i, dx in enumerate(range(-34, 42, 14)):
        wave(306 + dx, 196, 356, 9, 9, NOODLE, phase=i * 1.3)
    # bowl held mid-air (left) and seasoning shaker (right)
    bowl(158, 616, 0.72)
    polygon([(722, 160), (792, 160), (780, 244), (734, 244)], INK)
    polygon([(730, 168), (784, 168), (774, 236), (740, 236)], (220, 60, 50))
    rect(726, 142, 788, 164, (240, 240, 240))
    for dx, dy in ((-30, 284), (0, 314), (34, 288), (-14, 348), (22, 354)):
        circle(756 + dx, dy, 7, GREEN)  # falling seasoning
    # cracked egg (right arm)
    ellipse(874, 324, 46, 56, INK)
    ellipse(874, 324, 38, 48, (255, 252, 244))
    circle(874, 338, 20, (255, 170, 40))
    # nori sheet (right arm)
    polygon([(806, 486), (922, 516), (902, 628), (788, 596)], INK)
    polygon([(814, 498), (910, 524), (894, 616), (798, 588)], (30, 96, 58))


def counter():
    rect(0, 812, W, H, WOOD)
    rect(0, 812, W, 842, WOOD_D)
    for x in range(60, W, 128):  # plank seams
        rect(x, 842, x + 6, H, WOOD_D)
    # three served bowls steaming on the counter
    bowl(238, 884, 0.94)
    bowl(512, 900, 1.04)
    bowl(768, 884, 0.94)
    # motion lines behind the bowl being slid in from the left
    for dy in (-34, 0, 34):
        line(58, 884 + dy, 128, 884 + dy, 10, CREAM)
    # service bell under the bottom-right arm tip
    ellipse(884, 846, 58, 16, INK)
    polygon([(838, 846), (930, 846), (912, 792), (856, 792)], INK)
    polygon([(848, 842), (920, 842), (906, 800), (862, 800)], GOLD)
    circle(884, 786, 13, INK)
    for dx, dy in ((-74, -44), (74, -44), (0, -76)):  # ring sparkles
        line(884 + dx, 800 + dy, 884 + dx * 1.25, 800 + dy * 1.25, 9, GOLD)
    # order tickets pinned low on the counter front, clear of bowls
    for x in (110, 480, 850):
        rect(x, 946, x + 64, 1006, CREAM)
        rect(x + 10, 960, x + 54, 968, INK)
        rect(x + 10, 980, x + 44, 988, (150, 150, 150))


def render():
    background()
    octopus()
    props()
    counter()


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += BUF[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def write_entry(data: bytes) -> str:
    """Write /output/entry.png, falling back beside this file locally."""
    for target in ("/output/entry.png",
                   os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "output", "entry.png")):
        try:
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "wb") as fh:
                fh.write(data)
            return target
        except OSError:
            continue
    raise OSError("could not write entry.png anywhere")


def main() -> None:
    render()
    data = png_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert len(data) <= 1_048_576, "over the 1 MiB gate"
    path = write_entry(data)
    print(f"wrote {path} ({W}x{H}, {len(data)} bytes)")


if __name__ == "__main__":
    main()
