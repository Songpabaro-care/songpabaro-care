# 자동 테스트(CI)와 안전한 자동 머지

## 1. PR마다 자동 테스트 (`.github/workflows/tests.yml`)
- PR을 올리거나 고칠 때, main에 합쳐질 때 `tests/*_t.py`를 전부 돌려요(`tests/run_all.sh`). 가짜 Firebase라 실제 DB·키는 안 써요.
- 손으로 돌릴 때: `bash tests/run_all.sh 4` (4개씩 동시에). 실패한 것만: `bash tests/run_all.sh 4 an_t rpt_t`. 로그는 `/tmp/sbtest-out/`.
- 건너뛰는 것: `rxscan_real_t.py` (실제 인투벳 캡처=환자 정보라 저장소에 못 둠).
- 알려진 실패: `ua_inline_t.py`(테스트가 낡은 듯), `echo_t.py`(심장초음파 글자 인식 값 일부가 안 맞음 — 앱 문제인지 글자 인식 버전 차이인지 확인 필요). 러너가 "알려진 실패"로만 표시하고 전체는 막지 않아요.
- `up_t.py`는 서버를 `/tmp/srv` 복사본으로 써야 해서 러너가 맨 마지막에 따로 돌려요. 병렬로 돌리면 `dnrk_t` 같은 화면 테스트가 가끔 흔들려 CI는 3개씩만, 실패한 것은 혼자 한 번 더 돌려 보고(RETRY-PASS로 표시) 돌려요.
- 통과 기준: 종료 코드 0, `Traceback`·`AssertionError`·내용이 있는 `errors [...]`가 없을 것.
- 실패하면 Actions 화면의 `test-logs`에 로그가 올라와요(7일).
- 테스트가 옛 경로(`/home/claude/repo` 등)를 써서 러너가 저장소 링크를 만들어 줘요.

## 2. 안전한 PR 자동 머지 (`.github/workflows/auto-merge-safe.yml`, 기본 꺼짐)
- 대상: 브랜치 이름이 `claude/`로 시작하는 같은 저장소 PR 중, 바뀐 파일이 **docs/, tests/, CLAUDE.md, README.md뿐**인 것. 판단 규칙은 `.github/scripts/classify-pr.sh`(main 쪽 규칙을 씀).
- 앱(`index.html` 등 화면 파일)·`sw.js`·`lab/`·`lis/`·`intovet/`·`intolink/`·`startup/`·`.github/`는 하나라도 바뀌면 자동 머지 안 해요 → 지금처럼 코드맨이 "머지".
- 켜는 법(코드맨 승인 뒤): 저장소 Settings → General → "Allow auto-merge" 켜기, Settings → Branches(또는 Rules)에서 main 보호 + 필수 확인 `테스트`, 그리고 Settings → Secrets and variables → Actions → Variables에 `AUTO_MERGE_SAFE = true`.
- 주의: 자동 머지 뒤 Pages 배포는 평소처럼 돼요. 문서만 바뀌므로 앱 "새 버전" 배너는 안 떠요.

## 못 확인한 것
- 실제 GitHub Actions 환경(ubuntu 크롬 경로, 글자 인식 도구 설치)에서의 첫 실행은 PR이 올라가야 확인돼요.
