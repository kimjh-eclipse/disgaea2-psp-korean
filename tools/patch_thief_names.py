"""Translate the 78 THIEF labels without touching seven parameter bytes.

ELF 088BA984..088BA9F8: fifth row selects a 28-byte record from 08CE50A0.
088BA828..088BA87C uses the same name in the header, with type at +0x15.
The original extracted jp/vm/THIEF.dat was mislabelled (humanaction data).
Locate the actual array by its unique header/first-name and validate every row.
"""
import struct
import sys
from pathlib import Path

import krtext

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work'))
from tr_thief_names import NAMES


def patch(original, current):
    assert len(original) == len(current)
    assert len(NAMES) == 78
    anchor = struct.pack('<II', 78, 78) + '夢'.encode('cp932') + bytes(19)
    start = original.find(anchor)
    assert start >= 0 and original.find(anchor, start + 1) < 0, 'THIEF array anchor'
    out = bytearray(current)
    for i, (jp, ko) in enumerate(NAMES):
        pos = start + 8 + i * 28
        src = original[pos:pos + 28]
        assert src[:21].split(b'\0')[0] == jp.encode('cp932'), (i, jp)
        assert current[pos + 21:pos + 28] == src[21:], f'THIEF parameters changed: {i}'
        # The same name is used by the fixed-cell row and formatted header.
        new = krtext.encode(ko.replace(' ', '　'))
        assert len(new) <= 20 and not krtext.validate(ko.replace(' ', '　')), (i, ko)
        out[pos:pos + 21] = new + bytes(21 - len(new))
    return bytes(out)
