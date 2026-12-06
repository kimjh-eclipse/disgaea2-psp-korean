# 마계전기 디스가이아 2 PORTABLE 한국어화

최신 배포: [v20261206](https://github.com/kimjh-eclipse/disgaea2-psp-korean/releases/tag/v20261206).
다크 태양 예보·승천 명령·마체인지 턴 의제와 v20260909 이후 제보 수정 누적판입니다.
공개 v20260909 사용자는 원본 일본판 ISO와 DLC에 새 패치를 적용해 주세요.
파일 단위 검증과 실제 게임 재현은 별개이며 새 제보 화면의 게임 내 재확인은 아직 미완료입니다.

PSP판 『魔界戦記ディスガイア2 PORTABLE』(일본판, `ULJS00183`) 한국어화 프로젝트의
도구 체인과 번역 소스입니다.

> v20260827부터 EBOOT을 **원본과 같은 type-1(`~PSP`) 형식으로 재암호화**해 넣습니다
> (재암호화 스크립트는 시놀부님 제공, `tools/psp_prx_type1.py`).
> v20260826까지는 평문 ELF로 교체해 PPSSPP 전용이었습니다.
> 다만 실기(PSP CFW)에서 실제로 부팅되는지는 아직 검증하지 못했습니다.

## 번역 분량

| 영역 | 건수 | 글자수 |
|---|---|---|
| 대사 (talk ×17) | 9,822 | 161,740 |
| 재판소·시스템 (InProgramTxtDB) | 2,911 | 45,727 |
| 기술·마법·이노센트 등 6종 | 2,044 | 27,857 |
| 메뉴·UI (script00) | 1,102 | 9,360 |
| 유닛 기본 이름 풀 | 906 | 3,214 |
| 스킬(고유기) 이름·설명 (char.dat) | 721 | |
| 암흑 의회 의안·설명 (START_VM_JP) | 610 | |
| 캐릭터·클래스명 | 578 | 2,394 |
| 스테이지·지명 (DUNGEON.DAT) | 165 | |
| 오프닝·엔딩 나레이션 | 23 | 348 |
| **합계** | **18,882** | **약 26만 자** |

이미지 작업: 타이틀 로고, 대사창 이름표, 오프닝 나레이션, 지명 간판(12개).

v20260906b 추가: 엔딩 이미지 6개 파일/7개 리소스/9개 시트(힘을 원하는가 대사,
하나코의 편지 20줄, 종막, 방송 이름표·뉴스 자막), 공통 애니메이션 나레이션 본편 20문장/392개 표시 단계와
DLC 각 세대 27문장/402개 표시 단계. 위 기존 분량 표와 별도이며,
파일 반영·정적 검증 완료, 모든 엔딩 분기의 실제 재생 검증은 아직 남아 있습니다.

## 저장소에 없는 것

게임 데이터는 저작물이므로 포함하지 않습니다. 빌드에는 일본판 원본 ISO가 필요합니다.

- ISO, 추출 아카이브(`SCRIPTPACK` `START_JP` `TXPPACK` 등), 폰트·텍스처
- 복호 EBOOT, RAM 덤프
- 패처 리소스(`D2_ISO_ranges.bin`)와 빌드된 실행 파일 — 패치된 게임 데이터를 담으므로
  저장소에 커밋하지 않고 Release 첨부로만 배포합니다

## 구성

```
tools/              도구 체인 (포맷 파서, 폰트 베이크, 빌드, 검증)
work/tr_*.py        번역 소스 (원문 → 한국어 딕셔너리)
work/GLOSSARY.md    번역 규칙·용어집
iso_quickpatch/     ISO 제자리 패처 (C# GUI + 구간 리소스 생성기)
HANDOFF.md          포맷 규명·함정·실패 기록 전체 (기술 문서)
```

## 빌드

일본판 원본 ISO를 `../` 에 두고 순서대로 실행합니다. **순서를 지켜야 합니다.**

```bash
python tools/bake_font.py            # 폰트 (한글 1,625자 + 전각 영숫자 복원)
python tools/merge_tr.py             # script00 번역 병합·검증
python tools/build_jp.py  --iso      # START + EBOOT + 엔딩 이미지/나레이션
python tools/build_talk.py --iso     # SCRIPTPACK (대사 + 나레이션)
python tools/build_char.py --iso     # 대사창 이름표
python tools/build_nameplate.py --iso  # name.txp 아틀라스
python tools/build_title.py --iso    # 타이틀 로고 (nameplate 뒤에)
python tools/build_names.py --iso    # 루트 NAME.DAT
python tools/build_vmnames.py --iso  # 유닛 이름 풀 (실제 사용처)
python tools/build_opening_text.py --iso  # 오프닝 나레이션 (ANMPACK/anm7101)
python tools/build_endings.py --verify  # 엔딩 이미지 9개 시트 ISO 대조
python tools/build_dlc.py             # DLC 18개 (코드표 동기화 검사 포함)
python tools/verify_dlc.py            # DLC 구조·번역·비대상 데이터 검증
python tools/verify_iso.py           # 정적 검증
```

패처 생성:

```bash
python iso_quickpatch/build_range_pack.py

csc /target:winexe /optimize+ \
  /out:iso_quickpatch/D2_Korean_QuickPatch.exe \
  iso_quickpatch/D2IsoQuickPatch.cs
```

> v20260829부터 구간 데이터를 exe에 **임베드하지 않습니다**(`/resource:` 없음).
> "작은 코드 + 11MB 불투명 블롭"인 미서명 exe가 Windows Defender 클라우드 ML의
> 오탐을 유발해 다운로드가 막힌다는 제보가 있었습니다. 이제 exe는 약 24KB이고
> `D2_ISO_ranges.bin`은 **같은 폴더의 별도 파일**로 배포합니다 — 배포 시 두 파일을
> 반드시 함께 두어야 합니다.

v20260830부터 빠른패처 하나에서 본편 ISO와 DLC를 함께 처리합니다. ISO와
`PSP/GAME/ULJS00183` 폴더를 선택하면 설치된 `DL_JP_00.EDAT`~`17.EDAT`만
파일별로 검사해 패치합니다. 설치되지 않은 번호는 오류나 빈 파일 생성 없이
건너뛰며, 해시가 다른 파일도 안전을 위해 수정하지 않습니다. DLC용 5개 xdelta와
`xdelta.exe`도 실행 파일과 같은 폴더에 둬야 합니다.

v20260904부터 빠른패처는 기존 암호화 세이브의 암흑의회 의원명도 직접
한국어화합니다. `DATA.BIN`과 같은 폴더의 `PARAM.SFO`를 함께 읽어 ULJS00183의
mode-5 세이브를 복호화하고, 64개 의원 레코드가 전부 일치할 때만 이름 필드를
치환한 뒤 재암호화합니다. 재복호화 왕복 검증을 통과해야 원본을 교체하며 두 파일
모두 `.d2assemblybak`으로 백업합니다. 패처 폴더에는
`D2_SAVE_assemblymap.bin`과 `D2_SAVE_crypto.exe`가 추가로 필요합니다.

## 기술 메모

규명한 포맷과 겪은 함정은 `HANDOFF.md` 에 전부 적혀 있습니다. 핵심만 옮기면:

- **대사 렌더러는 고정 바이트 오프셋으로 줄을 자른다.** 일본어는 전부 2바이트라 항상 문자
  경계에 맞지만, 1바이트 ASCII가 섞이면 그 뒤가 밀려 글자가 깨진다. 그래서 대사는 공백·
  구두점·숫자·영문까지 **모든 문자를 전각**으로 넣는다.
- **한글 코드의 후행바이트는 `0x80~0xFC` 만 쓴다.** `<0x80` 은 일부 값에서 포인터가 1바이트만
  전진해 후행바이트가 ASCII로 한 번 더 그려진다.
- **talk 공용 버퍼가 `0x318F8`(203,000B)** 이라 전량 전각화가 들어가지 않는다.
  EBOOT 9워드를 패치해 `0x36000`(221,184B)으로 확장한다.
- 엔딩 이미지 자막은 PMF 영상이 아니라 ANMPACK의 CLUT4 시트다.
  새 판독기 `tools/audit_ending_assets.py`는 리소스 시작 기준 오프셋과
  `IHHBBBB` 시트 기술자를 사용한다. 마지막 바이트가 스위즐 여부이며,
  타일 치수가 있다고 항상 스위즐된 것은 아니다. 기존 `anm.py`의 판독 방식과 혼용하지 않는다.
  상세 기록은 [엔딩 핸드오프](HANDOFF_ENDINGS_20260906.md)를 참조한다.
- 원본 폰트가 `? ~ : '` 등의 글리프를 비워둔 것은 누락이 아니라 **바이트코드에 섞인 ASCII를
  화면에서 숨기는 장치**다. 채우면 대사창에 쓰레기가 드러난다.

## 알려진 미번역·보류

- 엔딩 자산을 조사하여 발견한 일본어 이미지 자막과 공통 나레이션은 v20260906b에서
  본편 ISO와 DLC에 반영했습니다. 원래 영어인 스태프 크레딧/이름/축하 표기는 유지합니다.
  각 분기를 끝까지 실제 재생하여 누락·배치·글리프를 확인하는 검증은 남아 있습니다.
- 소지 한도 초과 안내(0x0E1/0x33F)의 조사 `을(를)` 표기는 아직 남아 있습니다.
  직업 설명문의 노란 글자 겹침은 v20260905에서 외곽선 폭을 1px로 좁혀 해결했습니다(`HANDOFF.md` §48).
- 마지막까지 남아 있던 지명 간판(`ホルルト村` 등)은 v20260828에서 한글화했습니다 —
  `ANMPACK/anm7151.dat` 안의 CLUT4 이미지입니다(`HANDOFF.md` §34).

## 라이선스

**GPL-3.0-or-later** (`LICENSE`).

v20260831까지는 Apache-2.0이었습니다. PSP 세이브 암복호 구현을 참조·이식하기 위해
GPL-3.0으로 바꿨습니다 — 참조 구현([psp-save](https://github.com/vita8328/psp-save)의
`chnnlsv.c`)이 **GPL-2.0-or-later**이고, GPL-2.0(only)은 Apache-2.0과 양립하지 않지만
GPL-3.0은 GPL-2.0-or-later 코드를 받아들이면서 기존 Apache-2.0 부분과도 양립합니다.

- 기여자는 저작권자 본인 단독이라 재라이선스에 제3자 동의 문제는 없습니다.
- **이미 배포된 v20260831 이하 릴리즈는 당시 라이선스(Apache-2.0)를 그대로 따릅니다.**
  라이선스 변경은 소급되지 않습니다.
- 이 저장소를 기반으로 배포물을 만들 경우 GPL-3.0에 따라 소스를 공개해야 합니다.

게임 데이터는 저작물이므로 이 라이선스의 적용 대상이 아니며 저장소에 포함하지 않습니다.
