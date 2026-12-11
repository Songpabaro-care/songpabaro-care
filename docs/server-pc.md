# 서버 PC 구성

병원의 한 대 PC(윈도우)에서 `lab/sb-lab.ps1`이 조용히 돌며 케어 노트의 무거운 기록을 대신 보관해요. 인투벳·LIS 프로그램과 그 DB에는 아무것도 하지 않아요.

## 폴더 (`C:\songpabaro-lab\` 아래)
| 폴더 | 내용 |
|---|---|
| `data` | 혈액 검사(LIS) 수치, 동물번호별 `번호.json`. 처음 켤 때 LIS 백업(최근 30일)에서 채움 |
| `checkup` | 건강검진 기록 `번호\날짜.json`, `index.json`, `추세.csv` |
| `data-backup` | 하루 한 번 보관소 백업 zip(30일 보관, 혈액+검진) |
| `discharge` | 퇴원 기록 전체 14일 보관 |
| `photo` | 환축 사진 `번호\ID.jpg`, **24시간 뒤 자동 삭제**. 환자 사진이라 백업·zip에 넣지 않음 |
| `run.bat` / `stop.bat` | 켜기 / 끄기 (다시 켜기는 `install.bat`) |

로그: `%APPDATA%\songpabaro-lab\log.txt` (진단은 `lab/diag.bat`). 승인 정보(`auth.json`)도 `%APPDATA%\songpabaro-lab\`에 있어요 — 비밀이므로 저장소·채팅에 올리지 마세요.

## 동작
- 시작할 때 코드가 `🔐 기기 관리`에서 원장님 폰의 승인을 받아야 해요(코드 6자리).
- 방의 요청 칸을 계속 지켜봐요: `ckq`(검진), `disq`(퇴원), `dpu`/`dpq`(사진), `labreq`(받기 요청 → 응답은 `labx`).
- 한 시간마다: 오래된 것 정리, 하루 백업, 새 버전 확인(`https://songpabaro-care.github.io/songpabaro-care/lab/sb-lab.ps1`) → 있으면 받아 다시 시작.
- 로그에서 볼 만한 문구: `🏥 퇴원 기록 보관`, `🗂 방에 있던 옛 지난 검진 요약 N마리를…`, `📤 #번호 사진 N장 올림`, 사진 실패는 `사진 요청 처리 실패`.

## 백업 복사 (2026-12-11 구성)
- 예약 작업이 **매일 22:00**에 `sync-backup.ps1`로 보관소 백업을 **공용 폴더**와 **`E:\송파바로백업`**(다른 물리 디스크)에 복사해요.
- `sync-backup.ps1`은 이 저장소에 **없어요**(서버 PC에만 있는 것으로 보여요, 확인 필요). 복사 대상·남은 한계(예: 같은 건물 안 복사본뿐인지)는 코드맨에게 확인하세요.

## 개발할 때 주의
- 서버 PC는 **Windows PowerShell 5.1**이에요. 리눅스에서는 PowerShell 7로만 문법·함수 모양을 확인할 수 있어서, 5.1 전용 문제는 서버 PC에서만 드러나요.
  - 예: PR #55에서 값을 `[string]`·Dictionary로 바꿨는데도 `JavaScriptSerializer`가 `PSParameterizedProperty 순환 참조` 오류를 냈어요. PowerShell이 객체를 감싸서 생기는 일이라, 사진 응답은 JSON 글자를 직접 이어 붙이는 방식으로 바꾸는 중이에요(PR #56).
- 스크립트를 고치면 머지 후 최대 1시간 뒤 서버 PC에 적용돼요. 로그에서 새 문구가 뜨는지 코드맨에게 확인을 부탁하세요.
- `lab/songpabaro-lab.zip`, `songpabaro-lab-setup.bat`은 설치용 묶음이에요. 스크립트를 바꿀 때 zip도 갱신해야 하는지는 (확인 필요).
