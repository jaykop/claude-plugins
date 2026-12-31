extends SceneTree
# 화면을 띄우고 잠시 뒤 실제로 보이는 글을 모두 추출한다. 조작하지 않은 상태에서 정보가 얼마나 나오는지 잴 때 쓴다.
# 실행: godot --path <프로젝트> --script <이 파일의 절대 경로> -- --scene=res://화면.tscn [--at=5] [그 화면이 받는 인자…]
# 출력: "@@ 글 N개 M자 / 조작 대상 K개" 한 줄과, 글마다 "글자 크기, 위치, 내용" 한 줄.
# draw_string()으로 직접 그린 글자는 잡히지 않으므로 캡처와 함께 확인한다.

var _elapsed: float = 0.0
var _wait: float = 5.0


func _initialize() -> void:
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with("--scene="):
			change_scene_to_file.call_deferred(arg.trim_prefix("--scene="))
		elif arg.begins_with("--at="):
			_wait = arg.trim_prefix("--at=").to_float()


func _process(delta: float) -> bool:
	_elapsed += delta
	if _elapsed < _wait:
		return false
	var texts: Array[Dictionary] = []
	var targets: Array[int] = [0]
	_collect(root, 1.0, texts, targets)
	var letters: int = 0
	for t: Dictionary in texts:
		# 줄바꿈 방지용으로 넣은 U+2060은 글자로 세지 않는다.
		letters += String(t.text).replace(" ", "").replace("\n", "").replace(char(0x2060), "").length()
	print("@@ 글 %d개 %d자 / 조작 대상 %d개" % [texts.size(), letters, targets[0]])
	for t: Dictionary in texts:
		print("%3dpx (%4d, %4d) %s" % [t.size, t.pos.x, t.pos.y, String(t.text).replace("\n", " | ")])
	return true


func _collect(node: Node, alpha: float, texts: Array[Dictionary], targets: Array[int]) -> void:
	if node is CanvasLayer and not (node as CanvasLayer).visible:
		return
	if node is CanvasItem:
		var item: CanvasItem = node
		alpha *= item.modulate.a
		if not item.visible or alpha < 0.08:
			return
	if node is Control:
		_read(node, texts, targets)
	for child: Node in node.get_children(true):
		_collect(child, alpha, texts, targets)


func _read(control: Control, texts: Array[Dictionary], targets: Array[int]) -> void:
	var rect: Rect2 = control.get_global_rect()
	if rect.size.x <= 1.0 or not root.get_visible_rect().intersects(rect):
		return
	if control is BaseButton or control.focus_mode == Control.FOCUS_ALL:
		targets[0] += 1
	var text: String = ""
	var size_name: StringName = &"font_size"
	if control is Label:
		text = control.atr((control as Label).text)
	elif control is Button:
		text = control.atr((control as Button).text)
	elif control is RichTextLabel:
		text = (control as RichTextLabel).get_parsed_text()
		size_name = &"normal_font_size"
	if not text.strip_edges().is_empty():
		texts.append({"text": text.strip_edges(), "size": control.get_theme_font_size(size_name), "pos": Vector2i(rect.position)})
