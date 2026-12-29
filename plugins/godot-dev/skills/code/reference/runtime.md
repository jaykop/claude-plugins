# Runtime rules

Read this when you write code that changes screens, pauses the tree, or loads scenes and resources while the game runs. Rule ids continue from SKILL.md. The engine behavior below was checked against the Godot 4.7 documentation and in a test project.

## Screen changes (F)

- **F-1** During a screen change, take no menu or navigation input from the keyboard, the gamepad, or the mouse. The change starts when the player can no longer cancel it (for example, at an exit animation before the fade) and ends when the new screen is visible. Without this rule, a cancel press during the fade opens a menu on the screen that is leaving, or replaces the destination.
- **F-2** Block input in one place: the node that owns the change, usually an autoload. Do not repeat the check in every screen. A full-screen `Control` with `MOUSE_FILTER_STOP` above the UI stops only the mouse. For keys and gamepad buttons, the owner marks the event as handled:

  ```gdscript
  func _input(event: InputEvent) -> void:
  	if _is_changing and not event is InputEventMouse:
  		get_viewport().set_input_as_handled()
  ```

  Give the owner `PROCESS_MODE_ALWAYS`, because `_input` is not called on a node that the pause stops. Three things still get past this block:
  - **The screen's own `_input`.** Nodes later in the tree get the event first, and autoloads come before the current scene. Put menu and navigation input in `_shortcut_input` or `_unhandled_input`.
  - **Polling.** `Input.is_action_pressed()` ignores `set_input_as_handled()`. Code that polls asks the owner whether a change is running.
  - **Calls that are not input events**, such as a timer or a signal. A function that opens a menu asks the owner too.
- **F-3** A node that sets `get_tree().paused` restores it in `_exit_tree`. `paused` belongs to the `SceneTree` and survives a scene change. A menu that is freed with its screen does not send its close signal, so the next screen opens frozen. Save the value before you pause, and restore it only if this node paused the tree. Do not open the menu again while it is closing, because it would save the paused state as the old value.

To test these rules, inject a cancel press and call the menu during the fade, and change the scene while the menu is open. Then check the destination and that `paused` is false.

## Loading (L)

Use these rules when the first open of a screen or the first use of an effect shows a long frame. A project without such frames does not need them. How to measure: `godot-dev:cli`, `reference/hitches.md`.

- **L-1** Read the next screen before the player asks for it. `change_scene_to_file` reads the scene on the main thread, and the game stands still until it is done. While a quiet screen is open (title, map, hub), read the screens that can come next with `ResourceLoader.load_threaded_request`, one at a time, and change with `change_scene_to_packed`. Leave `use_sub_threads` off: it loads faster but can slow the main thread.
- **L-2** Keep a reference to what you read ahead. The resource cache does not keep a resource alive. When the last reference is gone, the next `load` reads the file again. Release what is used only once, because kept textures stay in video memory.
- **L-3** Read ahead what the scene file does not list. A `PackedScene` brings only the resources that its files reference. Add the resources that the screen loads by path when it opens, and the pictures and effects that first appear during play.
- **L-4** Do not build a generated image, a noise texture, or a large group of nodes in the frame that first shows it. Build it while the screen opens, and keep it until the screen closes.
- **L-5** If the change comes before the reading is done, stay on the dark screen and let frames pass. The change still counts as running (F-1).

  ```gdscript
  while ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
  	await get_tree().process_frame
  var scene := ResourceLoader.load_threaded_get(path) as PackedScene
  ```

  `load_threaded_get` blocks the main thread when the reading is not done, so the freeze comes back without the loop. `load_threaded_request` returns `OK` even when the file is missing. Judge by the result: if `scene` is null, report it with `push_error` and stay on the current screen.
