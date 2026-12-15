# 🪟 인투팍스 창 읽기(화면 가져오기) 인수인계

다른 Claude 계정이 이 부분만 이어서 작업할 수 있게 쓴 문서예요. 전체 그림은 `docs/vhs-handover.md`, 쓰는 법은 `docs/vhs.md`, 설계 기록은 `docs/vhs-pacs-design.md`, 진료실에서 할 일은 `docs/clinic-pacs-setup.md`(머지 대기 브랜치일 수 있어요)에 있어요.
**"(확인 못 함)"은 리눅스 컨테이너에서 확인할 수 없고 윈도우 진료실에서만 알 수 있는 거예요.**

## 1. 풀려는 문제
- 케어 노트 채팅창의 📏를 누르면 **인투팍스의 X-ray 영상**을 가져와서 측정 창(`vhs.html`)에 띄워야 해요.
- 현실: 영상을 열 때마다 **인투팍스가 새 창**으로 떠요. 창은 중간쯤 크기가 기본인데 사용 중에 옮기거나 **전체화면**으로 써요. 모니터는 1대인 곳도 2대인 곳도 있고, **진료실은 2대**예요. VHS는 보통 진료실에서만 해요.
- 창 제목에 **동물번호**가 적혀 있어서, 번호도 같이 읽으면 환자 카드가 자동으로 맞아요.

## 2. 시도한 방식과 결론
| 방식 | 결과 |
|---|---|
| 모니터 전체 화면 공유(`RXST`/`rxsGrab`) + 영역 자르기(`vhsCrop`) + 규칙 자동 제안(`vhsAuto`) | **지금도 쓰는 기본(대체) 방식.** 창이 옮겨지면 엉뚱한 곳을 읽을 수 있어요. |
| A안: 브라우저 "창 공유"로 인투팍스 창만 | **접음.** 영상마다 새 창이라 공유가 매번 끊겨요. 브랜치 `claude/vhswin-design-1797267663`(머지 안 함, 일부러). |
| **B안(구현·머지, PR 128)**: 인투벳 버튼 프로그램(`sbdock`)이 인투팍스 창을 직접 찍어 `127.0.0.1:47831`로 내줌 | 현재 방식. **윈도우 실사용 확인 못 함.** |

## 3. 지금 구조 (PR 128)
```
인투팍스 창 ──(PrintWindow, 까맣게 나오면 화면 복사)──> sbdock(진료실 PC, 127.0.0.1:47831)
                                                  ├ GET /pacs.json  {found,title,left,top,width,height}
                                                  └ GET /pacs.png   창 사진
케어 노트 vhsShot() → vhsPacs()가 위 주소를 먼저 시도
   ├ 성공: 창 사진 + 창 제목의 번호(vhsTitleNo) → 자르기 화면 맨 위에 "🪟 인투팍스 창을 바로 가져왔어요"
   └ 실패/없음: 예전 방식(모니터 화면 공유)으로 돌아감
```

### 코드 위치
- `index.html`: `const VPACS="http://127.0.0.1:47831"`, `vhsPacs()`(pacs.json 1.5초 안에 못 받으면 포기 → pacs.png를 캔버스로, `window.__vhsTitle`·`window.__vhsPacsOn` 설정), `vhsTitleNo`(제목의 번호 → 돌봄/검진 카드와 `ckKey`로 맞춤), `vhsShot`, `vhsCrop`, `vhsAuto`, `vhsReadNo`(번호 칸 글자 인식, 제목에서 못 읽을 때 대신), `vhsOpenW`. 끄는 법: `localStorage vhsPacs = "off"`.
- `intovet/sbdock.cs` ≡ `intovet/setup.ps1` 안의 `$src2 = @'…'@`(**둘을 똑같이 고쳐야 해요**, 둘이 같은지 확인하는 방법은 아래 6번). C# 5 문법만 써요(`Add-Type`이 컴파일, `-ReferencedAssemblies System.Drawing`).
  - `FindPacs`(창 찾기), `Grab`(사진), `PacsServe`/`PacsHandle`(`TcpListener` 127.0.0.1:47831).
  - 보안: `Origin`이 `https://songpabaro-care.github.io`이거나 없을 때만 허용, 그 밖에는 403. `OPTIONS`에는 `Access-Control-Allow-Private-Network: true`로 답해요(크롬 로컬 네트워크 허용).
  - 사진: `PrintWindow`(플래그 2), 영상이 까맣게 나오면 `CopyFromScreen`으로 대체.
  - 창 찾는 글자: `pacs-title.txt`(없으면 기본 "PACS","팍스"), 끄기: `pacs-off.flag`.
  - 기록: `dock.log`("인투팍스 창 전달 서버 켬 127.0.0.1:47831", "인투팍스 창 전달 print|screen NNKB"), `dock-diag.txt`("인투팍스 창: 찾음/못 찾음", 제목 숫자는 `#`로 가림). 폴더 `%LOCALAPPDATA%\songpabaro-intovet`.
  - `RaiseVhs`(PR 118): 새로 연 "VLAS 측정" 크롬 창을 3초 동안 앞으로 올려요(인투벳 뒤로 숨는 문제).
- 설치: 설정 → 🖥 이 PC에 설치할 파일 → 용도 **진료실** → ⬇ 인투벳 버튼 → `songpabaro-intovet-install.bat`(다시 실행하면 갱신).
- 테스트: `tests/vhspacs_t.py`(가짜 도구를 요청 가로채기로 흉내: 도구 있음/없음/창 없음), 같이 보는 회귀: `vhsmask_t`, `vhsno_t`, `vhsautosel_t`, `vhsfront_t`, `rxscan_screen_t`. 실행법은 `CLAUDE.md`의 "테스트 실행".

## 4. 확인 못 한 것 (진료실에서 코드맨이 확인할 차례)
1. 인투팍스 창 제목에 `PACS`/`팍스`가 실제로 있는지(없으면 `pacs-title.txt`로 고정 글자 지정).
2. `PrintWindow`가 영상 부분을 까맣게 찍지 않는지(까맣게 나오면 `dock.log`에 `screen`).
3. 모니터 2대·화면 배율(DPI)이 다를 때 창 위치/사진 크기.
4. 크롬의 "이 기기의 다른 앱에 접근" 허용 창이 뜨는지, 허용하면 되는지.
5. 방화벽 경고.
6. Windows PowerShell 5.1에서 `setup.ps1` 컴파일/실행(여기서는 PowerShell 7 문법 검사와 mono 컴파일만 했어요).
7. 영상 위쪽 가림(마스킹)과 번호 칸 규칙(`vhsAuto`)이 실제 전체화면·다른 해상도에서 맞는지(캡처 1장으로 맞춘 규칙).

## 5. 안 될 때 보는 순서
1. 📏를 눌렀을 때 "🪟 인투팍스 창을 바로 가져왔어요"가 안 뜨고 화면 공유 선택이 뜨면 → `dock-diag.txt`의 "인투팍스 창" 줄.
2. "못 찾음" → 창 제목 고정 글자를 `pacs-title.txt`에(한 줄에 하나).
3. `dock.log`에 서버 켬 줄이 없으면 → 프로그램이 안 떠 있거나 구버전(진료실 PC에 인투벳 버튼 재설치).
4. 사진이 까맣다 → `screen`으로 바뀌는지 확인, 그래도 까맣게 나오면 창을 가리는 다른 창이 있는지.
5. 임시로 끄기 → `pacs-off.flag` 빈 파일 생성(지우면 켜짐).
결과는 코드맨에게 받을 때 **환자 이름·번호는 가려서** 받아요.

## 6. 작업할 때 지킬 점
- 머지는 코드맨이 "머지"라고 할 때만. 앱(`index.html`)을 바꾸면 맨 아래 `<span id="appv">` 버전도 올리고, `docs/app-features.md`·`tests/README.md`도 같이 고쳐요.
- `sbdock.cs`와 `setup.ps1` 안 복사본이 같은지 확인: `setup.ps1`의 `$src2` 블록과 `sbdock.cs`를 비교(지금은 같아요).
- 컴파일 검사(리눅스): mono의 `mcs -langversion:5`는 `System.Drawing`이 없어서 가짜 라이브러리로 컴파일만 확인해요. 윈도우 API는 못 돌려요. HTTP 동작(OPTIONS 204, 남의 Origin 403)은 mono로 exe를 띄워 확인했어요.
- 저장소에 **절대 넣지 말 것**: 환자 정보, 실제 인투팍스/인투벳 캡처, 환자 X-ray, 측정 자료, 학습한 모델 파일, 토큰·키. 의사/원장 이름도 코드에 쓰지 않아요(공개 GitHub Pages).

## 7. 다음에 할 만한 것 (코드맨 결과에 따라)
1. 진료실 확인 결과 받기 → 안 되면 위 5번대로 `pacs-title.txt` 또는 코드 수정.
2. 창 안에서 **영상 영역이 하위 창**이면, 진단(`dock-diag.txt`)에 하위 창 목록을 찍게 해서 영상 위치를 직접 읽기(규칙 자동 제안 의존도를 줄여요). **아직 안 만들었어요.**
3. 규칙으로 영상 칸을 못 찾는 화면이 쌓이면: 마스킹한 화면 사진 + 사람이 확인한 영상 칸/번호 칸 박스를 모아 **객체 검출 모델(YOLO 계열 등)을 학습**하는 방법(30~100장 목표). **저장 기능도 아직 안 만들었어요.** 환자 글자는 지워서 저장하는 규칙이 먼저예요. 근거 조사 자료: arxiv 2408.03507, arxiv 2607.19907, Ultralytics 미세조정 안내, Microsoft OmniParser.
4. 접수실은 필요 없다고 코드맨이 말했어요(진료실만). 설치 안 한 PC는 예전 방식 그대로 돼요.
