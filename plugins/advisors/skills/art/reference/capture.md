# Captures

The art director judges the screen that the player sees. The color, the light, and the depth are often added by the game at run time, so the picture file alone is not enough evidence.

## Permission

Common rules §7 forbids running the game. There is an exception, only for this advisor: **run the command in profile `art.capture_command` to save still captures**.

- Conversation run only. In an unattended run, use existing captures.
- Run only that command with the arguments of the project's own development screens. Do not open the editor, build, import assets, change settings, or run tests.
- If the project has no way to open a screen directly, ask the user for a capture. Do not write a new tool.
- If the profile field is empty, look for a capture command in the project's run instructions and get it confirmed once. Write it in the profile.

## Procedure

1. Record the state of version control before the first run (`git status --porcelain`, if `vcs_read_commands` allows it).
2. Try one screen. Check the exit code, that the file exists, that the picture has the requested size, and that it is not black or empty.
3. Save to `<report_dir>/art/captures/<YYYY-MM-DD>/`. Keep the list of commands in the same folder, so that the next run can take the same captures.
4. Run one at a time, unless the project's instructions say that several can run together. Give each run a time limit.
5. After the last run, compare the state of version control again. If a file changed, stop, tell the user which files changed, and do not restore them yourself.

## What to take

- The state in which the player looks at the screen the longest (for a fight, the planning state), and one moment that the game wants to be strong (the hit, the boss entrance).
- The same standard resolution for all screens. Take another resolution only when `art.capture_resolutions` lists it, and only for screens whose composition changes with the width.
- Fixed seed, fixed language, tips off, so that two captures can be compared.
- For motion, take one full cycle in every direction and state that the player sees, in the game and at the real speed, and lay out its frames ([motion.md](motion.md) §1). Frames show the pose, the faults, and the arc. They do not show how it feels.

## When a capture fails

Write the command and the last error line under "Not checked" (확인 못 한 것). Do not judge that screen from the picture files as if you saw it.
