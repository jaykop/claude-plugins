# game-sound profile

Copy the part below the line to `.claude/game-sound/profile.md` in the project root and fill it in. Keep it in version control. Values that differ per PC (material folder, model, Python) go in `.claude/game-sound/profile.local.md`, which overrides the same keys. Add that file to `.gitignore`.

Point to documents instead of copying them. Write where a value comes from: `[파일]`, `[사용자] YYYY-MM-DD`, or `[추정]`. Leave a value that nobody decided as `unknown`.

---

# game-sound profile

## Tone

- tone_doc: docs/audio/tone.md          # the document that decides the tone
- keywords: unknown                     # two or three words, each with one event as an example
- banned: []                            # what the game must not sound like, with the reason
- anchors: []                           # approved sound ids that new sounds are compared with
- rejected: unknown                     # where rejected candidates and reasons are recorded

## Material

- methods: [recording]                  # any of: recording, synthesis, generate. The first one is the default
- licences: [CC0-1.0]                   # licences that may enter the game
- licence_log: unknown                  # file with one entry per piece of material
- revenue_or_store: unknown             # facts that a licence depends on (commercial release, stores)

## Game

- engine: Godot 4.7
- sfx_dir: game/assets/audio/sfx
- music_dir: game/assets/audio/music
- catalog: unknown                      # id, files, level, priority
- play_api: unknown                     # file and function that plays a sound
- events: unknown                       # where the code maps events to sounds
- hit_times: unknown                    # where the animation keeps the hit time
- format: WAV 48 kHz 16-bit
- levels: unknown                       # level table per class of sound
- peak_ceiling: -1.0

## Commands

- build: (none)                         # recipe to game files
- update_catalog: (none)
- check: (none)                         # the project's own checker, run next to sound_check.py
- import: (none)
- test: (none)

## Approval

- owner: 사용자                          # who picks the sounds
- listen_dir: unknown                   # folder for listening pages, outside the game
- work_dir: unknown                     # recipes and candidates

## Per PC (profile.local.md)

- material_dir: unknown                 # downloaded recordings, outside the repository
- python: python
- generate: (none)                      # <command> "<prompt>" --seconds <n> --count 4 --name <name>
- generate_model: (none)                # model, version, licence
