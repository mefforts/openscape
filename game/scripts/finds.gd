class_name Finds
## What the wonders of the wide world are called, what is said of them, and which of them you have seen. Places: world/finds.json (tools/finds.py).
const OF := {
	airship = [["The Merciful Tuesday", "The Unpaid Debt", "The Second Attempt", "The Sky's Apology"], "a skyship lying in two halves", ["She flew nine years without a captain. It was the tenth that did it.", "The tree was aboard as cargo. It is the only one who stayed."]],
	giant = [["The One Who Sat Down", "Old Patience", "The Nightwatchman", "The Tenant of the Birds"], "a stone giant holding a lamp", ["He said he would wait here. Nobody remembers for whom, and nobody likes to tell him.", "The lamp has never gone out. The birds have checked."]],
	clock = [["Quarter to Never", "The Fallen Hour", "The Late Afternoon", "Half Past the War"], "a clock face as big as a barn, fallen out of the sky", ["It is still right twice a day, for somebody.", "No tower was ever found. The gears are warm in the mornings."]],
	dragon = [["The Long Sleep", "The Mother of Embers", "What the Fire Kept", "The Last Good Winter"], "a dragon's bones, and something in them still alight", ["She curled round it when the snow began. It has not hatched. It has not gone cold.", "Put your ear to it. No, closer than that."]],
	bell = [["The Unrung", "Deaf Margery", "The Ninth Bell", "The Quarrel"], "a bell with a crack in it you could ride through", ["It rang once. The crack is the answer it got.", "On still evenings it hums the note it was going to play."]],
	door = [["The Door Left Open", "The Polite Refusal", "Somebody's Way Home", "The Far Side of Supper"], "a door with no house, and a light on behind it", ["You can walk all the way round it. The light is still on inside.", "Whoever left it ajar meant to come straight back."]],
	chess = [["The Adjourned Game", "White to Move", "The Long Quarrel", "The Game of the Two Hills"], "a board the size of a field, and the game half played", ["It has been White's move for eleven hundred years.", "Some mornings one of the pieces has been moved. It is always a good move."]],
	orrery = [["The Wrong Sky", "Seven Kind Worlds", "The Astronomer's Regret", "The Model of Elsewhere"], "a bronze sky, with planets nobody has counted", ["Seven worlds, none of them this one.", "She built the sky she wanted. Then she had to live under the other."]],
	whale = [["The Inland Whale", "The Patient Breach", "What the Tide Forgot", "The House of Barnacles"], "a whale coming up out of dry land", ["The sea left without telling him.", "There are windows in his side, and a kettle on one of the sills."]],
	library = [["The Overdue", "The Stair of Unread Books", "The Reader's Rest", "The Last Chapter"], "a stair of books going up to nothing", ["The pages turned to stone at the best part.", "Every book here is the second volume."]],
	hands = [["The Held Breath", "The Cupbearer", "What the Earth Kept", "The Gentle Quarry"], "two stone hands holding up a pond", ["They have never spilled any.", "The tree was planted by someone very tall, or very patient."]],
	harbour = [["Lantern Stair", "Kettle Quay", "The Late Tide", "Widow's Landing"], "a pier with its lamps lit, and a ship in", ["The ship has been leaving tomorrow for as long as anyone can remember.", "They keep the light on for boats that are not due."]],
	spindle = [["The Unwinding", "The Engine of Yesterdays", "The Three Who Turn", "The Quiet Machine"], "an engine that has forgotten to stop", ["It is winding something. The rope goes down.", "One ring fell a long time ago. The other two pretend not to have noticed."]]}
static var all: Array = [] # [kind, name, x, z, turned, height]
static var by := {} # square of 16 km -> which
static var seen := {} # number -> true
static func setup() -> void:
	if not all.is_empty() or not FileAccess.file_exists("res://world/finds.json"): return
	all = JSON.parse_string(FileAccess.get_file_as_string("res://world/finds.json"))
	for i in all.size(): (by.get_or_add(Vector2i(floori(all[i][2] / 16384.), floori(all[i][3] / 16384.)), []) as Array).append(i)
static func near(x: float, z: float, r: float) -> Array:
	var out := []; var c := Vector2i(floori(x / 16384.), floori(z / 16384.)); var k := ceili(r / 16384.)
	for j in range(-k, k + 1): for i in range(-k, k + 1): for q: int in by.get(c + Vector2i(i, j), []): if Vector2(all[q][2] - x, all[q][3] - z).length() < r: out.append(q)
	return out
const QUAY := [["Lantern", "Kettle", "Widow's", "Late Tide", "Herring", "Button", "Candle", "Gull's", "Saltglass", "Nine Rope", "Sixpenny", "Driftwood", "Hushed", "Barnacle", "Halfmoon", "Old Anchor", "Teacup", "Mended Net", "Whistle", "Marrow"], ["Stair", "Quay", "Landing", "Hythe", "Steps", "Haven", "Wharf", "Strand"]]
static func title(i: int) -> String:
	if all[i][0] == "harbour": var k := int(all[i][1]) * 37 % 160; return "%s %s" % [QUAY[0][k % 20], QUAY[1][k / 20]]
	return OF[all[i][0]][0][int(all[i][1]) % 4]
static func lore(i: int) -> String: return OF[all[i][0]][2][i % 2]
static func rumour(x: float, z: float) -> Array: # the nearest nobody has shown you: [what it looks like, where, how far]
	var best := -1; var bd := 60000.
	for i in near(x, z, 60000.): var l := Vector2(all[i][2] - x, all[i][3] - z).length(); if l < bd and not seen.has(i): bd = l; best = i
	return [] if best < 0 else [OF[all[best][0]][1], Vector2(all[best][2], all[best][3]), bd]
