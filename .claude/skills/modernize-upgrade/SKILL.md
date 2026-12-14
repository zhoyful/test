---
name: modernize-upgrade
description: bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 한 번에 올린다. 계획 → 새 가상환경 → 고치기 → 테스트 → 실제 DB 올리기 → 전후 비교 순서. upgrade-wagtail 스킬을 이 저장소 규칙으로 덮어쓴다.
disable-model-invocation: true
---

# 한 번에 올리기 (이 저장소 규칙)

`/upgrade-wagtail`의 절차를 쓰되, 아래 규칙이 **그 스킬보다 우선한다**.

| upgrade-wagtail이 말하는 것 | 이 저장소에서는 |
|---|---|
| 거칠 판마다 순서대로 올린다 | **한 번에** 8.1로 올린다. 막혀서 실패 원인을 가를 수 없을 때만 Wagtail 5.2(LTS)를 거치는 길로 후퇴하고 그때 나에게 묻는다 |
| 브랜치를 만들고 단계마다 커밋한다 | **커밋 · 브랜치 · 태그는 내가 한다.** 커밋할 때가 되면 멈추고 알린다 |
| 동작이 바뀌었으면 테스트를 고친다 | **테스트와 기대값은 고치지 않는다.** 결과가 달라지면 멈추고 어느 쪽이 맞는지 묻는다(`notes/decisions.md`에 적는다) |
| 린트 · 포맷 | 올리기와 무관한 정리는 하지 않는다 |

## 순서

1. 읽을 것: `CLAUDE.md` · `harness/CONTRACT.md` · `notes/gap.md` · `notes/problems.md`
2. 계획부터 보여 준다(설치할 것 · 고칠 파일 · 근거). 고치지 않는다.
3. `../bakerydemodb.before` 백업이 있는지 확인한다.
4. 새 가상환경 `.venv312`(키트 Python 3.12.16)를 만들고 목표 판을 설치한다. `.venv`는 건드리지 않는다.
5. P1 → P9 순서로 고친다. 고친 문제마다 `manage.py check`를 돌린다.
6. 테스트가 모두 통과할 때까지 고친다. 테스트 · 기대값 파일은 그대로다.
7. DB 복사본(`bakerydemodb`)을 올린다. 페이지 31 · 이미지 37을 견준다.
8. 전후 비교 보고(완료 조건 넷)를 `CLAUDE.md`의 보고 형식으로 쓴다.
