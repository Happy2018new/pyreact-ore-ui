# -*- coding: utf-8 -*-
"""Minimal pure-Python 2.7 stdlib RGBA8 PNG decoder & pixel-diff utilities (no Pillow needed).

Used by:
  - `tools/verify_trajectory_v2.py` (Blind Spot 1: 186 official intermediate ROI PNGs +
    full-screen complement anti-side-effect mask gate)
  - `tools/verify_control_fsm.py` (Blind Spot 3: official Chromium hover/pressed ROI oracle)
"""

from __future__ import unicode_literals

import struct
import zlib


def _paeth(a, b, c):
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def decode_png_rgba(path):
    """Decode any non-interlaced 8-bit Grayscale/GA/RGB/RGBA PNG -> `(width, height, rgba_bytes)`."""
    with open(path, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("Not a PNG file: %r" % (path,))
    pos = 8
    width = height = bit_depth = color_type = 0
    idat_parts = []
    palette = None
    trns = None
    n = len(data)
    while pos + 8 <= n:
        length, ctype = struct.unpack(">I4s", data[pos:pos + 8])
        pos += 8
        chunk = data[pos:pos + length]
        pos += length + 4  # skip CRC
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, comp, filt, interlace = struct.unpack(">IIBBBBB", chunk)
            if bit_depth != 8 or interlace != 0:
                raise ValueError("Unsupported PNG format (depth=%d, interlace=%d): %r" % (bit_depth, interlace, path))
        elif ctype == b"PLTE":
            palette = chunk
        elif ctype == b"tRNS":
            trns = chunk
        elif ctype == b"IDAT":
            idat_parts.append(chunk)
        elif ctype == b"IEND":
            break

    raw = zlib.decompress(b"".join(idat_parts))
    bpp_map = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    if color_type not in bpp_map:
        raise ValueError("Unsupported PNG color_type=%d: %r" % (color_type, path))
    bpp = bpp_map[color_type]
    stride = width * bpp

    # Unfilter scanlines using bytearray for speed in Py2.7
    raw_ba = bytearray(raw)
    out = bytearray(width * height * 4)
    prev_row = bytearray(stride)
    cur_row = bytearray(stride)
    in_pos = 0
    for y in range(height):
        ftype = raw_ba[in_pos]
        in_pos += 1
        row_slice = raw_ba[in_pos:in_pos + stride]
        in_pos += stride
        if ftype == 0:
            cur_row[:] = row_slice
        elif ftype == 1:
            for i in range(stride):
                left = cur_row[i - bpp] if i >= bpp else 0
                cur_row[i] = (row_slice[i] + left) & 0xFF
        elif ftype == 2:
            for i in range(stride):
                cur_row[i] = (row_slice[i] + prev_row[i]) & 0xFF
        elif ftype == 3:
            for i in range(stride):
                left = cur_row[i - bpp] if i >= bpp else 0
                cur_row[i] = (row_slice[i] + ((left + prev_row[i]) >> 1)) & 0xFF
        elif ftype == 4:
            for i in range(stride):
                a = cur_row[i - bpp] if i >= bpp else 0
                b = prev_row[i]
                c = prev_row[i - bpp] if i >= bpp else 0
                cur_row[i] = (row_slice[i] + _paeth(a, b, c)) & 0xFF
        else:
            raise ValueError("Unknown PNG filter type %d" % ftype)

        dst_base = y * width * 4
        if color_type == 6:
            out[dst_base:dst_base + width * 4] = cur_row
        elif color_type == 2:
            si = 0
            di = dst_base
            for _ in range(width):
                out[di] = cur_row[si]
                out[di + 1] = cur_row[si + 1]
                out[di + 2] = cur_row[si + 2]
                out[di + 3] = 255
                si += 3
                di += 4
        elif color_type == 0:
            di = dst_base
            for x in range(width):
                v = cur_row[x]
                out[di] = v
                out[di + 1] = v
                out[di + 2] = v
                out[di + 3] = 255
                di += 4
        elif color_type == 4:
            si = 0
            di = dst_base
            for _ in range(width):
                v = cur_row[si]
                out[di] = v
                out[di + 1] = v
                out[di + 2] = v
                out[di + 3] = cur_row[si + 1]
                si += 2
                di += 4
        elif color_type == 3:
            di = dst_base
            for x in range(width):
                idx = cur_row[x]
                p3 = idx * 3
                out[di] = ord(palette[p3])
                out[di + 1] = ord(palette[p3 + 1])
                out[di + 2] = ord(palette[p3 + 2])
                out[di + 3] = ord(trns[idx]) if (trns is not None and idx < len(trns)) else 255
                di += 4

        prev_row, cur_row = cur_row, prev_row

    return width, height, bytes(out)


def crop_rgba(rgba, img_w, img_h, x, y, w, h):
    """Extract `[x, y, w, h]` rectangle from RGBA8 bytes."""
    x0 = max(0, min(img_w, int(x)))
    y0 = max(0, min(img_h, int(y)))
    x1 = max(x0, min(img_w, int(x + w)))
    y1 = max(y0, min(img_h, int(y + h)))
    stride = img_w * 4
    return (x1 - x0), (y1 - y0), b"".join(rgba[r * stride + x0 * 4:r * stride + x1 * 4] for r in range(y0, y1))


def compare_rgba_stats(buf_a, buf_b, thr=12):
    """Compute `(mean_abs_err, mismatch_ratio, mismatch_count, total_pixels)` over RGB channels."""
    n_bytes = min(len(buf_a), len(buf_b))
    total = n_bytes // 4
    if total <= 0:
        return 255.0, 1.0, 0, 0
    ba = bytearray(buf_a)
    bb = bytearray(buf_b)
    sum_err = 0
    mis = 0
    i = 0
    while i < total * 4:
        dr = abs(ba[i] - bb[i])
        dg = abs(ba[i + 1] - bb[i + 1])
        db = abs(ba[i + 2] - bb[i + 2])
        sum_err += dr + dg + db
        if dr > thr or dg > thr or db > thr:
            mis += 1
        i += 4
    return (
        round(float(sum_err) / float(total * 3), 3),
        round(float(mis) / float(total), 5),
        mis,
        total,
    )


def find_complement_clusters(diff_mask_ba, width, height, allowed_mask_ba=None, allowed_rects=None, min_area=16):
    """Find 8-connected components with area >= `min_area` where `diff_mask_ba[i]==1` OUTSIDE allowed mask/rects.

    Returns list of `{"area": int, "bbox": [x, y, w, h]}` sorted by descending area.
    """
    n = width * height
    bad = bytearray(n)
    if allowed_mask_ba is not None:
        for i in range(n):
            if diff_mask_ba[i] and not allowed_mask_ba[i]:
                bad[i] = 1
    else:
        for i in range(n):
            if diff_mask_ba[i]:
                bad[i] = 1

    if allowed_rects:
        for rx, ry, rw, rh in allowed_rects:
            x0 = max(0, int(rx))
            y0 = max(0, int(ry))
            x1 = min(width, int(rx + rw))
            y1 = min(height, int(ry + rh))
            for yy in range(y0, y1):
                base = yy * width
                for xx in range(x0, x1):
                    bad[base + xx] = 0

    clusters = []
    visited = bytearray(n)
    for y in range(height):
        row_off = y * width
        for x in range(width):
            idx = row_off + x
            if not bad[idx] or visited[idx]:
                continue
            visited[idx] = 1
            stack = [(x, y)]
            area = 0
            min_x = max_x = x
            min_y = max_y = y
            while stack:
                cx, cy = stack.pop()
                area += 1
                if cx < min_x:
                    min_x = cx
                if cx > max_x:
                    max_x = cx
                if cy < min_y:
                    min_y = cy
                if cy > max_y:
                    max_y = cy
                for dy in (-1, 0, 1):
                    ny = cy + dy
                    if ny < 0 or ny >= height:
                        continue
                    nrow = ny * width
                    for dx in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx = cx + dx
                        if nx < 0 or nx >= width:
                            continue
                        nidx = nrow + nx
                        if bad[nidx] and not visited[nidx]:
                            visited[nidx] = 1
                            stack.append((nx, ny))
            if area >= int(min_area):
                clusters.append({
                    "area": area,
                    "bbox": [min_x, min_y, max_x - min_x + 1, max_y - min_y + 1],
                })
    clusters.sort(key=lambda c: -c["area"])
    return clusters


def _png_chunk(ctype, payload):
    crc = zlib.crc32(ctype)
    crc = zlib.crc32(payload, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", crc)


def encode_png_rgba(path, width, height, rgba_bytes):
    """Encode RGBA8 raw bytes as an uncompressed-filter-0 PNG file (pure Python 2.7 stdlib)."""
    w = int(width)
    h = int(height)
    stride = w * 4
    if len(rgba_bytes) != stride * h:
        raise ValueError("RGBA buffer size mismatch: got %d expected %d" % (len(rgba_bytes), stride * h))
    raw_rows = []
    for y in range(h):
        raw_rows.append(b"\x00" + rgba_bytes[y * stride:(y + 1) * stride])
    idat = zlib.compress(b"".join(raw_rows), 6)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def encode_png_gray(path, width, height, gray_bytes):
    """Encode 8-bit grayscale (L-mode) raw bytes as a PNG file (pure Python 2.7 stdlib)."""
    w = int(width)
    h = int(height)
    if len(gray_bytes) != w * h:
        raise ValueError("Gray buffer size mismatch: got %d expected %d" % (len(gray_bytes), w * h))
    raw_rows = []
    for y in range(h):
        raw_rows.append(b"\x00" + gray_bytes[y * w:(y + 1) * w])
    idat = zlib.compress(b"".join(raw_rows), 6)
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + _png_chunk(b"IHDR", ihdr) + _png_chunk(b"IDAT", idat) + _png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)

