# Art proposal record format — `_state/art-proposals.md`

Only the art director writes this file. design and pm read it when they answer a question that names an `AP-` ID. Write the English names when profile `report_language` is `en`, and the Korean names in parentheses when it is `ko`.

```markdown
# Art proposal record (아트 제안 기록)

Next check: Condition — a new area gets its first complete screens, or the look of a shared element changes
Written by: art / Last updated: YYYY-MM-DD / Base revision: <commit>

## Proposals (제안)
| ID | First proposed (처음 낸 날) | Target (대상) | One-line summary (한 줄 요약) | Priority (우선순위) | Size (크기) | Changes a decision (확정을 바꿈) | Issue (이슈) | Status (상태) | Status evidence (상태 근거) | Report (리포트) |
|---|---|---|---|---|---|---|---|---|---|---|

## Mockups (시안)
| Date (날짜) | Target (대상) | Files (파일) | User decision (사용자 결정) | Proposal ID (제안 ID) | Report (리포트) |
|---|---|---|---|---|---|

## Reviews (심사)
| Date (날짜) | Target (대상) | Verdict (판정) | User decision (사용자 결정) | Report (리포트) |
|---|---|---|---|---|
```

- ID: `AP-` and a four-digit number. Never reuse or delete it.
- Changes a decision (확정을 바꿈): `no` (`아니오`), or the document and line of the decision.
- Status: proposed (제안) / adopted (채택) / rejected (기각) / on hold (보류) / done (완료). Change it only when the user decided it in this conversation, or when you can quote the record of the decision. In an unattended run, only add rows.
- For a rejected proposal, copy the user's reason into "Status evidence". Do not propose it again unless you can write what changed.
- For a rejected mockup, copy the user's reason into "User decision". Read these reasons before you write new versions. If an older record has no Mockups table, add it.
- When the user overrules a review verdict, write it in "User decision". Two overrules for the same reason mean that the standard is wrong or missing: propose a change to the standard.
