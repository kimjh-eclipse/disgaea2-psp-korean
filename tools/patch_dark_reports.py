"""Guarded permanent fixes for Dark Sun forecasts, assembly and Ascend."""
from pathlib import Path
import struct
import sys
import krtext

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'work'))
from tr_darksun import LABELS

BASE = 0x2800D8
STRIDE = 40
TITLE_POS = 0x279BE6
TITLE_JP = '魔チェンジターンを増やす'
TITLE_KO = '마체인지　턴　늘리기'
ASCEND_POS = 0x17040C
ASCEND_JP = '天に昇る'
ASCEND_KO = '승천하기'


def fields():
    source = TITLE_JP.encode('cp932') + b'\0'
    yield TITLE_POS, TITLE_JP, TITLE_KO, len(source)
    for i, (jp, ko) in enumerate(LABELS):
        yield BASE + i * STRIDE, jp, ko, 32


def patch_vm(original, current):
    assert len(original) == len(current), 'VM size'
    assert len(LABELS) == 59
    assert original[BASE - 8:BASE] == struct.pack('<II', 59, 59), 'Dark Sun count'
    out = bytearray(current)
    for pos, jp, ko, width in fields():
        before = jp.encode('cp932') + b'\0'
        assert original[pos:pos + len(before)] == before, (hex(pos), jp)
        after = krtext.encode(ko)
        assert not krtext.validate(ko) and len(after) < width, ko
        out[pos:pos + width] = after + bytes(width - len(after))
    return bytes(out)


def verify_vm(original, current):
    assert patch_vm(original, current) == current, 'Dark Sun / assembly labels'
    for i in range(len(LABELS)):
        pos = BASE + i * STRIDE + 32
        assert current[pos:pos + 8] == original[pos:pos + 8], f'Dark Sun parameters: {i}'


def patch_ascend(blob, verify_only=False):
    before = ASCEND_JP.encode('cp932') + b'\0'
    after = krtext.encode(ASCEND_KO) + b'\0'
    assert len(before) == len(after) and blob[:4] == b'\x7fELF', 'Ascend field/ELF'
    actual = blob[ASCEND_POS:ASCEND_POS + len(before)]
    assert actual in ((after,) if verify_only else (before, after)), 'Ascend source guard'
    out = bytearray(blob)
    out[ASCEND_POS:ASCEND_POS + len(after)] = after
    return bytes(out)
