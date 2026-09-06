"""Inventory ANMPACK SH sheets and render grayscale subtitle candidates."""
from pathlib import Path
import argparse
import hashlib
import json
import struct

import numpy as np
from PIL import Image, ImageDraw

import scriptpack
from nislzs import decompress
from txp import unswizzle

ROOT = Path(__file__).resolve().parents[1]


def resources(data):
    count = struct.unpack_from('<I', data)[0]
    if not 0 < count < 1000:
        return
    pos = 16
    for ri in range(count):
        size = struct.unpack_from('<I', data, pos)[0]
        if size < 64 or pos + size > len(data):
            raise ValueError((ri, pos, size, len(data)))
        yield ri, pos, data[pos:pos + size]
        pos += size


def sheets(resource):
    # Offsets are relative to the SIZE word, not to the eight-u16 header.
    # Sheet descriptors are IHHBBBB (pixels, width, height, bpp, tiles, mip).
    # The old anm.py reader used BBBBIHH and base+offset; that silently lost
    # the last sheet and mistook sheet dimensions for external palettes.
    header = struct.unpack_from('<8H', resource, 8)
    offsets = struct.unpack_from('<9I', resource, 24)
    for si in range(header[3]):
        px, w, h, bpp, tw, th, sw = struct.unpack_from('<IHHBBBB', resource, offsets[4] + si * 12)
        if not (w and h and w <= 1024 and h <= 1024 and bpp in (4, 8)):
            raise ValueError(('sheet', si, px, w, h, bpp))
        size = w * h * bpp // 8
        assert px + size <= len(resource)
        raw = resource[px:px + size]
        if sw:
            raw = unswizzle(raw, w * bpp // 8, h)
        idx = np.frombuffer(raw, dtype=np.uint8)
        if bpp == 4:
            idx = np.stack((idx & 15, idx >> 4), axis=1).reshape(-1)
        for pi in range(header[2]):
            po, count = struct.unpack_from('<II', resource, offsets[3] + pi * 8)
            assert 0 < count <= 256 and po + count * 4 <= len(resource)
            pal = np.frombuffer(resource[po:po + count * 4], dtype=np.uint8).reshape(count, 4)
            yield si, pi, Image.fromarray(pal[idx].reshape(h, w, 4)), {
                'external': False, 'pixel_offset': px, 'palette_offset': po,
                'width': w, 'height': h, 'bpp': bpp, 'swizzled': bool(sw),
            }


def main(ending_range=False):
    out = ROOT / ('work/ending_color_audit' if ending_range else 'work/ending_audit')
    out.mkdir(exist_ok=True)
    with (ROOT / 'build_jp/D2_JP_KR.iso').open('rb') as f:
        f.seek(282896 * 2048)
        entries = scriptpack.unpack(f.read(68324111))
    rows, candidates, seen, errors = [], [], set(), []
    for entry in entries:
        if ending_range and not entry['name'].startswith(('anm83', 'anm84')):
            continue
        data = entry['data']
        if entry['name'].endswith('.lzs'):
            data = decompress(data)
        try:
            for ri, pos, res in resources(data):
                for si, pi, im, meta in sheets(res):
                    a = np.asarray(im)
                    mask = a[:, :, 3] > 16
                    rgb = a[:, :, :3].astype(int)
                    gray = float(((rgb.max(2) - rgb.min(2) < 35) & mask).sum() / max(1, mask.sum()))
                    row = dict(member=entry['name'], resource=ri, offset=pos, sheet=si,
                               palette=pi, gray=gray, **meta)
                    rows.append(row)
                    if not mask.any() or (not ending_range and gray < .85):
                        continue
                    if ending_range:
                        # Color variants of a character share identical indices.
                        px = meta['pixel_offset']
                        size = meta['width'] * meta['height'] * meta['bpp'] // 8
                        key = (meta['width'], meta['height'], hashlib.sha256(res[px:px + size]).hexdigest())
                    else:
                        key = hashlib.sha256(im.tobytes()).hexdigest()
                    if key in seen:
                        continue
                    seen.add(key)
                    fn = f'{entry["name"]}_r{ri:02}_s{si:02}_p{pi:02}.png'
                    im.save(out / fn)
                    row['image'] = fn
                    candidates.append((fn, im))
        except Exception as e:
            errors.append((entry['name'], str(e)))
    for page in range((len(candidates) + 19) // 20):
        canvas = Image.new('RGBA', (1200, 1500), (40, 40, 40, 255))
        draw = ImageDraw.Draw(canvas)
        for i, (fn, im) in enumerate(candidates[page * 20:page * 20 + 20]):
            im = im.copy()
            im.thumbnail((290, 270))
            x, y = i % 4 * 300, i // 4 * 300
            canvas.alpha_composite(im, (x, y))
            draw.text((x, y + 275), fn, fill='white')
        canvas.save(out / f'contact_{page:02}.png')
    (out / 'inventory.json').write_text(json.dumps(dict(sheets=rows, errors=errors), indent=2), encoding='utf-8')
    print(f'{len(rows)} sheets; {len(candidates)} unique image candidates; {len(errors)} errors')
    print(errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--ending-range', action='store_true', help='Inspect all colors in anm83*/84*, not only grayscale')
    main(parser.parse_args().ending_range)
