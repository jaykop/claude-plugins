# Measuring hitches

Use this when the game freezes or stutters, and before and after a change that should remove a freeze. The code rules for loading are in `godot-dev:code`, `reference/runtime.md`.

## What to measure

- **The longest frame, not the average.** One long freeze disappears in the average of thousands of frames. Also count the frames over the budget (16.7 ms at 60 fps).
- **Each place on its own:** the first open of every screen, and the first playback of every effect or sequence. Start a new process for each measurement, because a second open can read from the cache.
- **Both kinds of player:** one who waits on the previous screen, and one who presses the button in its first frame. Reading ahead helps the first and can still freeze the second.
- **Video memory at the same points:** `Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)`. Reading ahead trades memory for time.

## How to measure

- Use a window with `--disable-vsync`, a fixed `--resolution`, and `Engine.max_fps = 0`. With `--headless` nothing is drawn, `frame_post_draw` does not arrive, and the measured time stays 0. The window notes under Screenshots in SKILL.md apply.
- Take the time between two `RenderingServer.frame_post_draw` signals. At the start of each place, set `_last_usec` to the current time and `_longest_ms` to 0.

  ```gdscript
  func _on_frame_post_draw() -> void:
  	var now: int = Time.get_ticks_usec()
  	_longest_ms = maxf(_longest_ms, (now - _last_usec) / 1000.0)
  	_last_usec = now
  ```

- Measure the old and the new version in turns (old, new, old, new), three or more times each. Report the median and the range. One run of each is not a comparison.
- Count the other Godot processes at the start and the end of each run, and write the numbers next to the result. A long frame in a run where that number grew may come from the load, not from the change.
- Write down the executable (editor build or exported release), renderer, resolution, and GPU. A number from the editor build is not a number for the release build.

## Finding the cause

- Find what happened in the longest frames before you change code. The moment when a freeze appears suggests a cause, and that guess can be wrong.
- Split a frame into script time and drawing time with `SceneTree.process_frame`, `RenderingServer.frame_pre_draw`, and `RenderingServer.frame_post_draw`.
- To list the files read in a long frame, add a `ResourceFormatLoader` with `ResourceLoader.add_resource_format_loader(loader, true)`. Its `_recognize_path()` records the path and the time, and returns false. It is called only for resources that are not in the cache. Threaded reads call it too, so keep only the calls where `OS.get_thread_caller_id() == OS.get_main_thread_id()`.
