# Art director report body format

The head and the section order follow `shared/report-base.md`. Write the English names when profile `report_language` is `en`, and the Korean names in parentheses when it is `ko`.

The report title is `# Art director diagnosis — YYYY-MM-DD` (`# 아트 디렉터 진단 — YYYY-MM-DD`), `# Art director mockup proposal — YYYY-MM-DD` (`# 아트 디렉터 시안 — YYYY-MM-DD`), or `# Art director single review — YYYY-MM-DD` (`# 아트 디렉터 단건 심사 — YYYY-MM-DD`).

In the "Scope" (범위) field: the mode and target, the number of captures opened and their folder, the state of version control before and after, and `reference option` (`참고 선택지`) if the user is not `decision_owners.art`.

## Diagnosis body

```markdown
## Body (본문)

### 0. Basis (기준)
- What the next build must prove (다음 빌드가 확인할 것): <one sentence, source>
- Standards (기준 문서): <documents, first one wins>
- Locked (고정): <art.locked>
- Left out of this run (이번에 뺀 것): <screens, platforms, resolutions, one line each with the reason>

### 1. At a glance (한눈에 보기)
| Priority (우선순위) | ID | Problem (문제) | Proposal (제안) | Size (크기) | Existing issue (기존 이슈) |
|---|---|---|---|---|---|

### 2. The game without the document (문서 없이 본 게임)
<two or three sentences: what a person who sees only the captures would say. Then the gap to the direction sentence>

### 3. What works (지킬 것)
| What (무엇) | Capture (캡처) | Why it must stay (지켜야 하는 이유) |
|---|---|---|

### 4. Screen by screen (화면별)
| Screen (화면) | Capture (캡처) | Eye order (눈이 가는 순서) | Findings (발견) |
|---|---|---|---|

### 5. Between screens (화면 사이)
<findings that exist only when screens are put next to each other>

### 6. Findings by axis (항목별 진단)
| Axis (항목) | State (상태) | Evidence (근거) | Severity (심각도) | Proposal (제안) |
|---|---|---|---|---|
All axes of criteria §2. An axis with no finding gets "no problem found" (문제를 찾지 못함) and what was looked at.

### 7. Proposals (제안)
<cards>

### 8. Proposals that change a decision (확정을 바꾸는 제안)
<cards, plus the current decision and its location. If there is none, "none" (없음)>

### 9. Existing issues (기존 이슈와의 관계)
| Issue (이슈) | What this run found (이번에 확인한 것) | Proposal (제안) |
|---|---|---|
continue (그대로 진행) / change the content (내용 수정) / merge (합치기) / close (닫기) / wait for <decision> (<결정>을 기다림)

### 10. Mockups and comparisons for the user (시안과 사용자가 볼 비교)
| ID | Now and mockup, or two versions (지금과 시안, 또는 두 가지) | What the answer decides (답에 따라 정해지는 것) |
|---|---|---|

### Appendix (부록)
#### Capture list and commands (캡처 목록과 명령)
#### Measurements (측정)
```

## Proposal card

```markdown
#### <AP-ID> <title>
- What the player sees now (지금 보이는 것): <fact> [grade] <capture, place>
- Standard (기준): <document:line, or "no standard" (기준 없음)>
- Target look (목표 모습): <what the screen should look like at its best, as if no asset existed yet>
- First step with what exists (있는 것으로 먼저 할 수 있는 것): <value, shader, or placement, and what is still missing after it. "none" (없음) if only new work helps>
- Full version (제대로 하면): <new parts, a set of pictures, a new composition, a changed direction. "not needed" (필요 없음) if the first step reaches the target>
- Mockup (시안): <file, or "none" (없음)>
- Size (크기): <countable units for each of the two, the search that counted them>
- Severity and priority (심각도와 우선순위): <…> — <reason that quotes the next build sentence>
- Waits for (먼저 정할 것): <decision, or "none">
- Reasons it could be wrong (틀렸다면 그 이유): 1) … 2) … (priority 1 only)
- How to confirm (확인 방법): <capture to compare, or what to watch in the playtest>
- Performance (성능): not affected (영향 없음) / performance not checked (성능 미확인)
```

## Mockup proposal body

```markdown
## Body (본문)

### 1. Target (대상)
<screen or moment, what the player does there, what the player should feel there, source of that feeling>

### 2. The current screen (지금 화면)
<capture, eye order, mood, appeal, composition, ease of use, what must stay>

### 3. Versions (안)
#### Version <N> (안 <N>): <the idea in one sentence>
- Mockup (시안): <file, prompt file>
- Eye order (눈이 가는 순서): 1) … 2) … 3) …
- What the player should feel (느껴야 하는 것): <…> [director]
- What it gives up (포기하는 것): <…>
- Existing, changed, new (있음, 바꿈, 새로 만듦): <list>
- Changes a decision (확정을 바꿈): no (아니오) / <document:line>
- Weak points of the mockup (시안의 약한 곳): <what differs from the idea, what the game must still produce>

### 4. Recommendation (추천)
<one version, the reason, the strongest reason against it>

### 5. What must be made (만들 것)
| Unit (단위) | Count (수) | Can be used first (먼저 쓸 수 있는 것) |
|---|---|---|

### 6. User decision (사용자 결정)
<chosen, combined, or rejected, with the user's reason. "waiting" (대기) until the answer>
```

## Single review body

```markdown
## Body (본문)

### 1. Target (대상)
<files, where it appears, what it replaces, mockup or game asset>

### 2. Verdict (판정)
- pass (합격) / fix (수정) / reject (반려) / judgment withheld (판단 보류)
- One-line reason (한 줄 이유):
- Strongest reason for the opposite verdict (반대 판정의 가장 강한 근거):

### 3. Comparison (대조)
| Item (항목) | Standard or original (기준이나 원화) | Target (대상) | Result (결과) |
|---|---|---|---|

### 4. Points to fix (고칠 것)
| No. (번호) | Place (위치) | Now (지금) | Must be (되어야 하는 것) | Standard (기준) |
|---|---|---|---|---|

### 5. Points of taste for the user (사용자가 정할 취향)
```
