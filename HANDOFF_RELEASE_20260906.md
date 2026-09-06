# 디스가이아 2 PSP 한글 패치 — 최종 배포 핸드오프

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
