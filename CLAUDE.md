# 송파바로 케어 노트 — Claude 인수인계 (먼저 읽기)

짧은 규칙만 모은 문서예요. **처음 맡았으면 이 파일 다음에 `docs/handoff.md`(전체 인수인계) 1~6장을 읽어요.** 나머지 문서는 맡은 일에 맞는 것만 열어요.
"(확인 필요)"는 저장소만으로 확인하지 못한 내용이니 코드맨에게 물어보세요.

## 일하는 방식 (가장 중요)
- 사용자 **코드맨**은 개발자가 아니라 **수의사 팀 운영자**예요. 쉬운 한국어, 짧은 설명, 전문용어 최소로 답하세요.
- **머지는 코드맨이 "머지"라고 말했을 때만** 해요. PR은 올리되 스스로 머지하지 않아요.
- 변경은 PR로 올려요. PR 제목 앞에 이모지·한글 요약, 본문에 "왜 / 무엇을 / 테스트 / 효과"를 적는 게 지금까지의 방식이에요.
- 확인하지 못한 것(특히 서버 PC에서 실제로 도는 것)은 "확인 못 했다"고 솔직히 쓰세요. 머지 뒤 서버 PC 로그에서 볼 문구를 PR에 적어 주면 코드맨이 확인해요.
- **앱(`index.html`)을 바꾸는 PR은 맨 아래 `<span id="appv">버전 월/일 시:분</span>`도 같이 올려요.** 화면에 보이는 버전 글자예요(손으로 올려요). 파란 "새 버전" 배너는 이 글자나 앱 코드(`<script>`)가 바뀌면 떠요(12/22부터). CSS·HTML만 바꾼 PR은 글자를 올려야 떠요.
- **절대 넣지 말 것**: 환자 정보(이름·전화·보호자), 비밀번호·토큰·Firebase 키·인증 파일, 실제 인투벳 캡처. 테스트 샘플도 저장소 밖에 둬요.

## 한눈에 보는 구조
| 무엇 | 어디 |
|---|---|
| 앱 본체 | `index.html` 한 파일(약 1.8MB, JS·CSS 모두 안에). GitHub Pages(`songpabaro-care.github.io/songpabaro-care/`)로 배포, `sw.js`가 앱 캐시 |
| 다른 화면 | `chat.html`, `munjin.html`(문진), `report.html`(보호자 결과지), `cam.html`(📸 케어 사진 가벼운 화면 · 따로 설치하는 `care-photo` 저장소가 띄움), `vhs.html`(📏 X-ray 측정 창) |
| 데이터 | Firebase Realtime DB 한 방(`rooms/<방>`), REST + SSE로 접속(SDK 안 씀). 방 밖 임시 칸 `labx/<방>`도 씀(여기 쓰는 응답엔 자식 `n` 필수, 규칙 때문) |
| 서버 PC 보관소 | `lab/sb-lab.ps1` (검사·검진·퇴원·휴지통 큰 항목·사진 보관). 설치는 `lab/install.bat`, 설명은 `lab/설명.txt` · 병원 와이파이로 사진·동영상·처방을 바로 받는 문은 따로 도는 `lab/sb-recv.ps1` |
| 처방전 읽기 | `rx/sb-rx.ps1` (인투벳→단말기 COM 선을 엿보는 포트에서 처방전 글자를 약·용량으로 나눠 기록 · 읽기만 · 보호자 이름은 가운데 가림·동물 이름은 카드/사진 이름용으로 남김 · 설명 `rx/설명.txt`) |
| LIS 프로그램 | `lis/sb-lis.ps1` (검사 장비 결과를 방에 올리고 방 전체 백업) |
| 인투벳 쪽 | `intovet/` (PowerShell·C# 도구), `intolink/ext/` (크롬 확장 프로그램: 인투링크 화면에서 입원·호텔·외래 명단을 읽어 케어 노트와 맞춤. `correct.js`=🔄 맞추기, `realsync.js`=3분 자동 연동 — 확장 5.1부터 꺼짐) |
| PC 자동 시작 | `startup/songpabaro-care-startup.bat` (크롬으로 앱을 띄우는 바로가기 설치) |
| 🎤 받아쓰기 | `index.html`의 `dictate()` (처치 메모·검진 소견 칸, 브라우저 음성인식, 글자만 칸에 넣고 사람이 확인 뒤 저장) · 설명 `docs/features.md` |
| 테스트 | `tests/*_t.py`, 목록과 설명은 `tests/README.md` |

배포: main에 머지되면 GitHub Pages가 새 버전을 내놓아요. 앱은 새 버전이 뜨면 배너로 알려요. **병원 PC 프로그램(`.ps1`)도 github.io에서 1시간마다 스스로 새 파일을 받아 다시 시작**해요(그래서 머지 뒤 최대 1시간 걸려요).

## 테스트 실행
PR마다 GitHub Actions가 전체 테스트를 자동으로 돌려요(`bash tests/run_all.sh`, 설명 `docs/ci.md`). 아래는 손으로 하나씩 돌릴 때예요.
```
mkdir -p /tmp/srv && cp index.html /tmp/srv/ && (cd /tmp/srv && python3 -m http.server 8123 &)
python3 tests/<파일>_t.py
```
- Playwright + 크롬이 필요하고, 가짜 Firebase(메모리)를 써서 실제 DB에는 안 닿아요. 끝에 `errors []`가 나와야 해요.
- 일부 테스트는 저장소 폴더에서 서버를 띄우는 것(`tests/README.md`의 "python3 -m http.server 8123 후 실행" 표시)이에요.
- 글자 인식(echo_t, rxscan_auto_t)은 `tesseract.js`가 필요해요. 인터넷이 막히면 `tests/README.md`의 npm 안내를 따르세요.
- `rxscan_real_t.py`는 실제 인투벳 캡처(환자 정보)라 저장소 밖 `RXS_SAMPLES` 폴더가 있어야 해요. 없으면 돌릴 수 없어요.
- **테스트 기준선 (2026-12-25, PR 265까지)**: 통과 187 · 실패 0 · 알려진 실패 1(`ua_inline_t`). 클라우드에서 준비하고 돌리는 명령은 `docs/handoff.md` 12-4에 있어요(12/25에 그대로 돌려 확인). 고칠 때는 관련된 것만 골라 `bash tests/run_all.sh 4 <이름>_t`로 돌리고, 전체는 PR의 자동 테스트에 맡기면 돼요.
- `recv_t`·`rxdoor_t`·`rxstock_t`는 동시에 돌리면 하나가 실패해요(같은 프로그램을 한 번에 하나만 켤 수 있어서). 하나씩 돌려요.
- 검진 화면을 여는 테스트는 빠른검진 파트 고르기 화면이 먼저 떠서 `[data-act=pqall]`을 눌러 건너뛰어요.
- 서버 PC 프로그램(`.ps1`)은 서버 PC의 **Windows PowerShell 5.1**에서 돌아가요. 여기(리눅스)에선 PowerShell 7로 문법 검사만 가능하고 5.1 동작은 못 확인해요. PR #56처럼 5.1에서만 생기는 문제가 있으니 JSON·객체 처리는 단순한 문자열 이어붙이기를 선호해요.

## 더 자세한 문서
- `docs/handoff.md` — **전체 인수인계(2026-12-25 기준)**: 일하는 법·절대 규칙·지금 켜진 것과 꺼진 것·이어갈 일·코드 지도·데이터 칸·병원 PC 설정과 로그·테스트 명령·문제가 생기면. 상태가 바뀌면 같은 PR에서 6장을 고쳐요
- `docs/app-features.md` — **차트보조앱 기능 목록(표)**. 코드맨과 같이 쓰는 저장소라 모두가 같은 목록을 보도록, **기능을 만들거나 바꾸면 같은 PR에서 이 표도 고쳐요**
- `docs/traffic.md` — 트래픽 점검 결과, 방 데이터 줄이기(PR 43~45), 방에 두면 안 되는 것
- `docs/rx-hardware.md` — **🔌 처방 엿보기 배선 안내서**(COM3 선에서 3번·5번 핀만 새 USB 변환기로)
- `docs/server-pc.md` — 서버 PC 구성, 폴더, 로그, 백업, 한계
- `docs/features.md` — 처방 용량 스캐너, 환축 사진(📷 서버 PC 24시간 임시 보관, 한 장씩 복사·파일 저장·공유 폴더 `이름_번호`)의 설계와 개인정보 규칙
- `docs/vhs-handover.md` — **📏 X-ray 자동 측정(VHS·VLAS) 개발 전체 인수인계**(먼저 읽기: 구성·흐름·결과·못 확인한 것·다음 할 일)
- `docs/vhs.md` — **📏 VHS·VLAS 측정 프로그램 현재 상황**(쓰는 법, 되는 것, 알려진 문제, 앞으로 할 일)
- `docs/vhs-t4-rule.md` — **📐 T4(4번째 흉추) 찾는 법 측정 규칙**(초안, 기준 수의사 확인 전 · 측정 창 안내와 앞으로의 T4 자동 제안 기준)
- `docs/vhs-ai-app.md` — **🤖 노트북 `VHS_AI`(AI가 먼저 점 찍는 프로그램) 인수인계**(두 계정이 같이 쓰는 작업 기록 포함, VHS 작업 이어받을 때 먼저 읽기)
- `docs/vhs-train.md` — **🧠 척추 경계 GPU 학습 도구 현재 상황**(되는 것·안 되는 것·알게 된 문제·다음 할 일)
- `docs/ci.md` — **PR마다 자동 테스트(GitHub Actions)와 안전한 자동 머지(문서·테스트만, 기본 꺼짐)**
- `docs/status.md` — 예전(12/11~24) 문제 기록. 지금 상태는 `docs/handoff.md` 6장

## 새 Claude 계정에서 시작하는 법
1. 이 저장소를 연결하고 `CLAUDE.md`와 `docs/handoff.md`를 읽게 해요.
2. 프로젝트 메모(이전 계정의 대화 기억)는 따로 넘어오지 않아요. 필요한 사실은 `docs/handoff.md`에 옮겨 뒀어요.
3. 일을 시작하기 전에 열린 PR(`gh api repos/songpabaro-care/songpabaro-care/pulls`)을 확인해요.
