# Audit

The question is whether the player hears what happens. It is not whether each file is good.

## 1. Collect

- **Events**: what the player does and what happens to them, per screen, in play order. Take them from the code, the animation data, and captures. Include the ones with no sound.
- **Sounds**: the catalog, the files, and every place that plays one. Follow indirect calls (a table from weapon to sound, a theme's button sound). A text search for the id misses them.
- **History**: what the user approved, rejected, or complained about, and open issues. Use the issue number and add only what is new.

Decide the scope first. If a next build or a milestone exists, take the screens on its path. Name what you left out.

## 2. Table

| 화면·사건 | 화면에서 보이는 것 | 지금 소리 | 상태 | 근거 |
|---|---|---|---|---|
| 전투, 약탈자 공격 | 나무 곤봉이 몸에 닿음 | `hit_blunt` | 같은 소리를 6곳에서 사용 | `<파일>:<줄>` |

States:

- `없음`: nothing plays. Decide whether silence is right.
- `다른 뜻`: the sound says something else than the picture.
- `공용`: unrelated events share it. Related events may share on purpose.
- `임시`: a placeholder, or never approved by the user.
- `고장`: a FLAG in `sound_check.py`, a missing file, an id that nothing plays, a wrong bus.
- `좋음`: approved by the user. Keep, and say so. Do not write this for a sound that nobody approved. Write `미확인`.

Run `sound_check.py` once per kind on the folders. Do not list every NOTE. Use the ones that explain a state.

## 3. Rank

Rank by what a player of the next build notices:

1. How often it is heard on that path
2. Whether the player misunderstands something without it (a hit, a block, a failed action, danger)
3. How many events one fix improves

Taste is not a rank. If a sound seems poor by its measurements but the user never commented, write it as a question for the listening page.

Group the fixes by shared cause. "Attacks have three impact sounds for 22 motions" is one finding with one fix, not 22 rows.

## 4. Report

1. The three to five things to fix first, each with the event, the reason, and the size of the work (sounds and variants)
2. The table
3. Sounds to keep
4. Silent on purpose
5. What needs ears

Offer mode `제작` for the first group. Do not start it.
