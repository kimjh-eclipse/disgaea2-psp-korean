"""Translate 8 council titles and 18 pirate records without changing parameters.

Do not rely on the old jp/vm extraction's member names/offsets. Validate the
actual original VM strings at each field and preserve everything outside them.
Names feed the existing captain/member suffix; no suffix or gameplay changes.
"""
import struct
import sys
from pathlib import Path
import krtext

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work'))
from tr_itemworld import STATS, PIRATES


def fields():
    for i, stat in enumerate(STATS):
        yield 0x27ABB6 + i * 92, stat + '成長値を上げたい', stat + '성장치　상승'
    for i, (jp, ko) in enumerate(PIRATES):
        yield 0x28FF88 + i * 122, jp, ko


def patch(original, current):
    assert len(original) == len(current), 'VM size changed'
    assert original[0x28FF80:0x28FF88] == struct.pack('<II', 18, 18), 'Pirate count'
    out = bytearray(current)
    for pos, jp, ko in fields():
        before = jp.encode('cp932') + b'\0'
        assert original[pos:pos + len(before)] == before, (hex(pos), jp)
        encoded = krtext.encode(ko)
        assert not krtext.validate(ko) and len(encoded) < len(before), ko
        out[pos:pos + len(before)] = encoded + bytes(len(before) - len(encoded))
    return bytes(out)


def verify(original, current):
    assert patch(original, current) == current, 'Item World translation missing'
    # Verify full pirate record parameters, not just total container length.
    for i, (jp, _ko) in enumerate(PIRATES):
        p = 0x28FF88 + i * 122
        tail = p + len(jp.encode('cp932')) + 1
        assert current[tail:p + 122] == original[tail:p + 122], f'Pirate parameters: {i}'
