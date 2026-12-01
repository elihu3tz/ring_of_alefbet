# encoding = "u8[]"
# indent = 8 (tabs, as GDScript requires; one tab = 8 columns)
extends Node
## Reads ring.model and replays it as Godot signals, oldest first.
## T/F/U stay strings; U is never turned into F.

signal workflow_event(ref: String, workflow: String, outcome: String, utc: String)
signal letter_pulse(letter: String, tip: String, hop: String, in_v: String, out_v: String, utc: String)
signal residual(line: String)

@export var model_path := "res://ring.model"
## "NOT(USER_TOGGLE)" as written in the model, or "USER_TOGGLE"
@export var gate_mode := "NOT(USER_TOGGLE)"
## the owner's toggle: "T", "F" or "U"
@export var user_toggle := "U"

var refs := {}
var clock := {}
var events := []
var letters := []

func k3_not(v: String) -> String:
	if v == "T":
		return "F"
	if v == "F":
		return "T"
	return "U"

func gate_open() -> String:
	return k3_not(user_toggle) if gate_mode == "NOT(USER_TOGGLE)" else user_toggle

func _ready() -> void:
	_load(model_path)
	if gate_open() != "T":
		print("gate=", gate_open(), " held; nothing emitted")
		return
	_replay()

func _load(path: String) -> void:
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		push_error("no model at " + path)
		return
	var section := ""
	while not f.eof_reached():
		var raw := f.get_line()
		var line := raw.split("#")[0].strip_edges()
		if line.begins_with("["):
			section = line.trim_prefix("[").strip_edges()
			continue
		if line == "]" or line == "" or not "=" in line:
			continue
		var kv := line.split("=", true, 1)
		var k := kv[0].strip_edges()
		var v := kv[1].strip_edges()
		match section:
			"REF":
				refs[k] = v
			"CLOCK":
				clock[k] = v
			"EVENT":
				var p := v.split("|")
				events.append({"utc": p[0], "ref": p[1], "workflow": p[2], "outcome": p[3]})
			"LETTERS":
				var q := v.split("|")
				letters.append({"letter": k, "tip": q[0], "utc": q[1], "by": q[2], "hop": q[3], "in": q[4], "out": q[5]})
			_:
				residual.emit(raw)

func _replay() -> void:
	# events and letters on one timeline, ordered by their own UTC strings (no arithmetic)
	var line := []
	for e in events:
		line.append({"t": e.utc, "kind": "event", "d": e})
	for l in letters:
		line.append({"t": l.utc.substr(11), "day": l.utc.substr(0, 10), "kind": "letter", "d": l})
	line.sort_custom(func(a, b): return a.get("day", "2026-12-01") + a.t < b.get("day", "2026-12-01") + b.t)
	for x in line:
		if x.kind == "event":
			var r: String = refs.get(x.d.ref, "U")
			workflow_event.emit(r, x.d.workflow, x.d.outcome, x.d.utc)
		else:
			letter_pulse.emit(x.d.letter, x.d.tip, x.d.hop, x.d["in"], x.d.out, x.d.utc)
