#!/usr/bin/env bash
# PR에서 바뀐 파일이 전부 "앱·서버 PC·Firebase에 영향 없는 것"인지 판단해요.
# 사용: classify-pr.sh <바뀐 파일 목록 파일>   → 안전하면 종료코드 0, 아니면 1 (이유를 출력)
# 안전 = docs/**, tests/**, CLAUDE.md, README.md 만 바뀐 경우.
# 그 밖(앱 index.html·다른 화면·sw.js·lab·lis·intovet·intolink·startup·tools·.github·설정 등)은 전부 사람 승인.
set -u
bad=0
while IFS= read -r f; do
  [ -z "$f" ] && continue
  case "$f" in
    docs/*|tests/*|CLAUDE.md|README.md) ;;   # 안전
    *) echo "사람 확인 필요: $f"; bad=1 ;;
  esac
done < "$1"
exit $bad
