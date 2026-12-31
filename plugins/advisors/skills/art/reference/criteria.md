# Evidence grades, axes, severity, and priority

Write the English names when profile `report_language` is `en`, and the Korean names in parentheses when it is `ko`.

## 1. Evidence grades

| Grade | Meaning | Common level |
|---|---|---|
| [screen] ([화면]) | Seen in a capture of the real game in this run. Write the file name and the place in the picture | confirmed |
| [measured] ([측정]) | Brightness, saturation, size, or count from a script. Write the command or the box | confirmed |
| [picture] ([그림 파일]) | Seen in a picture file, not on the screen | confirmed for the picture, estimated for the screen |
| [document] ([문서]) | Written in a document, with file:line | confirmed for what the document says |
| [user] ([사용자 판단]) | The user approved or rejected it, with the record | confirmed |
| [estimated] ([추정]) | Taste, feel, or what a player will think | estimated |

Statements such as beautiful, cheap, moody, impressive, feels heavy are [estimated] even when they are about a [screen] fact.

## 2. The seven axes

For each axis: the question, what to look at, and what does not count as a finding.

### A. Direction (방향)
- Do the screens show the sentence of the direction document? Which part of the sentence is not visible anywhere?
- What would a person who never read the document say this game is? Write that sentence, then compare.
- Is there one thing on the main screen that a player remembers and that another game of this genre does not have? If not, that is a finding about the direction, not about one picture.

### B. Readability (읽기)
- Order of the eye: does the first thing seen match the thing the player must decide on? List first, second, third.
- Figure and ground: compare the brightness and saturation of the characters and the area right behind them with the script. Look at the gray version too.
- Can the player tell who acts, who is hit, and what is about to happen without reading text?
- Can the player tell what can be touched from what is decoration (world objects, doors, items)?
- Does not count: the layout of UI elements. Pass it to the UI rules.

### C. Consistency (일관성)
- Pixel or texel size, line weight, amount of detail, and viewing angle between things on one screen.
- The same person across portrait, battle, world, and event pictures: face, hair, clothes, color.
- Light and color of the same place across world, battle, and event screens.
- UI material and color next to the pictures.

### D. Depth and light (깊이와 빛)
- How many depth layers does the eye separate? By what: brightness, saturation, blur, overlap, size?
- Do things stand on the ground (contact shadow, ground line), or do they float?
- Does the light on the characters match the light of the place? Is there light painted in the picture that contradicts the game's light?
- Where is the brightest place on the screen, and does it deserve it?
- Is there anything that shows height or distance in the world, if the design needs the player to feel it?

### E. Distinction (구분)
- Characters next to each other in silhouette: how many can you name without color?
- Enemies in the same fight: can you tell the dangerous one from the weak one at first sight?
- Do ranks (normal, elite, boss) look different in outline and size, not only in color?

### F. Motion (움직임)
- From frames only: is there a clear pose before the hit, at the hit, and after it? Does the weight move? Do still screens have any life (wind, light, breath)?
- The feel is the user's judgment. Write "user must watch" (사용자가 봐야 함).

### G. Production volume (제작량)
- How many pictures does each proposal touch? Count files or parts in `art.asset_roots`.
- Is there one shared part, value, or shader that fixes many screens?
- Which part of the direction makes every new picture expensive? Is that part visible to the player?

## 3. Severity

| Severity | Meaning |
|---|---|
| blocks (막음) | The player misreads the state or cannot find what matters |
| weakens (약하게 함) | The player understands, but the screen does not give the experience that the direction or the design asks for |
| uneven (어긋남) | Screens or pictures do not match each other. The player notices it, but it does not change the play |
| polish (다듬기) | Only visible when you look for it |

## 4. Priority

Priority answers one question: **what do the players of the next build see, and what does it change for the thing the build must prove?** Use the sentence from Step 0.

| Priority | All of these are true |
|---|---|
| 1 | The players of the next build meet it on the main path, **and** it is "blocks", or it is "weakens" on a screen that carries the thing the build must prove |
| 2 | They meet it on the main path, and it is "weakens" or "uneven" |
| 3 | They meet it only on a side path, or it is "polish" |
| later (나중) | The players of the next build do not meet it. One line only |

- Between two proposals of the same priority: first the one that other pictures wait for (a standard, a shared part), then the one with the smaller count to remake, then the one seen for a longer time.
- Do not raise a priority because the finding is interesting, easy to measure, or found first.
- Work that will be made again after an undecided matter is settled goes after that decision. Name the decision.

## 5. Size in countable units

Do not write days or hours. Write: values changed, parts placed again, new parts, character sheets, portraits, backgrounds, event pictures, motions. If a count depends on something unknown, write "partly counted" (일부만 셈) and what is missing.
