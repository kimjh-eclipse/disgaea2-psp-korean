"""Compile Korean ending font textures into the canonical ISO, with guards.

Only selected image pixel ranges are replaced. Palettes, UV rectangles,
animation instructions, member sizes, offsets and all unrelated data remain
byte-identical. Duplicate power-text assets are all included explicitly.
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import os
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import scriptpack
from audit_ending_assets import resources, sheets
from ending_narration import translations
from txp import swizzle, unswizzle

ROOT = Path(__file__).resolve().parents[1]
LBA, PACK_SIZE = 282896, 68324111
FONT = r'C:\Windows\Fonts\malgunbd.ttf'
TARGETS = [('anm8407.dat', 6, 'power'), ('anm8309.dat', 6, 'power'),
           ('anm8431.dat', 6, 'power'), ('anm8310.dat', 2, 'letter'),
           ('anm8448.dat', 5, 'fin'), ('anm8310.dat', 0, 'news_names'),
           ('anm8436.dat', 0, 'news_clear')]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_pack(path):
    with path.open('rb') as f:
        f.seek(LBA * 2048)
        data = f.read(PACK_SIZE)
    assert len(data) == PACK_SIZE
    return data


def render_cell(text, width, height, outline=True):
    scale = 4
    fs = 24 if height == 24 else 56
    font = ImageFont.truetype(FONT, fs * scale)
    stroke = scale if outline else 0
    box = font.getbbox(text, stroke_width=stroke)
    w, h = box[2] - box[0], box[3] - box[1]
    glyph = Image.new('RGBA', (w + 2 * scale, h + 2 * scale))
    draw = ImageDraw.Draw(glyph)
    draw.text((scale - box[0], scale - box[1]), text, font=font,
              fill='white', stroke_width=stroke, stroke_fill='black')
    # Fit within the original per-line UV rectangle with one-pixel gutters.
    ratio = min((width - 2) * scale / glyph.width,
                (height - 2) * scale / glyph.height, 1.0)
    gw, gh = max(1, round(glyph.width * ratio / scale)), max(1, round(glyph.height * ratio / scale))
    glyph = glyph.resize((gw, gh), Image.Resampling.LANCZOS)
    cell = Image.new('RGBA', (width, height))
    cell.alpha_composite(glyph, ((width - gw) // 2, (height - gh) // 2))
    return cell


def quantize(image, palette):
    rgba = np.asarray(image, dtype=np.float32) / 255
    pal = np.asarray(palette, dtype=np.float32) / 255
    # Premultiplied color prevents transparent black being mistaken for an
    # opaque outline and preserves the original black/white alpha ramps.
    rgba = np.concatenate((rgba[:, :, :3] * rgba[:, :, 3:], rgba[:, :, 3:]), axis=2)
    pal = np.concatenate((pal[:, :3] * pal[:, 3:], pal[:, 3:]), axis=1)
    distance = ((rgba[:, :, None, :] - pal[None, None, :, :]) ** 2).sum(3)
    return distance.argmin(2).astype(np.uint8)


def news_replacements(resource, kind):
    """Replace lettering in the existing broadcast plaques, not their geometry.

    The 640-wide sheet is LINEAR (descriptor byte 11 == 0); tile dimensions
    are not a swizzle flag. Other selected sheets are PSP swizzled.
    Only touched rectangles are quantized; every other index stays identical.
    """
    trans = translations().NEWS
    for si, pi, original_image, meta in sheets(resource):
        if (si, pi) not in ([(1, 1)] if kind == 'news_names' else [(1, 1), (2, 2)]):
            continue
        assert meta['bpp'] == 8
        im = original_image.copy()
        rects, lines = [], []
        def label(rect, text, background, face, fontsize, stroke=0):
            x0, y0, x1, y1 = rect
            clipped = (max(0, x0), max(0, y0), min(im.width, x1), min(im.height, y1))
            rects.append(clipped)
            lines.append(text)
            # Supersample only the small text rectangle, then palette-compile.
            cell = Image.new('RGBA', ((x1-x0)*4, (y1-y0)*4), background)
            draw = ImageDraw.Draw(cell)
            font = ImageFont.truetype(FONT, fontsize*4)
            box = font.getbbox(text, stroke_width=stroke*4)
            height = box[3]-box[1]
            draw.text((stroke*4-box[0], (cell.height-height)//2-box[1]), text,
                      font=font, fill=face, stroke_width=stroke*4, stroke_fill='black')
            cell = cell.resize((x1-x0,y1-y0), Image.Resampling.LANCZOS)
            im.paste(cell.crop((clipped[0]-x0,clipped[1]-y0,clipped[2]-x0,clipped[3]-y0)), clipped)
        if si == 1:
            white = Counter(map(tuple, np.asarray(original_image.crop((0,80,95,99))).reshape(-1,4))).most_common(1)[0][0]
            face = (113, 118, 109, 255)
            if kind == 'news_names':
                label((56, 10, 119, 29), trans['ウサギ'], white, face, 16)
            label((502, 10, 604, 29), trans['プレネール'], white, face, 16)
            label((0, 80, 95, 99), trans['プレネール'], white, face, 16)
        else:
            label((39, 2, 125, 20), trans['ニュース速報'], original_image.getpixel((128, 15)), 'white', 13, 1)
            label((59, 24, 274, 47), trans['裏マップ完全制覇！！'], original_image.getpixel((40, 34)), 'white', 19, 1)
        po = meta['palette_offset']
        palette = [tuple(resource[po+i*4:po+i*4+4]) for i in range(256)]
        px = meta['pixel_offset']
        raw = resource[px:px+meta['width']*meta['height']]
        linear = unswizzle(raw, meta['width'], meta['height']) if meta['swizzled'] else raw
        idx = np.frombuffer(linear,dtype=np.uint8).reshape(meta['height'],meta['width']).copy()
        for x0,y0,x1,y1 in rects:
            idx[y0:y1,x0:x1] = quantize(im.crop((x0,y0,x1,y1)), palette)
        encoded = swizzle(idx.tobytes(), meta['width'], meta['height']) if meta['swizzled'] else idx.tobytes()
        yield si, meta, encoded, Image.fromarray(np.asarray(palette,dtype=np.uint8)[idx]), lines


def replacements(resource, kind):
    if kind.startswith('news_'):
        return list(news_replacements(resource, kind))
    trans = translations()
    images = []
    for si, pi, original_image, meta in sheets(resource):
        assert pi == 0 and meta['bpp'] == 4
        im = Image.new('RGBA', original_image.size)
        if kind == 'power':
            lines = [ko for jp, ko in trans.POWER]
        elif kind == 'letter':
            lines = [ko for jp, ko in trans.LETTER][si * 10:(si + 1) * 10]
        else:
            lines = ['종막']
        if kind == 'fin':
            im.alpha_composite(render_cell('종', 72, 64, False), (0, 0))
            im.alpha_composite(render_cell('막', 64, 64, False), (72, 0))
        else:
            for row, text in enumerate(lines):
                if kind == 'letter' and si == 1 and row == 7:
                    # Signature and postscript are separately animated UVs.
                    im.alpha_composite(render_cell('하나코', 248, 24), (0, row * 24))
                    im.alpha_composite(render_cell('추신', 264, 24), (248, row * 24))
                else:
                    im.alpha_composite(render_cell(text, 512, 24), (0, row * 24))
        po = meta['palette_offset']
        palette = [tuple(resource[po + i * 4:po + i * 4 + 4]) for i in range(16)]
        idx = quantize(im, palette)
        packed = (idx[:, 0::2] | (idx[:, 1::2] << 4)).tobytes()
        raw = swizzle(packed, meta['width'] // 2, meta['height']) if meta['swizzled'] else packed
        decoded = Image.fromarray(np.asarray(palette, dtype=np.uint8)[idx])
        images.append((si, meta, raw, decoded, lines))
    return images


def build(make_iso=False, verify_only=False):
    source = ROOT.parent / 'Makai Senki Disgaea 2 Portable (Japan) (PSP) (PSN).iso'
    target = Path(os.environ.get('D2_ISO_DST', str(ROOT / 'build_jp/D2_JP_KR.iso')))
    original = {e['name']: e for e in scriptpack.unpack(read_pack(source))}
    before = read_pack(target)
    actual = {e['name']: e for e in scriptpack.unpack(before)}
    result = bytearray(before)
    out = ROOT / 'build_jp/endings'
    out.mkdir(exist_ok=True)
    report = []
    changed_ranges = []
    for name, ri, kind in TARGETS:
        src, dst = original[name], actual[name]
        assert src['size'] == dst['size'] and src['off'] == dst['off']
        _, ro, resource = list(resources(src['data']))[ri]
        for si, meta, raw, preview, lines in replacements(resource, kind):
            at = dst['off'] + ro + meta['pixel_offset']
            old = before[at:at + len(raw)]
            original_pixels = resource[meta['pixel_offset']:meta['pixel_offset'] + len(raw)]
            if old not in (original_pixels, raw):
                raise ValueError(f'Unknown ending pixels: {name}/{ri}/{si}')
            if verify_only and old != raw:
                raise ValueError(f'Ending patch absent: {name}/{ri}/{si}')
            result[at:at + len(raw)] = raw
            changed_ranges.append((at, at + len(raw)))
            preview.save(out / f'{name}_r{ri}_s{si}_ko.png')
            report.append(dict(member=name, resource=ri, sheet=si, kind=kind,
                               resource_offset=ro, pixel_offset=meta['pixel_offset'],
                               original_sha256=sha(original_pixels), korean_sha256=sha(raw),
                               lines=lines))
    assert len(result) == len(before)
    # Verify the entire complement, not just the changed member lengths.
    cursor = 0
    for lo, hi in sorted(changed_ranges):
        assert result[cursor:lo] == before[cursor:lo]
        cursor = hi
    assert result[cursor:] == before[cursor:]
    if make_iso:
        with target.open('r+b') as f:
            for lo, hi in changed_ranges:
                f.seek(LBA * 2048 + lo)
                f.write(result[lo:hi])
        assert read_pack(target) == result, 'ISO ending readback mismatch'
    (out / 'manifest.json').write_text(json.dumps(dict(
        targets=report, unchanged_outside_pixel_ranges=True,
        animation_uv_palettes_preserved=True, runtime_verified=False),
        ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Endings: {len(set(t[0] for t in TARGETS))} members, {len(TARGETS)} resources, {len(report)} sheets; animations/palettes/other bytes preserved.')
    print('ISO updated and read back.' if make_iso else 'ISO verified.' if verify_only else 'Preview compiled; ISO not changed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--iso', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    build(args.iso, args.verify)
