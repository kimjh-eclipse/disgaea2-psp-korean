"""Offline regressions for the four post-release reports (no emulator writes)."""
import struct
import unittest
from pathlib import Path

import patch_skip_atlas as skip
from patch_thief_names import patch as thief_patch
from build_jp import patch_eboot_savedata_metadata, fixed_music_title

ROOT = Path(__file__).resolve().parents[1]


class Reports(unittest.TestCase):
    def test_dark_forecast_fields_and_parameters(self):
        from patch_dark_reports import fields, patch_vm, verify_vm, BASE
        original = (ROOT / 'jp/START_VM_JP.bin').read_bytes()
        result = patch_vm(original, original)
        verify_vm(original, result)
        self.assertEqual(patch_vm(original, result), result)
        allowed = set()
        for pos, _jp, _ko, width in fields():
            allowed.update(range(pos, pos + width))
        self.assertTrue(all(i in allowed for i, (a, b) in enumerate(zip(original, result)) if a != b))
        broken = bytearray(result)
        broken[BASE + 32] ^= 1
        with self.assertRaises(AssertionError):
            verify_vm(original, bytes(broken))

    def test_ascend_direct_eboot_string(self):
        from patch_dark_reports import patch_ascend, ASCEND_POS
        original = (ROOT / 'jp/EBOOT_dec_orig.elf').read_bytes()
        result = patch_ascend(original)
        self.assertEqual(result[:ASCEND_POS], original[:ASCEND_POS])
        self.assertEqual(result[ASCEND_POS + 9:], original[ASCEND_POS + 9:])
        self.assertEqual(patch_ascend(result, verify_only=True), result)
        with self.assertRaises(AssertionError):
            patch_ascend(original, verify_only=True)

    def test_short_skill_name_erases_old_text_only(self):
        import krtext
        import recdat
        original = (ROOT / 'jp/start/char.dat').read_bytes()
        pos = 16 + 174 * 112 + 2
        source = 'マージョリー！'.encode('cp932')
        self.assertEqual(original[pos:pos + len(source) + 1], source + b'\0')
        # Reproduce the old odd-byte title: NUL at byte 7 left リー！ behind.
        for title in ('마죠리!', '마조리！'):
            target = krtext.encode(title)
            result = recdat.put('char.dat', original, {(174, 2): target})
            span = len(source) + 1
            self.assertEqual(result[pos:pos + span], target + bytes(span - len(target)))
            self.assertEqual(result[:pos], original[:pos])
            self.assertEqual(result[pos + span:], original[pos + span:])
            self.assertEqual(len(result), len(original))

    def test_record_text_cleanup_preserves_binary_tail(self):
        import recdat
        original = bytearray(16 + 112)
        struct.pack_into('<II', original, 0, 1, 1)
        pos = 16 + 0x19
        original[pos:pos + 9] = b'ABCDEFG\0\x91'
        original = bytes(original)
        result = recdat.put('char.dat', original, {(0, 0x19): b'XY'})
        self.assertEqual(result[pos:pos + 8], b'XY' + bytes(6))
        self.assertEqual(result[pos + 8:], original[pos + 8:])
        with self.assertRaises(ValueError):
            recdat.put('char.dat', original, {(0, 0x19): b'X' * 9})

    def test_itemworld_fields(self):
        from patch_itemworld import patch, verify, fields
        original = (ROOT / 'jp/START_VM_JP.bin').read_bytes()
        result = patch(original, original)
        verify(original, result)
        self.assertEqual(patch(original, result), result)
        allowed = set()
        for pos, jp, ko in fields():
            allowed.update(range(pos, pos + len(jp.encode('cp932')) + 1))
        self.assertTrue(all(i in allowed for i, (a, b) in enumerate(zip(original, result)) if a != b))
        broken = bytearray(result)
        broken[0x28FF88 + 100] ^= 1
        with self.assertRaises(AssertionError):
            verify(original, bytes(broken))

    def test_save_names_and_field_boundaries(self):
        original = (ROOT / 'jp/EBOOT_dec_orig.elf').read_bytes()
        result, entries, offsets = patch_eboot_savedata_metadata(original)
        allowed = set()
        for (jp, ko), at in zip(entries, offsets):
            allowed.update(range(at, at + len(jp.encode('utf-8'))))
            self.assertEqual(result[at:at + len(ko.encode('utf-8'))], ko.encode('utf-8'))
        self.assertTrue(all(i in allowed for i, (a, b) in enumerate(zip(original, result)) if a != b))
        self.assertEqual(patch_eboot_savedata_metadata(result)[0], result)
        for jp, ko in [('アデル', '아델'), ('アクターレ', '아쿠타레')]:
            self.assertNotIn(jp.encode('utf-8') + b'\0', result)
            self.assertIn(ko.encode('utf-8') + b'\0', result)

    def test_title_fixed_cells(self):
        import krtext
        text = fixed_music_title('주인공이 되고 싶어(에트나) 3!')
        self.assertEqual(fixed_music_title(text), text)
        raw = krtext.encode(text)
        self.assertEqual(len(raw) % 2, 0)
        self.assertTrue(all(x >= 0x80 for x in raw[::2]))

    def test_skip_layout_and_preservation(self):
        original = (ROOT / 'jp/start/FontB0001.txp').read_bytes()
        result = skip.patch(original)
        # Independently enforce the real 16-bank header/pixel boundary.
        self.assertEqual(len(original), 16 + 16 * 16 * 4 + 256 * 128 // 2)
        self.assertEqual(original[:1040], result[:1040])
        a, b = (skip._unpack_indices(x[1040:]) for x in (original, result))
        changed = [(i % 256, i // 256) for i, (x, y) in enumerate(zip(a, b)) if x != y]
        self.assertTrue(changed)
        self.assertTrue(all(76 <= x < 128 and 89 <= y < 128 for x, y in changed))
        self.assertEqual(skip.patch(result), result)
        self.assertEqual(skip.patch(result, verify_only=True), result)
        with self.assertRaises(ValueError):
            skip.patch(original, verify_only=True)
        broken = bytearray(original)
        broken[1040 + (120 * 256 + 80) // 2] ^= 1
        with self.assertRaises(ValueError):
            skip.patch(bytes(broken))

    def test_thief_parameters_and_surroundings(self):
        original = (ROOT / 'jp/START_VM_JP.bin').read_bytes()
        result = thief_patch(original, original)
        start, length = 0x291270, 8 + 78 * 28
        self.assertEqual(original[:start + 8], result[:start + 8])
        self.assertEqual(original[start + length:], result[start + length:])
        for i in range(78):
            p = start + 8 + 28 * i
            self.assertTrue(result[p:p + 21].split(b'\0')[0])
            self.assertEqual(original[p + 21:p + 28], result[p + 21:p + 28])
        self.assertEqual(thief_patch(original, result), result)
        broken = bytearray(original)
        broken[start + 8 + 21] ^= 1
        with self.assertRaises(AssertionError):
            thief_patch(original, bytes(broken))


if __name__ == '__main__':
    unittest.main()
