# Cue card and layers

## Contents

- [Cue card](#cue-card)
- [Read the picture](#read-the-picture)
- [Layers](#layers)
- [How often it plays](#how-often-it-plays)
- [Variants](#variants)
- [Candidates that help the user choose](#candidates-that-help-the-user-choose)
- [Common causes of a wrong sound](#common-causes-of-a-wrong-sound)

## Cue card

Write one per sound, in the user's language. Leave a line out when it does not apply.

```markdown
### club_hit — 약탈자가 곤봉으로 몸을 때린다
- 화면: 나무 곤봉이 가죽 외투를 입은 어깨에 닿는다. 타격 320ms, 이후 뒤로 밀림
- 플레이어가 알아야 할 것: 맞았고, 날붙이가 아니다
- 빈도: 전투마다 5~10번
- 층: 나무가 닿는 소리(타격) / 몸과 가죽(몸통) / 짧은 옷 스침(꼬리)
- 피할 것: 빈 통 소리, 뼈가 부러지는 소리
- 길이 0.4초 이하, 타격음은 0ms에 시작, 변형 3개
- 지금 소리: hit_blunt. 방패, 약병과 함께 사용 중
- 결과: (채택·버림과 이유)
```

## Read the picture

Get these from the animation data, the code, and a capture. Do not get them from the file name.

- What touches what: both materials, the size, the force. A blade on armour and a blade on flesh are two sounds.
- When: the hit time in the animation, and the playback speeds the game allows.
- What came before and comes after: a swing, a recoil, a fall. These are often separate sounds, because their timing changes on their own.
- Where the player looks. If the picture already says everything, the sound can be small.
- Who else sounds at that moment: the status effect, the music, the UI.

## Layers

A strong effect is built from parts with separate jobs. (owo, citing Sound On Sound)

| Layer | Says | Usual length |
|---|---|---|
| Transient (타격) | when it happened | 2–20 ms |
| Body (몸통) | what it is made of | 50–400 ms |
| Low (무게) | how big it is | 100 ms or more |
| Tail (꼬리) | where it is, and what is left | 100 ms–2 s |

- The body carries the material. If the user says the material is wrong, change the body, not the equalizer.
- Weight from the low layer alone disappears on a laptop. Keep something between 200 Hz and 4 kHz in every important sound. (Catena)
- A big sound does not need every layer at full level. Mute one at a time in the recipe and look at what the measurement loses.
- When one action has several events (a gate groans, strikes, rattles), give each its own time. One bang means the sequence is missing.
- Heavy metal is dense and short. A few long clean tones read as a bell. (owo)
- Shared parts (a movement, a hit, the material that was hit) can be separate files that the game plays together. Three hits times three materials give nine results from six files. (Catena)

## How often it plays

- Many times a minute (buttons, steps, basic hits): short, plain, no melody, low level. Judge it on the sixth repeat, not on the first. The page has a repeat button for this.
- Once in a while (reward, level up, boss): may be longer and richer.
- Loops: no event that the ear can recognize, or the player counts the loop.

## Variants

- Starting counts: 3 for hits and materials, 2 for movements, 1 for buttons and confirmations, which should feel the same every time. (Catena)
- Make a variant from another take or another moment of the recording. A copy with another pitch is still heard as the same sound.
- Small random pitch and volume in the game come on top. Tonal sounds get no random pitch, or they drift out of key with the music.
- Variants of one sound share loudness and hit time. The check compares files named `<id>_v<N>`.

## Candidates that help the user choose

- Name the axis: `A 마르고 짧음 / B 몸이 울리는 무게`. If you cannot name it, you have one candidate twice.
- Do not add a weak candidate to make another look good.
- One of the candidates may be "keep the present sound". It is on the page as `지금`.
- If the user mixes ("A의 시작에 B의 꼬리"), the recipe makes that cheap. This is why the recipe is a file.

## Common causes of a wrong sound

| User says | Look at first |
|---|---|
| 빈 통 같다, 둔하다 | Much energy in one low tone, nothing above 4 kHz. Replace the body with a broad recorded impact (Catena: 33–38% at 72–73 Hz) |
| 얇다 | Low layer cut too far, or no body under the transient |
| 플라스틱 같다, 장난감 같다 | Short clean tones, material decays too regularly. Use a recording |
| 날카롭다, 귀가 아프다 | A narrow peak between 2 and 8 kHz that lasts, or it plays too often at this level |
| 늦다 | Silence or a swing before the hit in the same file, or the game starts it late |
| 따로 논다 | Room and tail differ from the other sounds, or it does not match the hit time |
| 질린다 | One file, or variants of one take. Also too long for its frequency |
| 안 들린다 | Masked by the music or by a sound in the same band. Move the band before you raise the level |
