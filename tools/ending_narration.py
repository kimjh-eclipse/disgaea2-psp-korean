"""Patch size-preserving opcode-32 ending typewriter frames, never live RAM."""
from pathlib import Path
import importlib.util
import re

import krtext

ROOT = Path(__file__).resolve().parents[1]


def translations():
    spec = importlib.util.spec_from_file_location('tr_endings', ROOT / 'work/tr_endings.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fullwidth(text):
    return ''.join('　' if c == ' ' else chr(ord(c) + 0xfee0)
                   if '!' <= c <= '~' else c for c in text)


def records(data):
    for m in re.finditer(rb'\x32([\x01-\xff])', data):
        n = m.group(1)[0]
        b = data[m.end():m.end() + n]
        if len(b) != n or b[-1:] != b'\0' or b.count(b'\0') != 1:
            continue
        try:
            raw_text = b[:-1].decode('cp932')
            text = raw_text.strip('　 ')
        except UnicodeDecodeError:
            continue
        if text and any('\u3040' <= c <= '\u9fff' for c in text):
            lead = raw_text[:len(raw_text) - len(raw_text.lstrip('　 '))]
            yield m.end(), n - 1, text, lead


def patch(data):
    table = translations().NARRATION
    frames = list(records(data))
    # Two/three visible lines are re-emitted alternately. A contiguous-run
    # algorithm would mistake the intervening completed line for a reset.
    # Resolve each prefix against its nearest subsequent complete sentence.
    complete = [(p, t) for p, _n, t, _lead in frames if t in table]
    groups = {}
    for frame in frames:
        pos, _capacity, text, _lead = frame
        if text in table:
            final = text
        else:
            candidates = [(p, t) for p, t in complete if p >= pos and t.startswith(text)]
            if not candidates:
                raise ValueError(f'Untranslated narration prefix @{pos:x}: {text!r}')
            final = min(candidates)[1]
        groups.setdefault(final, []).append(frame)
    out = bytearray(data)
    report = []
    for final, group in groups.items():
        ko = fullwidth(table[final])
        assert not krtext.validate(ko), (ko, krtext.validate(ko))
        for pos, capacity, jp, lead in group:
            reveal = max(1, (len(ko) * len(jp) + len(final) - 1) // len(final))
            encoded = krtext.encode(lead + ko[:reveal])
            if len(encoded) > capacity or capacity % 2:
                raise ValueError((hex(pos), capacity, ko, len(encoded)))
            out[pos:pos + capacity] = encoded + b'\x81\x40' * ((capacity - len(encoded)) // 2)
        report.append(dict(offset=group[0][0], frames=len(group), japanese=final, korean=table[final]))
    assert len(out) == len(data)
    return bytes(out), report
