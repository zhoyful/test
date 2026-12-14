#!/bin/bash
# 기준점 이후로 tests/ 가 그대로인지 본다. 체크섬은 harness/baseline.sha256 (원본에서 기대값을 뽑은 직후 기록)
cd "$(dirname "$0")/.." || exit 2
current=$(find tests -name __pycache__ -prune -o -type f -print | sort | xargs shasum -a 256)
if [ "$current" == "$(cat harness/baseline.sha256)" ]; then
  echo "[통과] tests/ 가 기준점과 같다 ($(echo "$current" | wc -l | tr -d ' ')개 파일)"
else
  echo "[실패] tests/ 가 기준점과 다르다"
  diff <(cat harness/baseline.sha256) <(echo "$current")
  exit 1
fi
