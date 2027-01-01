#!/usr/bin/env python3
"""アイコンを作る: favicon.svg, favicon.ico, apple-touch-icon.png, og.png。
外部ライブラリを使わず、Σ の形の多角形を自前で塗って PNG にする。図柄を変えるときは SIGMA と色を直して実行しなおす。

  python3 tools/icons.py
"""
import os
import struct
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = (0x2C, 0x5F, 0x8D)      # style.css の --accent
FG = (0xFF, 0xFF, 0xFF)
BOX = 32                     # 図柄の座標系は 32 × 32
RADIUS = 6                   # 角の丸み
SIGMA = [(8, 7), (24, 7), (24, 11.5), (21.5, 11.5), (21.5, 9.8), (12.6, 9.8), (17.6, 16),
         (12.6, 22.2), (21.5, 22.2), (21.5, 20.5), (24, 20.5), (24, 25), (8, 25), (8, 23),
         (13.8, 16), (8, 9)]


def in_polygon(x, y, pts):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        (xi, yi), (xj, yj) = pts[i], pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def in_round_rect(x, y, r):
    cx = min(max(x, r), BOX - r)
    cy = min(max(y, r), BOX - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def render(size, radius=RADIUS, scale=1.0, ss=4):
    """size × size の RGBA。scale < 1 で図柄を中央に縮める(背景は全面に塗る)。"""
    rows = []
    for py in range(size):
        row = bytearray()
        for px in range(size):
            bg = fg = 0
            for sy in range(ss):
                for sx in range(ss):
                    x = (px + (sx + 0.5) / ss) * BOX / size
                    y = (py + (sy + 0.5) / ss) * BOX / size
                    if not in_round_rect(x, y, radius):
                        continue
                    bg += 1
                    gx = (x - BOX / 2) / scale + BOX / 2
                    gy = (y - BOX / 2) / scale + BOX / 2
                    if in_polygon(gx, gy, SIGMA):
                        fg += 1
            n = ss * ss
            if bg == 0:
                row += bytes((0, 0, 0, 0))
            else:
                t = fg / bg
                row += bytes(round(BG[k] * (1 - t) + FG[k] * t) for k in range(3))
                row.append(round(255 * bg / n))
        rows.append(bytes(row))
    return rows


def png(rows):
    size = len(rows)

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    raw = b"".join(b"\x00" + r for r in rows)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def ico(sizes):
    images = [png(render(s)) for s in sizes]
    head = struct.pack("<HHH", 0, 1, len(images))
    offset = 6 + 16 * len(images)
    entries = b""
    for s, data in zip(sizes, images):
        entries += struct.pack("<BBBBHHII", s % 256, s % 256, 0, 0, 1, 32, len(data), offset)
        offset += len(data)
    return head + entries + b"".join(images)


def svg():
    d = "M" + "L".join("%g %g" % p for p in SIGMA) + "Z"
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d">'
            '<rect width="%d" height="%d" rx="%d" fill="#%02x%02x%02x"/>'
            '<path d="%s" fill="#fff"/></svg>\n' % ((BOX, BOX, BOX, BOX, RADIUS) + BG + (d,)))


def write(name, data):
    mode = "w" if isinstance(data, str) else "wb"
    with open(os.path.join(ROOT, name), mode) as f:
        f.write(data)
    print(name, len(data))


write("favicon.svg", svg())
write("favicon.ico", ico([16, 32, 48]))
write("apple-touch-icon.png", png(render(180, radius=0, scale=0.8)))   # iOS が角を丸める
write("og.png", png(render(512, radius=0, scale=0.7)))                 # SNS での共有用
