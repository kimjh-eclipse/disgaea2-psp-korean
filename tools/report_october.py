"""Shared assertions for the 2026-10-26 base/DLC screenshot reports."""
import krtext
from textio import parse


def verify_start(members):
    skill = members['char.dat']
    pos = 16 + 174 * 112 + 2
    title = krtext.encode('마조리！')
    assert skill[pos:pos + 23] == title + bytes(23 - len(title)), 'Marjoly title/residual Japanese'
    description = members['magic.dat'][8 + 0x32:8 + 0x32 + 50].split(b'\0')[0]
    assert description == krtext.encode('거짓말과　여자애에　약한　다혈질　열혈남．'), 'Adell description'
    script = members['script00.dat']
    _, pointers = parse(script)
    pos = pointers[0x316]
    assert script[pos:script.index(0, pos)] == krtext.encode(
        '%s에게는 웨폰 마스터리가 없습니다'), 'Weapon Mastery particle/parentheses'
    pos = pointers[0x388]
    assert script[pos:script.index(0, pos)] == krtext.encode(
        '%s에게는 치료가 필요 없습니다'), 'Hospital particle/parentheses'
    import recdat
    for index, field, _width, text in recdat.items('HABIT.dat', members['HABIT.dat']):
        if field == 0x15:
            assert len(text) % 2 == 0 and all(x >= 0x80 for x in text[::2]), \
                f'Item description contains a half-width character: {index}'
    pos = 8 + 66 * 120 + 0x15
    text = members['HABIT.dat'][pos:pos + 57].split(b'\0')[0]
    assert text == krtext.encode('무기・검：　목숨을　거두어　드리겠소！'), 'Sesshomaru description'


def verify_record_parameters(name, original, current):
    import recdat
    assert len(original) == len(current), name
    hdr, stride, fields = recdat.spec(name)
    allowed = bytearray(len(original))
    for i in range(recdat.count(original)):
        for off, _width in fields:
            pos = hdr + i * stride + off
            cap = recdat.capacity(name, original, i, off)
            end = min(pos + cap + 1, len(original))
            allowed[pos:end] = b'\1' * (end - pos)
    assert all(a == b or allowed[i] for i, (a, b) in enumerate(zip(original, current))), \
        f'{name}: gameplay parameters changed'
