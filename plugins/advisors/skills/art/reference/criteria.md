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
| [director] ([디렉터 판단]) | The advisor's own judgment of mood, appeal, composition, or comfort | estimated |
| [estimated] ([추정]) | What a player will think or do, or how a motion feels | estimated |

Statements such as beautiful, cheap, plain, moody, impressive are [director], even when they are about a [screen] fact. Each one needs three parts: the place on the screen, the cause, and what would be better. "It looks cheap" alone is not a finding. "The boss stands in the middle at the same size as the heroes, so nothing on the screen is imposing. Put the boss higher and twice as large" is one. When the user decides, the grade becomes [user].

## 2. The axes

For each axis: the question, what to look at, and what does not count as a finding.

Judge A to C against the target look (SKILL.md rule 3), not only against the documents. "It breaks no standard" is not an answer for these three.

### A. Direction and mood (방향과 감성)
- What does the player feel on this screen in the first second? Is it what this moment of the game needs (dread before the boss, relief at the camp, pride after a victory)?
- What makes that mood: light, color, empty space, weather, posture, what is hidden? What works against it?
- Does the mood change along the path of the game, or does every screen have the same tone?
- Do the screens show the sentence of the direction document? Which part of the sentence is not visible anywhere?
- What would a person who never read the document say this game is? Write that sentence, then compare.
- Is there one thing on the main screen that a player remembers and that another game of this genre does not have? If not, that is a finding about the direction, not about one picture.

### B. Appeal (멋)
- Would a player take a screenshot of this screen? If not, what is missing: a strong shape, contrast, a bold pose, scale, a detail to look at?
- Does the strongest moment of the scene (the entrance, the hit, the victory) look stronger than the ordinary moments?
- Do the characters look like people whom the player wants on the team?
- Which part looks unfinished, generic, or put together from parts that do not belong together?

### C. Composition (구도)
- Where is the focus, and does the rest of the screen lead to it? Look at lines, light, the direction of looks, and empty space.
- Is the screen balanced on purpose? Look for figures in one flat row, everything in the middle, everything at the same size, and large areas with nothing to say.
- Is the camera at the right distance and height for this moment? Would a closer, lower, or higher view say more?
- Is there a front, a middle, and a back, and does something overlap?
- Do the UI and the picture form one composition, or does the UI cover the picture at random? Check the wide ratio too when the project supports it.

### D. Readability (읽기)
- Order of the eye: does the first thing seen match the thing the player must decide on? List first, second, third.
- Figure and ground: compare the brightness and saturation of the characters and the area right behind them with the script. Look at the gray version too.
- Can the player tell who acts, who is hit, and what is about to happen without reading text?
- Can the player tell what can be touched from what is decoration (world objects, doors, items)?

### E. Ease of use (편의성)
- What does the player have to do on this screen again and again? How many looks, movements of the eye, and inputs does it take? Which of them can go away?
- What does the player have to remember, compare, or search for, that the screen could show at the moment of the decision?
- After an input, does the screen show at once that something happened, and what?
- Is it comfortable for a long time: text size at the real viewing distance, contrast, bright areas on a dark screen, constant movement?
- Does it work with each input device in the profile (mouse, keyboard, pad)?
- From captures you can see only a part of this. Mark what needs a person to play as "user must check" (사용자가 해 봐야 함), and use playtest records when the project has them.
- Give the finding and the better screen. The detailed UI spec goes to `game-ui:screen` or the project's UI rules. If the cause is a game rule and not the screen, pass it to design.

### F. Consistency (일관성)
- Pixel or texel size, line weight, amount of detail, and viewing angle between things on one screen.
- The same person across portrait, battle, world, and event pictures: face, hair, clothes, color.
- Light and color of the same place across world, battle, and event screens.
- UI material and color next to the pictures.

### G. Depth and light (깊이와 빛)
- How many depth layers does the eye separate? By what: brightness, saturation, blur, overlap, size?
- Do things stand on the ground (contact shadow, ground line), or do they float?
- Does the light on the characters match the light of the place? Is there light painted in the picture that contradicts the game's light?
- Where is the brightest place on the screen, and does it deserve it?
- Is there anything that shows height or distance in the world, if the design needs the player to feel it?

### H. Distinction (구분)
- Characters next to each other in silhouette: how many can you name without color?
- Enemies in the same fight: can you tell the dangerous one from the weak one at first sight?
- Do ranks (normal, elite, boss) look different in outline and size, not only in color?

### I. Motion (움직임)
- Everything that moves goes through [motion.md](motion.md): body proportion, limb length, direction, planted feet, joints, and the loop. Hard faults first, then quality.
- From frames only: is there a clear pose before the hit, at the hit, and after it? Does the weight move? Do still screens have any life (wind, light, breath)?
- The feel is the user's judgment. Write "user must watch" (사용자가 봐야 함).

### J. Production volume (제작량)
This axis describes the cost of the proposals. It is not a reason to drop one.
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

- The cost does not change the priority. Write it in "Size" (크기). pm and the user weigh it.
- Between two proposals of the same priority: first the one that other pictures wait for (a standard, a shared part), then the one that changes the screen more, then the one seen for a longer time.
- Do not raise a priority because the finding is interesting, easy to measure, or found first.
- Work that will be made again after an undecided matter is settled goes after that decision. Name the decision.

## 5. Size in countable units

Do not write days or hours. Write: values changed, parts placed again, new parts, character sheets, portraits, backgrounds, event pictures, motions. If a count depends on something unknown, write "partly counted" (일부만 셈) and what is missing.
