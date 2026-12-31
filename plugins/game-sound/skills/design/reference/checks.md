# Reading the measurements

`scripts/sound_check.py` finds faults. It does not grade sounds. A file with no FLAG can still be the wrong sound, and the user can like a file with a NOTE.

Needs Python 3.9+ and numpy. It reads PCM WAV by itself, and other formats through `soundfile` or `ffmpeg`. Loudness agreed with ffmpeg's `ebur128` within 0.1 dB on two effects and two music files (2026-12-31).

## FLAG: fix before anyone listens

| Text | Means | Usual fix |
|---|---|---|
| 트루 피크 | Above the ceiling (default -1 dBTP), can distort after resampling | Lower the gain. Do not add a limiter to a short hit without a reason |
| 최댓값에 닿은 샘플 | Clipped | Go back to the source. Lowering the level later does not repair it |
| DC 오프셋 | The wave is not centred. Thumps at start and end | High-pass at 20–40 Hz |
| 끝이 잘림 | The last millisecond is above -40 dB. Clicks | Let it decay, or fade 5–30 ms |
| 첫 큰 소리까지 | `hit`, `ui`: the attack comes late | Trim the start. If the lead-in is wanted (a swing, a draw), make it a separate file or give the game its length |
| 좌우 상관 | Cancels in mono | Use one channel, or narrow the layer |
| 루프 이음매 | The join jumps or drops | Loop at matching points, or crossfade the end into the start |
| smpl 루프 구간 | Loop points outside the file | Write them again after the last trim |

## NOTE: read against the brief

| Text | Fine when | Look closer when |
|---|---|---|
| 한 음에 몰림 | The sound has a pitch on purpose | It is an impact. This is the "empty barrel" |
| 작은 스피커에서 작아짐 | A low layer that always plays with others | It is the whole sound. Add body between 200 Hz and 4 kHz |
| 소리 덩어리 | A rattle, coins, a sequence | One hit was wanted |
| UI 소리의 길이 | A rare confirmation | It plays on every click |
| 변형의 음량 차이, 타격 시점 차이 | The files are layers that are levelled together, or the game knows each lead | They are full alternatives |

## The other columns

- `최대음량` is the loudest 400 ms in LUFS. Use it to level effects. Integrated loudness, and tools built on it (`loudnorm`), miss short sounds: 3 LU off on a 0.5 s hit in one published test. (scenario)
- `전체음량` (loops and music) is integrated loudness. Use it to level beds and music.
- `어택` is the first time within 10 dB of the peak. `피크` is the loudest sample. For a hit, the attack meets the animation.
- `저/중/고` is the energy below 250 Hz, up to 4 kHz, and above. Compare with approved sounds of the same kind in this project, not with an ideal.

## When you need to know what it resembles

Numbers do not tell a coin from a glass. If the project has a sound-to-text model (CLAP or similar), use it as a smoke detector:

- Score the brief's sentence against sentences for the known failure ("knocking on an empty wooden barrel"). Use the difference, not the raw score.
- Test the test first: approved sounds and real recordings must pass, and the rejected sound must fail. In Catena, 31 of 33 real recordings passed, and 9 of 11 rejected sounds failed.
- Very short clicks score near zero whatever they are.
- If you used the score to choose the candidates, a high score proves nothing about them.
- It does not predict what the user likes. Do not report it as quality.

Without a model, say that the resemblance was not checked. Do not install one only for this.

## Say what was not checked

End with the items that need ears or the game: material, harshness, whether it fits the picture, fatigue after many plays, balance against the music, headphones and laptop speakers.
