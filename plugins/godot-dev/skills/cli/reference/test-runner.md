# Headless test runner contract

Use this when you write or fix a project's test runner (usually `res://tests/run_all.gd`). It comes from spikes run on Godot 4.6.2 on Windows (OnceUponATime §9.2 and §11) and from runners in Jajang, Jamdok, and ROKA.

## Runner

1. The runner `extends SceneTree` and is started with `-s`. Autoloads are not ready in `_init()`. In `_initialize()`, `await process_frame` once before you use any autoload. The alternative is a test scene passed as the main scene, where autoloads are ready before the scene's `_ready`.
2. The runner calls each test function. Each test sets a completion mark as its last statement. If a test returns without the mark, a runtime error stopped it: count it as a failure. A `quit(1)` inside a function that hit a runtime error never runs, so the process would hang.
3. Failure reports with `push_error` and the runner ends with `quit(<failure count>)`. All passing ends with `quit(0)`. A `SCRIPT ERROR` line in the output is a failure even when the exit code is 0.
4. Keep the runner free of project autoload assumptions where possible (A-3, A-4 in `godot-dev:code`), so rule classes run without the scene tree.
5. A filter that matches no test is a failure. Print the filter and quit with a nonzero code. With exit code 0, a mistyped path reads as success.
6. One test loads every `.gd` file of the project and fails on a load error. It finds names that a rename or a merge broke in scripts that no other test opens.

## Tests

- Rule tests use fixed fixtures, not the live data files. Separate tests check invariants of the live data (every attack has a tell, every reference resolves). Tuning the data then never breaks a rule test. (BeforeTheBell)
- Seeded randomness only (deterministic-sim pattern).
- Do not judge a value after a fixed wait. On a busy PC, frames and audio arrive late, and the test fails at random. Wait until the state changes, with a long limit that fails the test. When time itself is under test (a fade, a timer), compare with the time that really passed (`Time.get_ticks_usec()`), not with the wait you asked for.
- When a behavior starts with input, send the input event. A test that calls the handler directly passes even when the event never reaches the handler (S-11 in `godot-dev:code`).
- A test added for a bug fails on the code before the fix. Run it there once.
- Each test saves under its own file name in `user://`, also when it opens a dev scene that saves. Tests that run at the same time and share a save file fail at random.
- Input injection: `Input.parse_input_event` changes action state on the next frame, not the same frame. GUI focus and clicks work headless with `Viewport.push_input`; send press and release on different frames. (OnceUponATime)
- Text fitting: `Font.get_string_size()` and `TextParagraph` give the same sizes headless and windowed. Measure with fonts bundled in the project, not system fonts, which differ per PC. (OnceUponATime)
- Gamepad connection changes cannot be simulated for real. Drive that code through its signal and leave real unplugging to a human. (OnceUponATime)
