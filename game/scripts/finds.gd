class_name Finds
## What the wonders of the wide world are called, what is said of them, and which of them you have seen. Places: world/finds.json (tools/finds.py).
const OF := {
	teapot = [["The Last Pour", "House of Seconds", "The Steeping Hedge", "One for Home"], "a tipped blue teapot with a chimney and a hedge growing out of the spout", ["They put the kettle on when they saw me coming. A smaller one.", "The hedge has been picked clean up to the height of a standing child."]],
	carousel = [["The Vacant Round", "Half a Fare", "Pasture of Brass", "The Long Recess"], "a torn roundabout whose painted mounts have stepped down to graze", ["The man who takes the tickets has gone to fetch a bucket of oats.", "One still has its back feet on. I expect it paid for the whole turn."]],
	nest = [["The Borrowed Keel", "A Very Late Spring", "The Inland Rookery", "Bed and Board"], "a blue egg with a light in its window, nested in the wreckage of a ship", ["Our spare bed went missing in May. There it is, just under the boat.", "I knocked on the shell. Someone inside knocked twice and drew the blind."]],
	mask = [["The Waking Bank", "A Patient Face", "The Unfinished Wink", "Watch of Stone"], "a half-buried stone face with two lamps burning in its open eye", ["The stair goes up the back. It seemed rude to go round by the nose.", "From the balcony you can see just what it finds so amusing."]],
	marionette = [["Off the String", "The Mended Knee", "His Own Afternoon", "A Loose End"], "a smiling wooden giant sitting on a heap of string with a swing in his hand", ["He holds the swing quite still until you get on.", "The patch on his knee is good pine. Somebody climbed up there with a saw."]],
	cello = [["The Low Crossing", "A Bridge of Horsehair", "The Standing Chord", "The Quiet Bank"], "a great cello wedged in stone with its bow laid across a stream bed", ["We crossed one at a time. The third mule had a very good ear.", "The woman at the door asked if we could walk a little more softly."]],
	snail = [["The Moving Parish", "A Silver Mile", "Sunday in Transit", "The Late Arrival"], "a stone snail carrying a whole church street up the curl of its shell", ["The paving behind it was still warm. We took the short way round.", "They ring for supper at the bottom first. It takes a while to get down."]],
	typewriter = [["The Blank Dispatch", "The Waiting Keys", "A Letter Home", "The Last Draft"], "a hillside of blank keys with stone paper spilling down to the road", ["I walked the top row in my muddy boots. There, a letter to my mother.", "Someone has left four pens beside it. A sensible precaution."]],
	balloonwood = [["The Rising Copse", "Seven Small Updrafts", "A Change of Soil", "The Unrooted Elm"], "seven paper balloons tugging a fallen tree by its branches", ["The tree was on the ground at breakfast. My coat is still in it.", "I offered to mend the red one. They said the patch was holding up fine."]],
	mirror = [["The Other Moon", "A Second Evening", "Glass at Midnight", "The Unasked Reflection"], "a cracked hand mirror holding a little range of mountains under a strange moon", ["No matter where I stood, the moon was on my left.", "I left a candle for the people up there. One of their windows lit up."]],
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
	deep = [["The Lampworks Stair", "The Cellar Door of the World", "The Masons' Way Down", "The Crack in the Blue Ice", "The Stair of Sand", "The Garden Door"], "a mouth in a green hill, with steps going down into the dark", ["Two lamps by the door, both out. Warm air comes up, and with it the sound of work.", "Somebody has worn the first step hollow, going down. There is no wear from coming up."]],
	cave = [["Winter's Cellar", "The Undersky", "The Borrowed Beach", "The Hill With Nothing In It", "The Banked Fire", "The Paymaster's Vault"], "a dark mouth in a hillside, and a trail of stones going up to it", ["It has been keeping something cold, and will not say what.", "Look up, and then remember where you are.", "The sea was never asked about it.", "Somebody ought to have checked.", "Do not blow on it.", "Paid in full, and never collected."]],
	spindle = [["The Unwinding", "The Engine of Yesterdays", "The Three Who Turn", "The Quiet Machine"], "an engine that has forgotten to stop", ["It is winding something. The rope goes down.", "One ring fell a long time ago. The other two pretend not to have noticed."]]}
## the great landmark of every country, by its number: [what it is called, what you would say you saw, what is said of it]. Places: world/seats.json (selftest --seats)
const MARK := [["The Reaper's Rest", "a stone giant sitting down in the corn, with a scythe", "He said he would only close his eyes for a moment. The corn has come up two thousand times since."],
	["The Listening Horn", "a horn as big as a hill, grown out of a tree", "It is not for blowing. It is for hearing, and it has heard you."],
	["The Thirteen Bells", "a chalk arch full of bells, over the sea", "Twelve of them ring for the tide. Nobody will say who the thirteenth is for."],
	["The Buoy That Stayed", "a bell as big as a church, in a desert of salt", "It marks a rock. The sea has gone, and it still will not let anybody hit the rock."],
	["The Frozen Stair", "a waterfall stopped halfway down", "The river is only thinking about it."],
	["The Last Delivery", "a sleigh and its team, frozen in mid stride", "Whatever it was carrying, somebody is still at the window."],
	["The Storm's Cradle", "seven towers holding a storm", "They caught it young. It has settled, mostly."],
	["The Giant's Anchor", "an anchor with a village on it", "Nobody has found the ship. Nobody has looked up."],
	["The Unfinished Instrument", "brass rings turning in a roofless tower, round a birch", "She measured everything except how long it would take. The tree was a seed when she began."],
	["The Kite Fair", "a fairground of kites, still flying", "The children grew up. The kites were not told."],
	["The Slow Sundial", "a sundial with a market in its shadow", "The stalls move with the shade. So does the price of fish."],
	["The Overflowing Cup", "basins pouring one into the next, up a tower", "It has been filling the last one for six hundred years."],
	["The Mended Whale", "bones as long as a street, hung with coloured glass", "They could not bring it back, so they made it beautiful."],
	["The Sun's Nest", "a flower that opened round a small sun", "It closes when it is sad. It has not been sad for ages."],
	["The Lantern Tree", "a tree holding up a lantern as big as a house", "It grew towards the light, and then it picked the light up."],
	["The Ten Umbrellas", "a tower of paper umbrellas", "It has rained petals on them every day, and not one drop of rain."],
	["The Nine Reigns", "nine pillars holding up one crown", "They only ever agreed about the oak."],
	["The Staff Left Leaning", "a lantern on a staff as tall as a hill", "He put it down to look for his other glove. There are people living in the other glove."],
	["The Walking Foundry", "a town on legs, having a rest", "It sat down for lunch. The whistle has not gone yet."],
	["The Drowned Bells", "bells in a wheelhouse over black water", "The wheel turns them. The marsh sings along, a little flat."],
	["The Jade Coil", "a serpent of green stone with a flower on its nose", "It is guarding the flower. The flower thinks it is the other way round."],
	["The Drowned Stair", "two waves of stone, and a shell with a light in it", "The sea made it a promise and went out. The lamp is still lit, in case."],
	["The Moon Fisher", "a boat on a tower, with the moon on its line", "He has had it since Tuesday. He is thinking of letting it go."],
	["The Hammer That Fell", "a hammer as tall as a tower, and its anvils still in the air", "He put it down to wipe his forehead. The anvils are being very patient."],
	["The Ember World", "a burning world in a cage of rings", "It is a model. That is what they tell the visitors."],
	["The Heart in the Egg", "a stone egg, held open, with a city in it", "It hums when you are not listening to it."],
	["The Long Procession", "seven robes as tall as towers, carrying one small lamp", "They are not sad. They are only being careful with it."],
	["The Windmother", "a woman made of sails, leaning into the wind", "Everything here leans because she does. Nobody has asked what she is holding back."],
	["The Hill With Its Lights On", "a hill full of windows", "Every one of them has the kettle on."],
	["The Heron Who Keeps the Light", "a heron as tall as a tower, with a lamp in its beak", "It is standing on one leg because the other one is asleep."],
	["The Stag Hedge", "a castle clipped out of a hedge", "The shears are still going. They have opinions about the left antler."],
	["The House of Every Lamp", "a tower built of lamps that came home", "There is a place kept free at the top. Ask who has the last one. Go on."]]
static var all: Array = [] # [kind, name, x, z, turned, height]
static var by := {} # square of 16 km -> which
static var great_n := 0
static var seen := {} # number -> true
static func setup() -> void:
	if not all.is_empty() or not FileAccess.file_exists("res://world/finds.json"): return
	Surrounds.load_()
	all = JSON.parse_string(FileAccess.get_file_as_string("res://world/finds.json"))
	if FileAccess.file_exists("res://world/seats.json"): for q in JSON.parse_string(FileAccess.get_file_as_string("res://world/seats.json")): all.append(["mark", int(q[0]), q[1], q[2], 0., q[3], q[4]])
	if FileAccess.file_exists("res://world/stairs.json"): all.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/stairs.json")))
	if FileAccess.file_exists("res://world/finds2.json"): all.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/finds2.json"))) # last, so that the numbers of the rest stay
	Greats.first = all.size(); all.append_array(Greats.load_()); great_n = all.size()
	if FileAccess.file_exists("res://world/patchwork.json"): all.append_array(JSON.parse_string(FileAccess.get_file_as_string("res://world/patchwork.json")).finds) # the Patchwork's own, after everything
	for q: Dictionary in Caves.load_(): if q.has("wide"): var m: Array = q.mouths[0]; all.append(["cave", int(q.wide), m[0], m[2], deg_to_rad(m[3] + 180.), m[1]]) # the newest, so after all of them
	for i in Realms.load_().size(): var q: Dictionary = Realms.at[i]; all.append(["realm", i, q.x, q.z, q.yaw, q.y, q.room])
	for i in all.size(): (by.get_or_add(Vector2i(floori(all[i][2] / 16384.), floori(all[i][3] / 16384.)), []) as Array).append(i)
static func near(x: float, z: float, r: float) -> Array:
	var out := []; var c := Vector2i(floori(x / 16384.), floori(z / 16384.)); var k := ceili(r / 16384.)
	for j in range(-k, k + 1): for i in range(-k, k + 1): for q: int in by.get(c + Vector2i(i, j), []): if Vector2(all[q][2] - x, all[q][3] - z).length() < r: out.append(q)
	return out
const QUAY := [["Lantern", "Kettle", "Widow's", "Late Tide", "Herring", "Button", "Candle", "Gull's", "Saltglass", "Nine Rope", "Sixpenny", "Driftwood", "Hushed", "Barnacle", "Halfmoon", "Old Anchor", "Teacup", "Mended Net", "Whistle", "Marrow"], ["Stair", "Quay", "Landing", "Hythe", "Steps", "Haven", "Wharf", "Strand"]]
static func title(i: int) -> String:
	if all[i][0] == "harbour": var k := int(all[i][1]) * 37 % 160; return "%s %s" % [QUAY[0][k % 20], QUAY[1][k / 20]]
	if all[i][0] == "mark": return MARK[int(all[i][1])][0]
	if great(i): return Greats.OF[all[i][0]][0][int(all[i][1])]
	if all[i][0] == "realm": return Realms.at[int(all[i][1])].name
	var n: Array = OF[all[i][0]][0]; return n[int(all[i][1]) % n.size()]
static func room(i: int) -> float: return all[i][6] if all[i][0] in ["mark", "realm"] or great(i) else 22. # how far its level ground goes
static func great(i: int) -> bool: return Greats.first >= 0 and i >= Greats.first and i < great_n
static func lore(i: int) -> String: return Realms.at[int(all[i][1])].sub if all[i][0] == "realm" else OF.cave[2][int(all[i][1])] if all[i][0] == "cave" else Greats.OF[all[i][0]][2][int(all[i][1]) % 2] if great(i) else MARK[int(all[i][1])][2] if all[i][0] == "mark" else OF[all[i][0]][2][i % 2]
static func hint(i: int) -> String: return Realms.at[int(all[i][1])].hint if all[i][0] == "realm" else MARK[int(all[i][1])][1] if all[i][0] == "mark" else Greats.OF[all[i][0]][1] if great(i) else OF[all[i][0]][1] # what it looks like from a long way off
static func rumour(x: float, z: float) -> Array: # the nearest nobody has shown you: [what it looks like, where, how far]
	var best := -1; var bd := 60000.
	for i in near(x, z, 60000.): var l := Vector2(all[i][2] - x, all[i][3] - z).length(); if l < bd and not seen.has(i): bd = l; best = i
	return [] if best < 0 else [MARK[int(all[best][1])][1] if all[best][0] == "mark" else Realms.at[int(all[best][1])].hint if all[best][0] == "realm" else Greats.OF[all[best][0]][1] if great(best) else OF[all[best][0]][1], Vector2(all[best][2], all[best][3]), bd]
