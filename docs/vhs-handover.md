# 📏 X-ray 자동 측정(VHS·VLAS) 개발 인수인계 — 다른 Claude 계정용 (먼저 읽기)

이 문서는 흉부 X-ray **VHS·VLAS 측정 프로그램과 자동화(자동 눈금·학습)** 개발의 전체 그림이에요. 먼저 루트 `CLAUDE.md`(일하는 방식·개인정보 규칙)를 읽고, 이 문서로 큰 그림을 잡은 뒤, 세부는 아래 문서를 보세요.
(작성: 2026-12-14. 이후 바뀐 것은 각 문서의 날짜·PR 번호로 확인하세요.)

| 세부 문서 | 내용 |
|---|---|
| `docs/vhs.md` | 측정 프로그램 현재 상황 — 쓰는 법, 되는 것, 알려진 문제, 기능별 변경 기록(PR 번호) |
| `docs/vhs-train.md` | GPU 학습 도구(`tools/vhs-train/`) 현재 상황·점수·알게 된 문제 |
| `docs/vhs-pacs-design.md` | 인투팍스 창·번호 인식 설계(A안 접음, B안 구현) |
| `docs/vhs-pacs-handover.md` | **인투팍스 창 읽기 부분만** 따로 모은 인수인계(구조·코드 위치·확인 못 한 것·안 될 때·다음 할 일) |
| `docs/app-features.md` | 앱 기능 목록(기능을 바꾸면 같은 PR에서 이 표도 고쳐요) |
| `docs/clinic-pacs-setup.md` | 진료실 PC에서 할 일 체크리스트(머지되어 있지 않으면 아래 "열려 있는 것" 참고) |

## 1. 사람과 목적
- **코드맨** = 수의사 팀 운영자(개발자 아님). 쉬운 한국어, 짧게, 전문용어 최소. **머지는 코드맨이 "머지"라고 할 때만**(오타 "모지"·"머집" 포함). PR 본문은 "왜 / 무엇을 / 테스트 / 확인 못 한 것 / 효과". 윈도우 PC·서버 PC·실제 인투팍스는 여기서 못 확인하므로 **확인 못 한 것은 솔직히** 쓴다.
- **목적**: 수의사가 흉부 X-ray에서 VHS(심장 크기를 척추 개수로 환산)·VLAS를 빠르고 일정하게 재게 하고, 확정된 측정(영상+점+값)을 서버 PC에 학습 자료로 쌓아 **자동 눈금·자동 측정을 점점 정확하게** 만든다.

## 2. 구성 요소 (어디에 뭐가 있나)
| 요소 | 파일 | 역할 |
|---|---|---|
| 케어 노트 📏 | `index.html`(`vhsShot`·`vhsPacs`·`vhsCrop`·`vhsAuto`·`vhsReadNo`·`vhsOpenW`·`vhsTitleNo`) | 인투팍스 화면 가져오기 → 영상 칸·번호 칸 자동 제안 → 측정 창 열기 |
| 측정 창 | `vhs.html`(단독 파일) | T4·긴 축·짧은 축·VLAS 점 찍기, 자동 눈금(`autoBoundaries`), 돋보기·천천히 모드, 서버 업로드(`vqSend`), 케어 노트로 값 보내기(`vinSend`) |
| 인투벳 버튼 프로그램 | `intovet/sbdock.cs`(= `intovet/setup.ps1` 안 C# 복사본, **둘을 똑같이 고쳐야 해요**) | 채팅창 자리 잡기, 측정 창 앞으로(`RaiseVhs`), 인투팍스 창을 `127.0.0.1:47831`로 내주기(`PacsServe`) |
| 서버 PC 보관소 | `lab/sb-lab.ps1`(`labx/<방>/vhsu/<id>` → `vhs\YYYYMM\<id>.jpg+.json`, `vhs\index.csv`) | 학습 자료 계속 보관. 환축번호는 저장하지 않고 가명 키(HMAC, 소금 파일 `%APPDATA%\songpabaro-lab\vhs-salt.txt`)만 |
| 학습 도구 | `tools/vhs-train/`(`vhs_data.py`·`train.py`·`train.bat`·`README.md`) | 노트북 GPU로 척추 경계 학습 + 앱 방식과 점수 비교 |
| 테스트 | `tests/vhs*_t.py`, `tests/README.md` | 대부분 Playwright + 가짜 Firebase/가짜 화면 공유(8123 서버 필요) |

## 3. 측정 흐름
1. 채팅창 📏 → (인투벳 버튼 프로그램이 깔린 PC) 프로그램이 인투팍스 창을 직접 찍어 줌 / (아니면) 모니터 전체 화면 공유.
2. `vhsAuto`가 영상 칸(초록)·번호 칸(노랑, 머리글 3줄)을 규칙으로 제안 → 코드맨이 확인(Enter)하거나 다시 드래그.
3. 번호: 창 제목의 숫자(`vhsTitleNo`) → 안 되면 글자 인식(`vhsReadNo`, 환축번호는 케어 노트 카드에 있는 숫자만 인정) → 아니면 "확인하세요" 표시.
4. 번호 머리글이 영상 칸에 걸치면 그 부분을 **검게 칠해서(`masked:true`)** 측정 창·서버로 보낸다.
5. 측정 창: T4(2점) → 긴 축·짧은 축 → VLAS → 자동 눈금이 척추 칸 수를 제안 → 사람이 눈금을 고쳐 **확정(`ticks.fixed`)**.
6. 저장 json: `points{t4,path,seed,spine,long,short,vlas}`, `counts`, `vhs`, `vlas`, `ticks{pts,period,conf,seeds,fixed}`, `pt{breed,bw,age}`, `masked`, `hash`, `work`, `cond` + 사진. 서버로는 `labx/<방>/vhsu/<id>`.

## 4. 자동 눈금 — 지금 앱 방식과 결과
- 규칙(`vhs.html` `autoBoundaries`, 경계 점이 없을 때): T4 선 따라 밝기 줄 → 자기상관으로 한 칸 간격 → 2배 간격 보정(조화) → **`ACAL=0.94`를 곱한 일정 간격 격자**. 사용자 버튼 "간격 좁게/넓게"(한 번 1%, Shift 0.2%).
- 개 9건(정답=사람이 확정한 눈금)에서 평균 VHS 오차 **0.46 v**(최대 1.2 v). 이전 1.07 v. 9건으로 맞춘 보정값이라 **고양이·다른 영상에는 안 맞을 수 있어요**.
- 같은 환경에서 `tests/vhseval_real_t.py`(`VHS_SAMPLES=폴더`)로 다시 잴 수 있다.

## 5. GPU 학습 — 지금까지의 결론(`docs/vhs-train.md`)
- 학습 방식 결과(개 9건, 한 건씩 빼고 시험, 씨앗 3개): **1차원 신경망 + "봉우리에 붙이고 빈 곳 채우기" 평균 0.19 v**(앱 0.46 v, 경계 맞춤률 67%→94%). 단 **9건뿐**이고, 경계 만드는 방식을 정할 때 그중 3건을 보고 바꿔서 점수가 부풀었을 수 있다 → **새 영상으로 다시 재야 진짜**.
- 교훈: ① 파이썬 기준선은 앱의 중심선(`spPath`/`spTv`/`atP`)·구간 길이(`N`)를 그대로 옮겨야 앱과 같은 점수가 나온다(처음엔 0.67 v로 틀렸다). ② 정답은 `points.seed`가 아니라 **`ticks.pts`**(앱이 채운 경계 포함). ③ 사람 눈금은 간격이 점점 커져서 "정해진 격자"가 어긋난다.
- **띠 모델(미리 학습된 ResNet18 + 간격 예측)은 이 컨테이너에서 가중치를 못 받아 제대로 못 돌렸다**(노트북 필요). **노트북 GPU(RTX 4070)·윈도우 `train.bat`은 한 번도 실행 못 했다.** (2026-12-21 갱신: 노트북에는 `train.bat`과 별개인 자체 학습 도구가 있고 GPU 학습을 이미 했다. 후보 모델 비교 결과는 `docs/vhs-ai-app.md`.)
- **학습한 모델은 케어 노트 앱(`vhs.html`)에는 들어 있지 않다.** (2026-12-21 갱신: 노트북 독립 프로그램 `VHS_AI`는 ONNX 모델을 이미 쓴다 → `docs/vhs-ai-app.md`.) 지금 병원 앱은 규칙 방식이다. 모델을 앱(`vhs.html`)에 넣으려면 점수 확인 → 새 영상 재검증 → 브라우저·병원 PC(GPU 없음)에서 돌릴 크기로 변환(ONNX 저장만 만들어 둠)이 필요하다.
- 요구 자료량(추정): 개 50건부터 비교 의미, 200건 이상에서 쓸 만함. 고양이는 0건(따로 모아야 함).

- 학습 모델을 앱에 넣을 수 있는지, 규칙만 고쳐서 따라갈 수 있는지 검토한 결과: `docs/vhs-model-in-app.md`

## 6. 병원 환경(코드맨이 알려 준 사실, 2026-12-14)
- 인투팍스 창에 **동물번호가 적혀 있고**, 영상을 열 때마다 **새 창**이 뜬다. 보통 화면 중간쯤 창, 옮길 수 있고 **전체화면**으로 쓰기도 한다. 모니터 1대·2대 PC가 섞여 있고 **진료실은 2대**, VHS는 보통 **진료실에서만** 한다. 접수실은 구성이 비슷하다.
- 창 하나만 공유(`getDisplayMedia` window)는 새 창마다 공유가 끊겨 **쓸 수 없어서 접었다**(브랜치 `claude/vhswin-design-1797267663`, 머지 안 함).
- 노트북(집, RTX 4070)에서 학습, 자료는 서버 PC `vhs` 폴더를 **USB로 복사**(환자 사진이라 인터넷에 올리지 않기). 접수실은 Remote Control 연결이 한때 안 됐고, 이 세션에서는 서버 PC·접수실에 닿지 못했다.

## 7. 아직 확인 못 한 것 (윈도우·실제 병원에서만 알 수 있어요)
1. **PR 128(인투팍스 창 전달)**: 창 제목에 `PACS`/`팍스`가 있는지, `PrintWindow`로 뷰어가 까맣게 안 나오는지, 모니터 2대·배율, 크롬 "다른 앱 접근 허용" 창, 방화벽. 진료실에서 `dock-diag.txt`("인투팍스 창: 찾음/못 찾음")·`dock.log`로 확인 중(코드맨이 출근하는 날).
2. **Firebase 규칙**: `labx/$room`의 자식 규칙이 `labx/<방>/vhsu`를 막아서(자식에 `n` 필요) 별도 `vhsu` 규칙 추가가 필요했다. 코드맨이 콘솔에서 게시했는지 **확인 안 됨**(측정 창 "서버 PC로 보낸 자료… 대기 N건"으로 확인).
3. 서버 PC `sb-lab.ps1`이 Windows PowerShell 5.1에서 `vhs` 폴더에 자료를 쌓는지(건수·파일).
4. 실제 인투팍스 전체화면·다른 해상도에서 `vhsAuto`(영상 칸·번호 칸 규칙)가 맞는지 — 캡처 1장으로 맞춘 규칙이다.
5. 마우스 천천히 모드의 실제 사용감, 폰·S펜 느낌.
6. 고양이 데이터로 `ACAL` 일반화.

## 8. 열려 있는 것(브랜치·PR)
- `claude/clinicpacs-doc-1797289004` — `docs/clinic-pacs-setup.md`(진료실 체크리스트), **머지 대기**.
- `claude/vhswin-design-1797267663` — 창 공유 방식(접음). 머지하지 않는다.
- 그 밖의 오래된 브랜치(`liftfix*`, `fcbot*` 등)는 의도적으로 머지하지 않았다. 새 작업은 항상 `origin/main`에서 새 브랜치 `claude/<주제>-<번호>`로 시작한다.
- 열린 PR은 `gh api repos/songpabaro-care/songpabaro-care/pulls`로 먼저 확인.

## 9. 다음에 할 일 (권장 순서)
1. 진료실에서 PR 128 확인 결과를 받는다 → 안 되면 `dock-diag.txt`/`dock.log`를 보고 고친다(`pacs-title.txt`로 제목 글자 지정 등).
2. 노트북에서 `tools\vhs-train\train.bat <vhs 폴더>` 첫 실행 → 점수표(앱 / 1차원 / 띠)를 받는다 → **새 영상(학습에 안 쓴 것)으로 재검증**.
3. 점수가 앱 방식보다 확실히 좋으면 모델을 브라우저에서 돌리는 방법을 설계한다(작게·GPU 없이). 지금 앱 규칙은 안전장치로 남긴다.
4. 측정 창에서 확정한 자료를 계속 쌓는다(개·고양이 따로, 골고루). 고양이는 `ACAL`을 따로 본다.
5. 영상 칸·번호 칸 자동 추천이 틀리는 사진을 모아 두었다가, 많으면 YOLO 계열 물체 찾기(노트북 GPU) 검토. 틀리는 사진을 저장하는 기능(가린 사진 + 확정한 네모)은 아직 없다.
6. (선택) 인투팍스 영상 영역이 윈도우 하위 창이면 프로그램이 위치를 직접 읽을 수 있다 → 진단에 하위 창 목록을 찍어 확인.

## 10. 지켜야 할 규칙 (요약, 자세한 건 `CLAUDE.md`)
- 저장소에 **절대 넣지 말 것**: 환자 정보(이름·번호·보호자), 환자 X-ray·측정 자료·학습한 모델 파일(`tools/vhs-train/.gitignore`가 막음), 소금 파일·토큰·Firebase 키, 실제 인투벳/인투팍스 캡처. 원장·수의사 이름도 코드에 쓰지 않는다(공개 GitHub Pages).
- 앱(`index.html`)을 바꾸는 PR은 맨 아래 `<span id="appv">버전 월/일 시:분</span>`을 같이 올린다(`vhs.html`·문서만 바꾸면 불필요). 기능을 만들거나 바꾸면 `docs/app-features.md`도 같은 PR에서.
- `intovet/sbdock.cs`와 `intovet/setup.ps1`의 C#은 같게 유지(검사: `setup.ps1` 안 `$src2` 내용 == `sbdock.cs`). C# 5·Windows PowerShell 5.1 기준(문자열 보간·`?.` 금지). 리눅스에서는 `mcs -langversion:5`(+가짜 `System.Drawing`)·PowerShell 7 `Parser::ParseFile`로 문법만 검사 가능.
- 테스트: `mkdir -p /tmp/srv && cp index.html vhs.html /tmp/srv/ && (cd /tmp/srv && python3 -m http.server 8123 &)` 후 `python3 tests/<파일>_t.py`, 끝에 `errors []`/`bad []`. 학습 도구는 `python3 tests/vhstrain_t.py`(torch가 있으면 학습 몇 걸음까지).
- 머지 절차(관례): `git fetch` → 브랜치에 `origin/main` 병합(충돌은 문서는 양쪽 유지, 코드는 신중히) → push → PR(`gh api repos/songpabaro-care/songpabaro-care/pulls`) → `mergeable_state`가 `clean`이 되면 `merge_method=squash`. PR 끝에 `🤖 Generated with [Claude Code](https://claude.com/claude-code)` 줄.

## 11. PR 연표 (이번 개발 흐름, 앞부분은 `git log`로)
101·103 영상·번호 칸 자동 제안 / 105 `docs/vhs.md` / 109 방 코드 누락으로 "승인이 이 크롬에 없어요" 수정 / 110·113 🐢 천천히 모드 / 111·115 측정 창 앞으로(새 창 → 옛 창 닫기) / 112 선·눈금 방향 부드럽게 / 116 자동 눈금 간격(조화 보정, 좁게/넓게 버튼) / 117 실제 9건으로 눈금 보정(`ACAL`, `vhseval_real_t.py`) / 118 측정 창이 인투벳 뒤로 갈 때 프로그램이 앞으로(`RaiseVhs`) / 119·120 간격 버튼 더 잘게(1%, Shift 0.2%) / 126·127 GPU 학습 도구 / 128 프로그램이 인투팍스 창을 직접 찍어 전달.
