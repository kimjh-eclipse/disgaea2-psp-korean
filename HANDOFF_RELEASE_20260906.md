# 디스가이아 2 PSP 한글 패치 — 최종 배포 핸드오프

## 최신 변경: 아이템계 제보 수정 v20260909

사용자의 ‘이거 수행해’ 요청으로 9월 7일 제보를 ISO에 영구 반영했다.
일반 저장/상태 저장/에뮬레이터 메모리는 변경하지 않았다. 아래 미수정 기록은 수신 당시 상태다.

- `tools/patch_itemworld.py`, `work/tr_itemworld.py`: 원본 VM의 정확한 필드에만 적용.
- 일반 성장치 상승 의제 8개: 시작 0x27ABB6, 간격 92B. HP/SP/ATK/DEF/INT/RES/HIT/SPD.
  ‘소폭 상승’과 별도인 8개가 누락돼 있었다. 기존 소폭 상승 8개 및 다른 의제/설명은 보존.
- 계적단: count=18 헤더 0x28FF80, 이름 0x28FF88부터 간격 122B. 18개 레코드(프리니 중복 포함).
  스님/프리니뿐 아니라 레인저/닌자/게이트/바알 등 전체 명칭을 번역했다. 기존 장/단원 접미사는 유지.
- 각 원문+NUL 길이 안에 번역과 NUL 패딩만 기록. 이름 뒤 나머지 레코드는 원본과 정확 일치 검사.
- `build_vmnames.py`에 연결, `verify_iso.py`에 26개 필드 검사 추가,
  `test_report_fixes.py`에 변경 범위/반복 적용/수치 변조 거부 검사 추가. 테스트 5개 통과.
- ISO 전체 정적 검사 통과. 실제 계적단 조우 및 10층 의회 화면 확인은 아직 미완료.
- DLC에는 START_VM이 없으며 이번 수정은 본편 ISO에만 필요. DLC 18개는 v20260906c와 동일.

현행 ISO: `build_jp/D2_JP_KR.iso`, 854,360,064B.
SHA-256: `F1EFE3A800A51F7CFF4B4E4909E8CCA66F581BDD7AA376D9ABDD156C07BAEF43`.
새 패키지 경로: `release_v20260909/D2_Korean_v20260909.zip`.
ZIP SHA-256: `9E450634AE22F822F0F77B8CC300D7F8ACAF2E34A97684C24BD0A1C3297B9232`.
ISO/DLC xdelta 왕복, 실제 패처 EXE의 임시 원본 ISO 적용 및 복구, 일부 DLC만 존재할 때의
적용/스킵/백업, ZIP 파일 대조까지 통과했다. 외부 업로드나 공개는 하지 않았다.
일반/상태 저장 수신 파일 9개도 기존 설치본과 다시 대조하여 변경 없음 확인.
이전 v20260906c 패키지는 보존한다. 새 버전은 원본 일본판 ISO에 적용해야 한다.

빌드: `python tools/build_vmnames.py --iso` 후 `python tools/verify_iso.py`.
패키지: `python tools/refresh_dlc_release.py --iso` (패처 버전/출력 경로 v20260909).
제공 상태 저장 1번은 옛 현상 재현용으로 보존한다. 새 패치 확인에는 일반 저장에서 재진입할 것.

## 추가 제보/재현용 세이브 적용: 2026-09-07 (미수정)

사용자가 아이템계 10층 의회 및 랜덤 계적단 관련 이미지와 두 ZIP을 제공했다.
이번 요청은 검토 및 재현 데이터 설치이며 ISO/DLC/번역 소스는 변경하지 않았다.

- 의회: `ＨＰ成長値を上げたい`가 현재 START_VM 빌드의 0x27ABB6에도 원문으로 남아 있음.
  소폭 상승 의제는 번역표에 있지만 이 별도 문구는 미번역. 설명은 한글이라 제목 누락이 두드러짐.
- 계적단: 직함 일부의 `お坊さん`, `プリニー` 원문 잔존 확인. 제공 이미지의 이름은 한글이지만
  `/` 뒤 직함이 일본어와 빈칸/한글 ‘장’으로 섞여 보임. 관련 직함 전체는 후속 수정 시 점검할 것.
- `ULJS00183DISGAEA000 (1).zip`: 일반 저장 000 슬롯에 5개 파일 적용. 아델 Lv.116,
  2회 클리어, 제1화, 플레이 시간 53:09:33. 저장 메타데이터의 주인공 이름은 한글로 확인됨.
- `PPSSPP_STATE.zip`: 상태 저장 1번(`ULJS00183_1.02_0`)의 ppst/jpg와 해당 undo 쌍 적용.
  첨부된 JPG 미리보기는 26층 프리니 계적단 화면과 일치. 실제 PPST 로드는 아직 실행하지 않음.
- ZIP의 공용 `load_undo.ppst`는 incoming 폴더에만 보관하고 기존 공용 불러오기 취소 파일은 유지.
- 기존 적용 대상 9개 파일은 덮어쓰기 전에 백업 후 해시 대조. 설치 9개도 ZIP 원본과 SHA-256 대조.
  일반 저장 001/002 및 상태 저장 2~4번, 다른 게임은 변경하지 않음.

백업/수신 원본 보관:
`save_backups/before_itemworld_import_20260907/previous` 및 `incoming`.
현재 현상 재현에는 제공 상태 저장 1번을 사용한다. 나중에 ISO를 수정한 뒤 새 수정의 검증에는
옛 상태 저장이 옛 메모리를 복원할 수 있음을 주의하고 일반 저장에서 다시 진입해야 한다.

## 최신 변경: 발표 후 제보 수정 v20260906c

2026-09-06 사용자 요청으로 네 가지 오류를 수정했다. 아래의 v20260906b 기록은
과거 인계 기록이며, 현행 ISO 및 소스 상태는 이 절을 우선한다.
실제 게임 화면 확인은 아직 완료하지 않았고 메모리 수정/에뮬레이터 조작은 하지 않았다.

| 제보 | 확인한 원인과 변경 |
|---|---|
| 스킵 아래 일본어 잔상 | FontB0001.txp는 팔레트 16개 은행(1,024B)이 있는데 이전 코드는 64B로 계산했다. 실제 픽셀 시작은 0x410이며 기존 계산보다 1,920픽셀 어긋나 있었다. 실제 스킵 복합 이미지 (76,89)-(128,128)를 원본부터 다시 컴파일. 삼각 버튼은 같은 아틀라스의 독립 버튼 이미지를 재사용했다. 팔레트와 나머지 픽셀은 보존. |
| 암흑의회 제목/발의자 누락 | 본편은 일부 ASCII 구두점만 전각화했고 DLC patch_record는 그 처리마저 누락. 제목 62개를 공백/영숫자 포함 2바이트 셀로 통일하고 본편/DLC 5세대의 바이트 일치를 검사. 원문 길이를 넘는 대장장이 의제 1개만 의미를 유지해 축약. DLC magic.dat도 기존 본편의 고정 셀 규칙으로 동기화(노란 효과 렌더링은 추가 변경하지 않음). |
| 저장 화면 주인공 일본어 | UTF-8 형식문만 바뀌고 %s에 들어가는 별도 아델/아쿠타레 상수가 남음. 원본 ELF 파일 오프셋 0x17DE90, 0x17DE9C의 NUL 종단 UTF-8 상수를 번역. 기존 SFO는 강제 수정하지 않음. 게임에서 재저장하면 갱신됨. |
| 훔치기 마지막 칸 공란 | THIEF 이름 78개가 원문 그대로 남아 지워진 한자 글리프가 공백으로 출력됨. START_VM 원본 0x291270의 count=78 배열에서 28B 레코드의 이름 21B만 번역. 뒤 7B의 능력 종류/수치 보존. 동일 이름이 마지막 행과 상단 설명에 쓰임. ‘정상적인 빈칸’이라는 과거 판단을 철회. |

훔치기 추적 근거: EBOOT 0x088BA984..0x088BA9F8에서 0x08CE50A0 배열과
28바이트 간격을 사용하며, 0x088BA828..0x088BA87C에서 같은 이름과 +0x15 타입을
상단 %s 안내에 전달한다. 이전 추출물 jp/vm/THIEF.dat는 실제로 humanaction 수치
데이터를 잘못 가리키므로 사용하지 않는다. 새 빌더는 원본 VM에서 유일한 count/첫 이름
앵커를 찾고 78개의 원문 이름과 각 레코드 꼬리를 모두 검증한다.

현행 ISO: `build_jp/D2_JP_KR.iso` (854,360,064B)

```text
8D3751CEEA5EC1F175C529DFEEA540F62675E70E0C7F3D5D1A7BE81AD5675EA6
```

수정판 패키지 경로: `release_v20260906c/D2_Korean_v20260906c.zip`.
이전 release_v20260906 폴더/ZIP은 변경하지 않는다.
패처는 원본 일본판 ISO/DLC용이며 이전 한국어판 위에 덧씌우지 않는다.

확인한 검사: test_report_fixes.py 4개 테스트, verify_iso.py 전체 통과,
verify_dlc.py 5세대/18파일 구조 및 의제 제목 62개 일치 통과.
패키지 검사도 통과: ISO xdelta 왕복, 임시 원본 ISO에 배포 EXE 적용 후 목표 해시 일치,
구간 백업 복구 후 원본 해시 일치, DLC 5세대 xdelta 왕복, DLC 1개만 존재할 때 적용 및
나머지 17개 건너뛰기/백업, ZIP 무결성 및 포함 파일 대조. 외부 공개/업로드는 하지 않았다.

ZIP: 10,360,310B / SHA-256:
`B6AB13AB61747446014A60F240223E6A5A84877D92518A6E5702CFEB0141F172`.
ISO 구간 데이터 SHA-256:
`FDC92F4F403CE58441ABA7C394D2E9042D6E0458719B130AB64B8A236F0FA31A`.

PPSSPP 테스트 준비:

- 제공 SAVEDATA (1).zip의 000(아델 Lv.90 최종화), 001(아쿠타레 Lv.105) 설치 완료.
- 설치 전 세이브 백업: `save_backups/before_report_import_20260906_222443`.
- 수정 DLC 18개 설치/해시 대조 완료. 설치 전 백업: `save_backups/dlc_before_reportfix_v20260906c`.
- 실제 SAVEDATA, 002 슬롯, 상태 저장 및 PARAM.PBP는 이번 오류 수정 중 변경하지 않음.
- PPSSPP 완전 재시작 후 일반 세이브로 확인. 예전 상태 저장은 옛 코드/자산을 복원하므로 사용 금지.
- 기존 저장 목록의 주인공명은 새 ISO에서 해당 슬롯을 다시 저장한 뒤 확인.

재현 명령: `python tools/test_report_fixes.py`, `python tools/build_jp.py --iso`,
`python tools/build_vmnames.py --iso`, `python tools/build_dlc.py`,
`python tools/verify_iso.py`, `python tools/verify_dlc.py`,
`python tools/refresh_dlc_release.py --iso`.
새 핵심 파일: tools/patch_thief_names.py, work/tr_thief_names.py, tools/test_report_fixes.py.

남은 실제 화면 검증, 엔딩 분기 재생, 아이템 획득 조사 오류, 보류된 노란 글자 겹침을
완료 처리하지 않는다. 아래 과거 문서/README에 ‘노란 글자 해결’이라고 된 곳은 현재 판정이 아니다.

---

## 이전 기록: v20260906b

작성일: 2026-09-06 · 패처 버전: `v20260906b`

## 1. 인계 시점 상태

엔딩 추가 번역을 반영한 본편 ISO와 DLC, ISO+DLC 통합 패처 ZIP까지 생성했다.
현재 요청은 문서 인계이며, 추가 수정·게임 실행·검증 재개 요청이 아니다.

**사용자가 엔딩 검증을 중단하라고 명시했다.** 게임 내 분기별 재생 검증은 미완료로
유지한다. 사용자 요청 없이 PPSSPP 조작, 메모리 조작, 엔딩 강제 호출용 테스트 환경을
시작하지 않는다. 파일 반영/패처 검사와 실제 게임 화면 검증을 혼동하지 않는다.

작업 루트: `C:\Emul\Switch\패치유틸.xdeltaUI\D2DHD_kr`

## 2. 전달할 최종 파일

- [배포용 통합 패처 ZIP](C:/Emul/Switch/패치유틸.xdeltaUI/D2DHD_kr/release_v20260906/D2_Korean_v20260906.zip)
  — 10,357,394 바이트. 사용자에게 전달한 파일이다.
- [최종 한국어 ISO](C:/Emul/Switch/패치유틸.xdeltaUI/D2DHD_kr/build_jp/D2_JP_KR.iso)
  — 854,360,064 바이트. 이후 작업도 이 파일을 기준으로 한다.
- [압축 해제된 패처 EXE](C:/Emul/Switch/패치유틸.xdeltaUI/D2DHD_kr/release_v20260906/D2_Korean_v20260906/D2_Korean_QuickPatch.exe)
  — EXE만 단독 배포하면 안 된다. 같은 폴더의 리소스가 필요하다.

파일 SHA-256:

```text
최종 ISO
EB766DFBD523EB7078F6EBD593F8B0503076455DD58114ED0CC6DA2CF4F2D32B

최종 패처 ZIP
CD60EDD48855D9515A5A977226720848BDFFEF009EE474648B68EBB8BE061652

일본판 원본 ISO
AFE3475C3754CF1FC4170798EE36213B4434D5C4C2E585B91E3917962A6DDC55

ISO 구간 패치 리소스 D2_ISO_ranges.bin
D7B9760507EFA3B47940E42E015489EEF21E168D48F05A7EEAB92008B439017E
```

문서 작성 시 최종 ISO/ZIP의 실제 해시가 위 값과 일치함을 확인했다.
과거 HANDOFF에 남아 있는 이전 ISO/ZIP 해시를 최신 기준으로 사용하지 않는다.

## 3. 패처 사용 및 배포 조건

1. ZIP 전체를 같은 폴더에 압축 해제한다.
2. `D2_Korean_QuickPatch.exe`를 실행한다.
3. 지정된 **일본판 원본 ISO**를 선택한다.
4. DLC가 있으면 `PSP/GAME/ULJS00183` 폴더를 선택한다. DLC는 선택 사항이다.
5. 패치를 적용한다.

- 본편 ISO와 DLC를 한 프로그램에서 처리한다.
- DLC `DL_JP_00.EDAT`~`DL_JP_17.EDAT` 중 있는 파일만 처리하고 없는 파일은 생성하지 않는다.
- 원본 해시가 다른 파일은 수정하지 않는다. 이전 한글 패치본을 새 패처의 입력으로
  덧씌우지 말고, 일본판 원본 백업에서 다시 적용한다.
- `.d2bak` 백업을 만든다. ISO 백업은 전체 ISO 복사본이 아니라 **변경 전 구간 데이터**이며,
  패처의 복구 기능으로 원상 복구한다. DLC 백업은 해당 원본 파일이다.
- 기존 세이브 코드표/의원명 복구 기능이 포함돼 있다. 문서 인계 때문에 실행하지 않는다.
- 로컬 배포 ZIP 생성까지 완료했으며, 이번 작업에서 외부 업로드·공개 배포는 하지 않았다.

ZIP에는 EXE, ISO 구간 데이터, 독립 ISO xdelta, DLC xdelta 5개, xdelta 실행 파일,
세이브 복구 리소스/실행 파일, README, LICENSE, SHA256SUMS가 포함돼 있다.
게임 원본 ISO/DLC는 포함하지 않는다.

## 4. 이번 엔딩 작업의 반영 내역

| 영역 | 실제 파일 반영 내용 |
|---|---|
| 이미지 자막 | 6개 파일, 7개 리소스, 9개 시트 |
| 힘을 원하는가 대사 | 3줄과 동일한 별도 자산 3개 모두 처리 |
| 하나코의 편지 | 전체 20줄, 서명/추신의 분리 표시 유지 |
| 종막 | `終劇`을 `종막`으로 교체 |
| 방송 이미지 | 토끼/플레네르 이름표, 뉴스 속보, 이면 맵 완전 제패 |
| 본편 공통 나레이션 | 20문장, 부분 출력까지 392개 표시 단계 |
| DLC 공통 나레이션 | 5세대 각각 27문장/402개 표시 단계, 본편에 없는 후일담 7문장 포함 |

기존 대사 및 시스템 번역은 유지했다. 이전 작업의 스킵 버튼 이미지 수정도 본편 ISO와
DLC에 포함돼 있다. 원래 영어인 스태프 크레딧·제작자 이름·Congratulations/Fin은 유지한다.

엔딩 제보 이미지를 PMF 영상이라고 했던 과거 판단은 잘못됐다. 해당 문구는 ANMPACK
이미지였고, 추가 나레이션은 START의 `anm0000.dat`에 있었다. 영상 재인코딩은 하지 않았다.

## 5. 완료한 확인과 남은 문제

완료한 것은 파일/빌드/패처 기준 확인이다.

- 엔딩 이미지 프리뷰 확인, ISO 재독출 결과와 기대 픽셀 대조.
- 이미지 외 팔레트·애니메이션·UV·타이밍 및 다른 번역 데이터 보존 확인.
- 본편 나레이션 및 DLC 18개 구조/번역 검증.
- ISO와 DLC xdelta의 인코딩/디코딩 결과 일치.
- 원본 ISO 임시 복사본에서 실제 배포 EXE로 적용 후 최종 ISO 해시 일치.
- ISO 백업 복구 후 원본 해시 일치.
- DLC 1개만 있는 환경에서 해당 파일 적용, 나머지 17개 스킵, 백업 생성 확인.
- ZIP 무결성 및 구성 파일 일치 확인.

미완료/보류 상태:

- **엔딩 각 분기의 실제 재생 검증:** 사용자 요청으로 중단. 완료 처리하지 않는다.
- **아이템 획득 조사 오류:** 미해결. 특히 소지 한도 초과 문구 등은 추가 확인 대상이다.
- **전직 설명의 노란색 효과 글리프 겹침:** 사용자 요청으로 보류. 임의로 재개하지 않는다.
- **스킵 버튼의 실제 게임 화면 재확인:** ISO/DLC 자산은 수정됐지만 마지막 관련 인계 기준
  런타임 확인 완료를 주장할 근거는 없다.

## 6. PPSSPP와 보존해야 할 데이터

설치된 DLC 폴더:
`C:\Users\OXP2\Documents\PPSSPP\PSP\GAME\ULJS00183`

엔딩 번역 DLC 18개를 설치하고 매니페스트와 대조했다. `PARAM.PBP`는 유지했다.
교체 전 19개 파일은 아래 폴더에 백업돼 있다.

`C:\Emul\Switch\패치유틸.xdeltaUI\D2DHD_kr\save_backups\dlc_before_endings_20260906`

이전 스킵 수정 전 백업 `save_backups/dlc_before_skip_20260906`도 보존한다.
실제 일반 세이브와 상태 저장, 원본 DLC, 번역 소스, 빌드 도구는 삭제하지 않는다.

엔딩 재생을 시도할 때 확인한 일반 세이브는 1장/5장 진행 상태였고 상태 저장 1~4번은
의회 화면이었다. 제공 ZIP도 5장 세이브다. 사용자는 엔딩 직전 세이브가 없다고 답했다.
해당 실행 확인 시 화면 조작이 Esc로 중단됐고, 이후 사용자가 검증 중단을 명시했다.
지금 PPSSPP가 실행 중인지 여부는 이 문서에서 단정하지 않는다.

## 7. 후속 담당자가 볼 소스와 재빌드 절차

- `work/tr_endings.py`: 직접 작성한 엔딩 번역. 기존 용어와 말투를 유지한다.
- `tools/audit_ending_assets.py`: 정확한 ANM 이미지 판독 및 자산 목록 생성.
- `tools/build_endings.py`: 엔딩 이미지를 팔레트에 맞춰 컴파일하여 ISO에 반영.
- `tools/ending_narration.py`: 고정 바이트 길이와 타자 효과를 보존하는 나레이션 패치.
- `tools/build_jp.py`, `tools/build_dlc.py`: 본편/DLC 빌드 연결.
- `tools/verify_iso.py`, `tools/verify_dlc.py`: 정적 검사.
- `iso_quickpatch/D2IsoQuickPatch.cs`: 통합 패처 GUI/CLI와 DLC 세대별 원본/목표 해시.
- `tools/refresh_dlc_release.py`: 패처 EXE·구간 데이터·xdelta·체크섬·ZIP 생성 및 패키지 시험.

**명령은 향후 재빌드 요청을 받았을 때만 실행한다.** 전체 선행 절차는 프로젝트 README,
정확한 자산 오프셋과 주의점은 아래 엔딩 기술 핸드오프를 따른다.

```text
python tools/build_jp.py --iso
python tools/build_dlc.py
python tools/verify_iso.py
python tools/verify_dlc.py
# C#의 DLC 목표 해시를 새 build_dlc/manifest.json과 맞춘 뒤:
python tools/refresh_dlc_release.py --iso
```

`build_jp.py --iso`는 엔딩 이미지까지 반영한다. 나머지 기존 전체 빌드 단계는 README를
따라야 하며 위 명령만으로 모든 원본 추출/번역 준비를 대체할 수는 없다.
픽셀 보호 검사에서 알 수 없는 기존 수정값이 발견되면 검사를 지우거나 무조건 덮어쓰지 않는다.

사용한 Python:
`C:\Users\OXP2\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe`

작업 트리에는 기존 변경과 새 소스가 함께 있으며 커밋되지 않은 상태다.
`git reset --hard` 등으로 정리하지 않는다. 새 핸드오프/번역/도구가 Git에 아직 추가되지
않았을 수 있으므로 추후 커밋 요청 시 `git status`에서 누락 여부를 확인한다.
이번 문서 생성에서는 ISO, DLC, 패처 ZIP, 사용자 세이브를 변경하지 않았다.

## 8. 상세 기록

- [엔딩 기술 핸드오프](C:/Emul/Switch/패치유틸.xdeltaUI/D2DHD_kr/HANDOFF_ENDINGS_20260906.md)
- [누적 기술·실패 기록](C:/Emul/Switch/패치유틸.xdeltaUI/D2DHD_kr/HANDOFF.md)
- [프로젝트 README](C:/Emul/Switch/패치유틸.xdeltaUI/D2DHD_kr/README.md)

과거 문서의 상태와 충돌하면 현재 배포 해시와 사용자 검증 중단 결정은 이 문서를 우선한다.
