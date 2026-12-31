# Into the game

Only sounds that the user picked. Follow the project's own procedure when it has one. This page is the checklist for the gaps.

## Order

1. Make the variants from the picked recipe. The picked file itself is variant 1. If variants differ audibly from the pick, let the user hear them too.
2. Export in the project's format. If nothing is set: effects WAV 44.1 or 48 kHz, 16-bit, mono when the engine places them in the world; loops and music in the project's compressed format.
3. Name by event id, `<id>_v1.wav`, `<id>_v2.wav`. An id says what happens (`club_hit`), not what it is like (`thud_heavy_3`).
4. Set the level in the catalog or the mixer, not by changing the file. Then a replaced file keeps its place in the mix.
5. Connect the event. If an old shared sound served several events, change only the events in this brief, and list the ones that still use it.
6. Import, run the tests, run `sound_check.py` on the final files. A conversion can move loop points and peaks.
7. Remove a replaced file only when nothing uses it any more. Search for the id in code, data, and scenes first.
8. Update the licence log, the catalog document, and the brief's result line.

## Level

- Level against sounds of the same class that the user already accepted. Without any, start from the project's table, or ask the user to set one anchor (the basic hit) and place the others around it.
- Order for most games: what the player must react to, then feedback for their own action, then music, then ambience and detail.
- Two or three sounds at once are normal in a fight. Look at the sum: if the master limiter works on every hit, the music pumps. Lower everything together before you blame one sound. (Catena lowered the whole mix by 4 dB for this reason.)

## Playback that a good file cannot fix

Report these to whoever owns the audio code. Do not rebuild the sound for them.

- Pick a variant that is not the last one.
- The same event on several targets in one frame plays once. (Catena: within 30 ms)
- Limit how many sounds play at once, by priority. A detail must not cut a victory cue.
- A movement sound with a long lead starts so that its end meets the hit, also at 1.5x and 2x speed.
- A sound that means success plays where the action succeeds, not on the button press. (godot-dev:code S-12)
- Category sliders reach every sound. A player on the master bus ignores them.

## Loops

- Test the join inside the engine. Editors, importers, and engines count the loop end differently, by one sample or by a block.
- Godot 4.7 (Catena, measured): the WAV player reads a few samples past `loop_end`, so keep a short copy of the loop start after it. QOA needs a pre-roll before the loop start. `loop_end` is exclusive. OGG and MP3 loop to the end of the file.
- For a compressed loop, check the join again after compression.
- A bed sits well under the effects. Start low and let the user raise it.

## Last look, in the game

Ask the user to hear it in the real situation: the normal speed and the fastest one, with music, in the busiest moment, and after a minute of play. Give them the shortest way to get there (a scene, a save, a command). Write down what they say about each sound. This is the only evidence of quality that the project has.
