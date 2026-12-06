# -*- coding: utf-8 -*-
"""빌드된 ULJS00183 DLC의 구조·그룹·번역 적용을 검증하고 manifest를 쓴다."""
import csv
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import recdat
import scriptpack
import talkfile
from inspect_dlc import start_members
from nislzs import decompress

GROUPS = {0: range(0, 5), 5: range(5, 9), 9: range(9, 13), 13: range(13, 17), 17: range(17, 18)}
UNTOUCHED_START = {'effect0.psp3d', 'waku.txp',
                   'WISH2.dat', 'comb.dat', 'face.dat'}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_start(path):
    entries = scriptpack.unpack(path.read_bytes())
    packed = next(e['data'] for e in entries if e['name'] == 'start_jp.lzs')
    return entries, start_members(decompress(packed))


def main():
    src = ROOT / 'dlc_jp'
    out = ROOT / 'build_dlc' / 'ULJS00183_KR'
    rows = list(csv.DictReader((ROOT / 'work' / 'dlc_untranslated.tsv').open(
        encoding='utf-8-sig'), delimiter='\t'))
    dlc_jp = {row['jp'] for row in rows}
    manifest = {'title_id': 'ULJS00183', 'format': 'loose PSP/GAME files', 'groups': {}, 'files': {}}

    assert (src / 'PARAM.PBP').read_bytes() == (out / 'PARAM.PBP').read_bytes()
    for representative, aliases in GROUPS.items():
        original_outer, original = load_start(src / f'DL_JP_{representative:02d}.EDAT')
        built_outer, built = load_start(out / f'DL_JP_{representative:02d}.EDAT')
        from report_october import verify_start, verify_record_parameters
        verify_start(built)
        for name in recdat.SPEC:
            verify_record_parameters(name, original[name], built[name])
        print('  10월 제보: 기술 잔상/상태·병원 안내/아이템 설명 608개/전체 레코드 수치 보존 OK')
        from ending_narration import patch as patch_ending_narration
        expected_anm, ending_report = patch_ending_narration(original['anm0000.dat'])
        assert built['anm0000.dat'] == expected_anm, 'DLC 엔딩 나레이션 불일치'
        assert len(ending_report) == 27 and sum(x['frames'] for x in ending_report) == 402
        assert [(e['name'], e['tag']) for e in original_outer] == [
            (e['name'], e['tag']) for e in built_outer]
        for name in ('sound_02_jp.dat', 'cutinPack.dat'):
            a = next(e['data'] for e in original_outer if e['name'] == name)
            b = next(e['data'] for e in built_outer if e['name'] == name)
            assert a == b, f'{representative:02d} {name} 변경'
        assert set(original) == set(built)
        for name in UNTOUCHED_START:
            assert original[name] == built[name], f'{representative:02d} {name} 변경'
        from patch_skip_atlas import patch as check_skip_atlas
        expected_atlas = check_skip_atlas(original['FontB0001.txp'])
        assert built['FontB0001.txp'] == expected_atlas, f'{representative:02d} 스킵 이미지 누락/손상'
        check_skip_atlas(built['FontB0001.txp'], verify_only=True)
        expected_script = (ROOT / 'build_jp/script00.dat').read_bytes()
        actual_script = built['script00.dat']
        # START 멤버는 16바이트 정렬로 끝에 최대 15개의 NUL을 덧붙인다.
        assert actual_script[:len(expected_script)] == expected_script and \
            0 <= len(actual_script) - len(expected_script) < 16 and \
            not any(actual_script[len(expected_script):]), \
            f'{representative:02d} 공용 문자열이 본편과 다름'
        for name in ('sys2.txp',) + tuple(recdat.SPEC):
            assert len(original[name]) == len(built[name]), f'{representative:02d} {name} 크기 변경'

        # Regression: this DLC DB previously bypassed the base title fix.
        base_titles = {i: raw for i, off, _w, raw in recdat.items(
            'music.dat', (ROOT / 'build_jp/music.dat').read_bytes()) if off == 0x28}
        checked = 0
        for i, off, _w, raw in recdat.items('music.dat', built['music.dat']):
            if off == 0x28:
                assert len(raw) % 2 == 0 and all(x >= 0x80 for x in raw[::2]), (representative, i)
                if i in base_titles:
                    assert raw == base_titles[i], f'DLC/base title mismatch: {representative}/{i}'
                checked += 1
        print(f'  의제 제목 {checked}개: 2바이트 경계 및 본편 일치 OK')

        # DLC 신규 원문이 가변 대사 또는 고정 필드에 그대로 남았는지 검사한다.
        leftovers = []
        for _off, raw in talkfile.strings(built['InProgramTxtDB.dat']):
            try:
                text = raw.decode('cp932')
            except UnicodeDecodeError:
                continue
            if text in dlc_jp:
                leftovers.append(('InProgramTxtDB.dat', text))
        for name in recdat.SPEC:
            for _i, _off, _width, raw in recdat.items(name, built[name]):
                try:
                    text = raw.decode('cp932')
                except UnicodeDecodeError:
                    continue
                if text in dlc_jp:
                    leftovers.append((name, text))
        assert not leftovers, f'{representative:02d} DLC 원문 잔존: {leftovers[:5]}'

        rep_data = (out / f'DL_JP_{representative:02d}.EDAT').read_bytes()
        for alias in aliases:
            alias_data = (out / f'DL_JP_{alias:02d}.EDAT').read_bytes()
            assert alias_data == rep_data, f'그룹 별칭 불일치 {representative:02d}/{alias:02d}'
        manifest['groups'][f'{representative:02d}'] = [f'{n:02d}' for n in aliases]
        print(f'GROUP {representative:02d}: 구조/비텍스트/원문잔존/별칭/스킵 이미지/공용 문자열 OK')

    for path in [out / 'PARAM.PBP'] + sorted(out.glob('DL_JP_*.EDAT')):
        original = src / path.name
        manifest['files'][path.name] = {
            'source_sha256': sha(original.read_bytes()),
            'korean_sha256': sha(path.read_bytes()),
            'size': path.stat().st_size,
        }
    target = ROOT / 'build_dlc' / 'manifest.json'
    target.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'검증 완료: 18 EDAT + PARAM.PBP, DLC 신규 원문 잔존 0')
    print(f'매니페스트: {target}')


if __name__ == '__main__':
    main()
