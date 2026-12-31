class_name Champs
## Who stands alone on the hill: one champion to a country, at the foot of one of its great shapes (vistas.gd), except the four countries that have a lord. Awake for centuries, and worth the trouble.
## At half his strength each of them stops holding back. He leaves his weapon (armoury.gd). Models fo_KEY_* and we_KEY: tools/champs1.py, tools/champs2.py; joints: world/champs.json; places: the last two numbers of a row in world/vistas.json.
const FIRST := 100 # their numbers among the lords' lamps (Fray.old): this and the number of the country
## name, body, height, how he fights, the colour of what holds him together, and what is said when he falls
const ALL := {
	golden = ["The Last Reaper", "husk", 5., "reap", Color(1., .82, .42), "The field is done. He had not been told that everybody else went home."],
	thorn = ["The Warden of Antlers", "husk", 5.4, "heavy", Color(.70, 1., .52), "The wood lets its breath out. It sounds like snow coming off a branch."],
	bell = ["The Drowned Ringer", "mason", 6., "heavy", Color(.55, .95, .90), "Somewhere under the water, one bell answers."],
	salt = ["The White Pilgrim", "husk", 4.6, "duel", Color(1., .90, .88), "He had been nearly there, the whole time."],
	high = ["The Avalanche", "hound", 5.4, "beast", Color(.62, .86, 1.), "There were names on the rope. Now somebody has read them."],
	storm = ["The Lightning-Struck King", "husk", 5.2, "reap", Color(.72, .84, 1.), "The sky misses, for the first time in his life."],
	fjord = ["The Oarbreaker", "mason", 6., "heavy", Color(1., .72, .42), "The ship that he was goes down with all hands. It takes a moment."],
	silver = ["The Paper Knight", "husk", 4.8, "duel", Color(1., .95, .80), "Not a word on him anywhere. He was keeping the room for yours."],
	violet = ["The Riderless", "hound", 5.8, "beast", Color(.88, .66, 1.), "It lies down as they are taught to, so that somebody can get off."],
	ochre = ["The Stair-Mason", "mason", 6.4, "heavy", Color(1., .66, .36), "One step short. He always said it would be one step short."],
	copper = ["The Dowser", "glare", 4., "eye", Color(.45, 1., .80), "The drop falls. It was the last of the river."],
	bone = ["The Vulture Priest", "husk", 5.4, "reap", Color(1., .84, .58), "There is nobody left to say it over him, so you do."],
	amber = ["The Autumn Duke", "husk", 5., "duel", Color(1., .62, .30), "The last leaf of him takes a long time to come down."],
	blossom = ["The Gardener of Stones", "husk", 5., "duel", Color(1., .70, .82), "You have walked all over his raking. He would have forgiven you."],
	crown = ["The Fourth King", "husk", 5.4, "heavy", Color(1., .84, .40), "It never did fit him. He carried it all the same."],
	titan = ["The Small One", "mason", 7., "heavy", Color(.78, .92, 1.), "He was waiting for the others. Put the doll where they will see it."],
	iron = ["The Standard-Bearer", "husk", 5.2, "reap", Color(1., .50, .32), "Every blade in his back belonged to somebody on his own side of the hill."],
	fen = ["The Peat Mother's Son", "mason", 6., "heavy", Color(.72, 1., .46), "The bog closes over him like a hand over a hand."],
	jade = ["The Temple Cat", "hound", 5.2, "beast", Color(.40, 1., .68), "It turns round twice, and is a statue again."],
	halcyon = ["The Tidekeeper", "mason", 5.4, "heavy", Color(.46, .94, 1.), "The tide goes out at the wrong hour, to see for itself."],
	dusk = ["The Moth Bishop", "glare", 4., "eye", Color(.86, .62, 1.), "All the lanterns turn to look, and then turn back."],
	ember = ["The Smith Who Stayed", "husk", 5.6, "heavy", Color(1., .52, .22), "Somebody had to see to the fire. You could finish the sword."],
	cinder = ["The Ashen Bull", "hound", 5.4, "beast", Color(1., .48, .26), "The ground is only warm, after that."],
	glimmer = ["The Tuned Man", "husk", 5., "reap", Color(.45, 1., .94), "He stops. It is very quiet. You had thought that the quiet was before."],
	hollow = ["The Doorward", "husk", 5., "duel", Color(.95, 1., .60), "\"You might have knocked,\" says the door."],
	grey = ["The Other Passenger", "husk", 5.4, "reap", Color(.70, .84, .92), "He had the right money with him. He had it all along."],
	fold = ["The Hedge Knight", "husk", 5., "reap", Color(.70, .90, .44), "The yew holds him up a little longer, out of habit."],
	last = ["The Morning's Guard", "husk", 5.2, "duel", Color(1., .74, .58), "The sun comes up a little early. It had been waiting to be let in."]}
## how they fight. The third number of a move is how fast it falls; the reaches are in heights of his own
const WAYS := {
	reap = [["sweep", 1.05, .30, .70, 1.62, 2.8, 29.], ["over", 1.10, .20, 1.05, 1.60, .9, 37.], ["sweep", .62, .26, .85, 1.55, 2.7, 25.]],
	heavy = [["slam", 1.45, .18, 1.35, 1.52, TAU, 36.], ["over", 1.10, .20, 1.05, 1.42, 1., 38.], ["sweep", 1.0, .28, .95, 1.36, 2.6, 29.]],
	duel = [["sweep", .72, .22, .42, 1.42, 2.5, 22.], ["over", .84, .16, .80, 1.55, .8, 31.], ["sweep", .46, .20, .60, 1.42, 2.5, 21.]],
	beast = [["leap", .85, .58, 1.30, 2.5, 1., 29.], ["slam", 1.05, .16, 1.10, 1.45, TAU, 30.], ["leap", .62, .52, .95, 2.2, 1., 23.]],
	eye = [["beam", 1.15, .16, .95, 9.5, .3, 26.], ["slam", 1.55, .18, 1.35, 2.7, TAU, 34.], ["beam", .85, .14, .80, 9.5, .3, 21.]]}
const MORE := { # what he adds when he stops holding back
	reap = [["sweep", .50, .24, .30, 1.65, 3.0, 25.], ["slam", 1.30, .18, 1.10, 1.9, TAU, 34.]],
	heavy = [["slam", .80, .16, .55, 1.40, TAU, 28.], ["slam", 1.65, .18, 1.25, 2.1, TAU, 40.]],
	duel = [["sweep", .36, .18, .24, 1.45, 2.6, 19.], ["over", .50, .14, .45, 1.6, .8, 27.]],
	beast = [["leap", .48, .48, .55, 2.4, 1., 24.], ["slam", .80, .16, .70, 1.8, TAU, 30.]],
	eye = [["beam", .62, .12, .45, 9.5, .3, 20.], ["slam", 1.05, .16, .85, 3.1, TAU, 34.]]}
const PACE := {reap = [1.8, 4.9], heavy = [1.5, 3.9], duel = [2.2, 6.2], beast = [2.5, 9.2], eye = [2.4, 5.0]}
static var joints := {}

static func kinds() -> Dictionary: # the rows that foe.gd wants
	var out := {}; load_()
	for k in ALL:
		var A: Array = ALL[k]; var h: float = A[2]; var P: Array = PACE[A[3]]; var hv: bool = A[3] == "heavy"
		var d := {name = A[0], fam = A[1], big = h / {husk = 2.2, mason = 3.6, hound = 1.4, glare = 1.6, reed = 2.6}[A[1]], boss = true, champ = true, hp = 860. + (120. if hv else 0.) + (-70. if A[3] in ["duel", "eye"] else 0.), walk = P[0], run = P[1], r = h * (.21 if A[1] == "husk" else .30 if A[1] == "mason" else .36), h = h * (1. if A[1] != "glare" else 1.3), poise = 300. + (90. if hv else 0.), xp = 1500., coins = 200, keep = 0., col = A[4],
			parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"] if A[1] in ["husk", "mason"] else ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"] if A[1] == "hound" else ["eye", "ring", "veil"], moves = _of(WAYS[A[3]], h), more = _of(MORE[A[3]], h)}
		if A[1] == "hound": d.jump = h * 2.1
		if A[1] == "glare": d.base = float(joints.get(k, {}).get("base", h * .7))
		out[k] = d
	return out
static func _of(M: Array, h: float) -> Array: return M.map(func(q): var n: Array = q.duplicate(); n[4] = q[4] * h; return n)
static func load_() -> void: if joints.is_empty() and FileAccess.file_exists("res://world/champs.json"): joints = JSON.parse_string(FileAccess.get_file_as_string("res://world/champs.json"))
static func made(k: String) -> bool: return ALL.has(k) and joints.has(k)
static func num(k: String) -> int: return FIRST + Vistas.KEY.find(k)
static func key(n: int) -> String: return Vistas.KEY[n - FIRST] if n >= FIRST and n < FIRST + Vistas.KEY.size() else ""
static func beaten(k: String) -> bool: return Fray.lit.has(Fray.old(num(k)))
static func count() -> int: return ALL.keys().filter(beaten).size()
