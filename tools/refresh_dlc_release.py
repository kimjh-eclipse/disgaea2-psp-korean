"""Regenerate and test the current local release after a DLC/ISO build.

Requires matching DlcGroups hashes in D2IsoQuickPatch.cs. --iso also rebuilds
the ISO range pack and standalone xdelta, and tests the packaged executable on
a temporary original ISO. Never modifies the canonical ISO or original ISO.
"""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
RELEASE = ROOT / 'release_v20260906c/D2_Korean_v20260906c'
SOURCE = ROOT / 'dlc_jp'
TARGET = ROOT / 'build_dlc/ULJS00183_KR'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest().upper()


def refresh_iso():
    original = ROOT.parent / 'Makai Senki Disgaea 2 Portable (Japan) (PSP) (PSN).iso'
    canonical = ROOT / 'build_jp/D2_JP_KR.iso'
    expected = sha(canonical)
    subprocess.run([sys.executable, str(ROOT / 'iso_quickpatch/build_range_pack.py')], check=True)
    shutil.copy2(ROOT / 'iso_quickpatch/D2_ISO_ranges.bin', RELEASE / 'D2_ISO_ranges.bin')
    delta = RELEASE / 'D2_JP_KR_v20260906c.xdelta'
    pending = delta.with_suffix('.xdelta.new')
    subprocess.run([str(RELEASE / 'xdelta.exe'), '-f', '-e', '-s', str(original),
                    str(canonical), str(pending)], check=True)
    # Decode to a pipe: no additional permanent ISO is produced.
    with subprocess.Popen([str(RELEASE / 'xdelta.exe'), '-d', '-c', '-s', str(original),
                           str(pending)], stdout=subprocess.PIPE) as decoder:
        digest = hashlib.file_digest(decoder.stdout, 'sha256').hexdigest().upper()
        assert decoder.wait() == 0 and digest == expected, 'ISO xdelta round-trip failed'
    pending.replace(delta)
    with tempfile.TemporaryDirectory(prefix='iso_release_check_', dir=ROOT / 'build_jp') as work:
        candidate = pathlib.Path(work) / 'original.iso'
        shutil.copy2(original, candidate)
        subprocess.run([str(RELEASE / 'D2_Korean_QuickPatch.exe'), '--cli', str(candidate)],
                       check=True, capture_output=True)
        assert sha(candidate) == expected, 'Packaged ISO patch mismatch'
        # ISO .d2bak stores original changed ranges, not a full ISO copy.
        subprocess.run([str(RELEASE / 'D2_Korean_QuickPatch.exe'), '--restore', str(candidate)],
                       check=True, capture_output=True)
        assert sha(candidate) == sha(original), 'ISO backup restore mismatch'
    print('ISO xdelta round-trip / packaged ISO patch / original backup: OK', flush=True)


def main(with_iso=False):
    manifest = json.loads((ROOT / 'build_dlc/manifest.json').read_text(encoding='utf-8'))
    cs = ROOT / 'iso_quickpatch/D2IsoQuickPatch.cs'
    groups = re.findall(r'new DlcGroup\(\d+, \d+, "(\d+)",\s*"([A-F0-9]+)",\s*"([A-F0-9]+)"',
                        cs.read_text(encoding='utf-8'))
    assert len(groups) == 5
    for number, source_hash, target_hash in groups:
        name = f'DL_JP_{number}.EDAT'
        assert sha(SOURCE / name) == source_hash
        assert sha(TARGET / name) == target_hash == manifest['files'][name]['korean_sha256'].upper()
    compiler = pathlib.Path(r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe')
    exe = ROOT / 'iso_quickpatch/D2_Korean_QuickPatch.exe'
    subprocess.run([str(compiler), '/nologo', '/target:winexe', '/optimize+',
                    '/out:' + str(exe), str(cs)], check=True)
    shutil.copy2(exe, RELEASE / exe.name)
    if with_iso:
        refresh_iso()
    with tempfile.TemporaryDirectory(prefix='dlc_release_check_', dir=ROOT / 'build_dlc') as work:
        temp = pathlib.Path(work)
        for number, _source_hash, target_hash in groups:
            name = f'DL_JP_{number}.EDAT'
            delta = temp / f'D2_DLC_group_{number}.xdelta'
            result = temp / 'decoded.edat'
            subprocess.run([str(RELEASE / 'xdelta.exe'), '-e', '-s', str(SOURCE / name),
                            str(TARGET / name), str(delta)], check=True)
            subprocess.run([str(RELEASE / 'xdelta.exe'), '-f', '-d', '-s', str(SOURCE / name),
                            str(delta), str(result)], check=True)
            assert sha(result) == target_hash
            shutil.copy2(delta, RELEASE / delta.name)
            shutil.copy2(delta, ROOT / 'build_dlc/D2_DLC_KR_patch' / f'group_{number}.xdelta')
            print(f'DLC {number}: xdelta round-trip OK', flush=True)
        shutil.copy2(exe, RELEASE / exe.name)
        # Exercise the actual packaged executable with one present and 17 absent EDATs.
        partial = temp / 'partial'
        partial.mkdir()
        shutil.copy2(SOURCE / 'DL_JP_00.EDAT', partial)
        subprocess.run([str(RELEASE / exe.name), '--cli', str(ROOT / 'build_jp/D2_JP_KR.iso'),
                        '--dlc', str(partial)], check=True, capture_output=True)
        assert sha(partial / 'DL_JP_00.EDAT') == groups[0][2]
        assert len(list(partial.glob('DL_JP_*.EDAT'))) == 1
        assert sha(partial / 'DL_JP_00.EDAT.d2bak') == groups[0][1]
        print('Packaged patcher: present DLC applied / missing DLC skipped / backup OK', flush=True)
    shutil.copy2(ROOT / 'build_dlc/manifest.json', ROOT / 'build_dlc/D2_DLC_KR_patch/manifest.json')
    checksum = RELEASE / 'SHA256SUMS.txt'
    checksum.write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(RELEASE.iterdir())
                               if p.is_file() and p != checksum), encoding='ascii')
    archive = RELEASE.parent / (RELEASE.name + '.zip')
    pending = archive.with_suffix('.zip.new')
    with zipfile.ZipFile(pending, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in sorted(RELEASE.iterdir()):
            if p.is_file():
                z.write(p, f'{RELEASE.name}/{p.name}')
    with zipfile.ZipFile(pending) as z:
        assert z.testzip() is None
        for p in RELEASE.iterdir():
            if p.is_file():
                assert z.read(f'{RELEASE.name}/{p.name}') == p.read_bytes()
    pending.replace(archive)
    print('Release ZIP verified:', archive, sha(archive), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--iso', action='store_true')
    main(parser.parse_args().iso)
