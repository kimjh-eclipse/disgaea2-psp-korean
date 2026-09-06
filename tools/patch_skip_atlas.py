# -*- coding: utf-8 -*-
"""대사 화면 우측 하단 `スキップ` 이미지 -> `스킵`.

문자열은 이미 script00에서 번역돼 있지만 실제 화면은 START의
FontB0001.txp 아틀라스에 구워진 4bpp 이미지를 사용한다.
"""
from __future__ import annotations

import hashlib
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


FONT = Path(r'C:\Windows\Fonts\malgunbd.ttf')
REGION = (76, 89, 128, 128)
SOURCE_HASH = '9a7f2748496e01576e9a980fef423255b8879af0a32e6f6021cd74b0a5bd8a80'


def _unpack_indices(raw: bytes) -> bytearray:
    out = bytearray(len(raw) * 2)
    for i, value in enumerate(raw):
        out[i * 2] = value & 0x0f
        out[i * 2 + 1] = value >> 4
    return out


def _pack_indices(indices: bytes) -> bytes:
    out = bytearray(len(indices) // 2)
    for i in range(0, len(indices), 2):
        out[i // 2] = indices[i] | (indices[i + 1] << 4)
    return bytes(out)


def patch(blob: bytes, verify_only: bool = False) -> bytes:
    width, height, colors, _zero, _cs, banks, swizzled, _mip = struct.unpack_from(
        '<8H', blob, 0)
    if (width, height, colors, banks, swizzled) != (256, 128, 16, 16, 0):
        raise ValueError('FontB0001.txp 구조 불일치')
    palette = [tuple(blob[0x10 + i * 4:0x14 + i * 4]) for i in range(16)]
    # 16 palette banks, not one: the old offset displaced writes by 1,920 pixels.
    pixel_offset = 0x10 + colors * banks * 4
    assert len(blob) == pixel_offset + width * height // 2
    indices = _unpack_indices(blob[pixel_offset:pixel_offset + width * height // 2])
    left, top, right, bottom = REGION
    source_region = bytes(indices[y * width + x]
                          for y in range(top, bottom) for x in range(left, right))

    # 빌드 반복 적용도 허용하되, 알 수 없는 아틀라스는 수정하지 않는다.
    source_ok = hashlib.sha256(source_region).hexdigest() == SOURCE_HASH
    if not source_ok:
        expected = _rendered_region(palette, indices)
        if source_region != expected:
            raise ValueError('FontB0001.txp 스킵 영역 기준 이미지 불일치')
    if verify_only:
        if source_ok:
            raise ValueError('FontB0001.txp에 일본어 스킵 이미지가 남아 있음')
        return blob

    replacement = _rendered_region(palette, indices)
    pos = 0
    for y in range(top, bottom):
        for x in range(left, right):
            indices[y * width + x] = replacement[pos]
            pos += 1
    out = bytearray(blob)
    out[pixel_offset:pixel_offset + width * height // 2] = _pack_indices(indices)
    return bytes(out)


def _rendered_region(palette, indices) -> bytes:
    left, top, right, bottom = REGION
    rw, rh = right - left, bottom - top
    scale = 4
    canvas = Image.new('RGBA', (rw * scale, rh * scale), (0, 0, 0, 0))
    # The original skip sprite combines a triangle and Japanese text. Reuse the
    # atlas's separate triangle icon; clearing only the text also clips its rim.
    button = Image.new('RGBA', (36, 30))
    button.putdata([palette[indices[y * 256 + x]]
                    for y in range(30) for x in range(40, 76)])
    button = button.resize((32 * scale, 24 * scale), Image.Resampling.LANCZOS)
    canvas.alpha_composite(button, (10 * scale, 0))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype(str(FONT), 12 * scale)
    text = '스킵'
    box = draw.textbbox((0, 0), text, font=font, stroke_width=scale)
    tw = box[2] - box[0]
    x = (rw * scale - tw) // 2 - box[0]
    # 12px 맑은 고딕의 실제 획은 y=4부터 시작한다. 외곽선 포함 14px에 맞춘다.
    y = 24 * scale - box[1]
    draw.text((x, y), text, font=font, fill=palette[15],
              stroke_width=scale, stroke_fill=palette[9])
    canvas = canvas.resize((rw, rh), Image.Resampling.LANCZOS)
    pixels = list(canvas.getdata())
    choices = (0, 9, 10, 11, 12, 13, 14, 15)
    result = bytearray()
    for px in pixels:
        best = min(choices, key=lambda i: sum((px[k] - palette[i][k]) ** 2
                                              for k in range(4)))
        result.append(best)
    return bytes(result)


if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    source = root / 'jp/start/FontB0001.txp'
    target = root / 'build_jp/FontB0001.txp'
    target.write_bytes(patch(source.read_bytes()))
    print(target)
