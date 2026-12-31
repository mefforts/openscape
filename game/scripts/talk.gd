class_name Talk extends RefCounted
## What the townsfolk say when spoken to. Directions are worked out from where the speaker stands, so they are always true.
const WHO := {jacket = "Passer-by", hoodie = "Night-shift Coder", coat = "Woman in a Long Coat", dress = "Neighbour", suit = "Man Between Meetings", curl = "Student", courier = "Courier", elder = "Old-timer", beanie = "Musician", smith = "Smith", goodwife = "Goodwife", merchant = "Merchant", guard = "Guard of the Hollowcrown", pilgrim = "Pilgrim", maid = "Kitchen Maid",
	trapper = "Trapper", netwife = "Net-mender", caravaneer = "Caravaneer", duneguide = "Dune Guide", ferryman = "Ferryman", teakeeper = "Tea-keeper", founder = "Bell-founder", stoker = "Stoker", sporeling = "Mushroom Farmer", lanternist = "Lantern-grower", falconer = "Falconer", weaver = "Weaver"}
const PLACE := {
	"Vantage City": ["They say the city never learned to sleep. I say nobody ever showed it how.", "Rent's fine. It's the view of the ring they charge you for.", "You can hear the koi if you stand on a roof at three in the morning. They hum.", "I moved here for the quiet. Don't laugh. You haven't heard the jungle.", "If the monorail stops, get off. It only stops when it has seen something.", "Everyone looks up for the first week. Then you stop, and that's when you live here.", "My grandmother remembered when the tall one was only half that tall. She said it did it overnight."],
	"Larkspur": ["We leave the porch lights on. No one remembers who we're expecting.", "The gate counted me twice yesterday. I've been wondering about it.", "That stone on the green fell the night my father was born. The street was built round it. Seemed rude not to.", "Nice evening. They're all nice evenings here. You notice it after a while.", "The horses know you're coming before you do. Ask at the stable.", "You'll want to walk to the city, not ride. The road's better when it's slow."],
	"Hollowcrown Keep": ["The king? Out on the west road, kneeling. He's been there since before the walls had moss.", "Bread's fresh, the soup's older than I am. Mind the soup.", "The bridge out west was the Church's idea. Nobody goes to that church any more.", "Four kings pour in that fountain. I've never once seen it fill.", "If you hear singing on the west bridge, sing something else. Loudly.", "The throne's cut from a piece of the sky. It's cold in summer and it hums in a storm.", "Take a book from the hall if you like. They come back by themselves."]}
const KIND := {guard = ["Move along. Or stay. The wall doesn't mind.", "I watch the west. The others watch me watching the west.", "Green on the horizon again. I write it down. No one reads it."], smith = ["Good steel wants patience. Bad steel wants customers.", "There's a smith past the Vilemarch who sleeps in his own coals. I'd like a word with him about his bellows."], merchant = ["Everything's fresh, everything's honest, and one of those is true.", "I'd take that rod of yours in trade. What's it caught?"], pilgrim = ["I have walked the ring's shadow end to end. It takes a day and it takes a life.", "Someone still trims the wick in the last chapel. I went to thank them. There was no one there. The wick was wet."], courier = ["Can't stop. Well. Can stop.", "I deliver out to the mesa on Thursdays. No one lives there. Someone signs."], elder = ["I was here before the ring was broken. I may be misremembering. It's been broken a very long time.", "Slow down. It's all still there if you walk."], beanie = ["The arch is in B flat. Go and stand under it and tell me I'm wrong.", "I've been trying to write down what the whales sing. It doesn't go on paper."], hoodie = ["It's compiling.", "I've been awake since the last time it rained."], suit = ["I have a nine o'clock. I've had it for eleven years.", "Between us, nobody knows what the company makes."]}
const WHALES := ["The big one has stones off the ring grown into its back. It went through before the arch broke. You can tell it remembers.", "They go through the arch, always the same way round. Nobody has ever seen one turn back.", "When they sing you feel it in your teeth first.", "A boy from the stables set his griffin down on the old one's back. Rode it right round the island. He doesn't talk about anything else now."]
const NIGHT := ["You're out late. So are the lights over the mountains. Look north.", "It's never properly dark now. Not since that green storm opened in the west."]
const RAIN := ["The rain's from the sea. The bad kind comes from the west, and it doesn't make puddles.", "Lovely weather if you're a fish. Try the lake with a rod while it lasts."]
const WIND := ["North", "North-east", "East", "South-east", "South", "South-west", "West", "North-west"]
const HUM := ["You hear that? No, listen. %s. One long note. My gran said there were five of them, and that they were waiting.", "There's a tuning fork taller than my house %s. Nobody dares touch it. You look like you might.", "It hums at night, %s. The dogs sit and face it.", "The ring stopped on a note, they say, and the note went somewhere. Try %s."]
const AFTER := ["Did you see it close? I was hanging out the washing. I just stood there with a sock.", "I'd got used to the gap. I keep looking for it.", "It hums now. Low. The baby sleeps right through.", "My grandmother always said she'd live to see it whole. She's telling everyone she did it.", "They'll want to know who struck it. I'll say it was somebody passing through."]
static var notes := [] # the forks still asleep (game/scripts/mending.gd)
static var whole := false
static var last := {}

static func _one(a: Array, key: String) -> String: # never the same line twice running
	var i := randi() % a.size(); if a.size() > 1 and last.get(key, -1) == i: i = (i + 1) % a.size()
	last[key] = i; return a[i]
static func bearing(from: Vector3, to: Vector2) -> String: return WIND[posmod(roundi(atan2(to.x - from.x, -(to.y - from.z)) / (PI / 4.)), 8)]
static func far_(m: float) -> String: return "just a step" if m < 160. else ("a few minutes' walk" if m < 420. else ("a fair walk" if m < 900. else "a long way, take the horse"))
static func point(from: Vector3, marks: Array, found: Dictionary) -> String:
	var best := []; for m in marks: if not found.has(m[0]) and (m[2] > -2048 or randf() < .15): best.append([Vector2(m[2] - from.x, m[3] - from.z).length(), m])
	if best.is_empty(): return ""
	best.sort_custom(func(a, b): return a[0] < b[0]); var q: Array = best[mini(randi() % 3, best.size() - 1)]; var m: Array = q[1]; var nm: String = m[0]; nm = nm if nm.begins_with("The ") == false else "the " + nm.substr(4); var way := bearing(from, Vector2(m[2], m[3])); var how := far_(q[0]); var t := randi() % 3
	match t:
		0: return "%s? %s of here, %s. They say %s." % [nm[0].to_upper() + nm.substr(1), way, how, m[1]]
		1: return "Go %s, %s, and you'll come to %s. Mind yourself: %s." % [way.to_lower(), how, nm, m[1]]
	return "You've not seen %s? %s of here, %s. My aunt used to say %s." % [nm, way, how, m[1]]
static func line(kind: String, region: String, at: Vector3, marks: Array, found: Dictionary, night: float, rain: float) -> Array:
	var s := ""; var r := randf()
	if whole and r < .40: s = _one(AFTER, "a")
	elif r < .24 and notes.size(): # the nearest that still sleeps
		var n: Array = notes.reduce(func(a, b): return a if Vector2(a[3] - at.x, a[4] - at.z).length() < Vector2(b[3] - at.x, b[4] - at.z).length() else b) if notes.size() > 1 and randf() < .7 else notes.pick_random(); var moves: bool = n[3] == 0. and n[4] == 0.
		s = _one(HUM, "h") % (n[2] if moves else "%s of here, %s" % [bearing(at, Vector2(n[3], n[4])).to_lower(), n[2]])
	elif r < .50: s = point(at, marks, found)
	elif r < .58: s = _one(WHALES, "w")
	elif r < .65 and rain > .3: s = _one(RAIN, "r")
	elif r < .70 and night > .6: s = _one(NIGHT, "n")
	elif r < .82 and KIND.has(kind): s = _one(KIND[kind], kind)
	if s == "": s = _one(PLACE.get(region, PLACE["Larkspur"]), region)
	return [WHO.get(kind, "Stranger"), s]

# ---- the wide world
const OF := {down = ["Roof's got forty years in it. My grandfather said fifty, but he was selling.", "We don't lock doors here. We tried, once. The hinges were insulted.", "Harvest supper's on the square. Bring a chair or a story.", "That gate used to be a granary. Then somebody drove a road through it, politely.", "If a hen follows you out, that's yours now. That's the law."],
	north = ["Mind the icicles. We name the big ones.", "Snow's only weather. It's the quiet after it you dress for.", "My aunt carved the left beast on the gate. My uncle carved the right. They don't speak.", "There's always a fire in the long house. There's always someone's feet in front of it, too.", "The mountain had a name once. We stopped using it when it started answering."],
	sand = ["Shade first, talk after. That's manners.", "The blue on the domes is so the sky knows where to land.", "Water's free. Ice costs. Ice with a leaf in it costs a great deal.", "We build the walls thick, so noon has to knock.", "Every awning here has paid for itself twice and been argued over for ten years."],
	lamp = ["We light them at dusk and nobody remembers who puts them out.", "Take the left side of the bridge. The carp have opinions about the right.", "If a lantern goes dark as you pass, say sorry to it.", "The tea's older than the house. The house is older than the hill, they say.", "You've walked a long way. It shows on your shoes. That's a compliment here."],
	kiln = ["It's only hot until you're used to it. I'm told that takes a lifetime.", "Bronze sings if you let it cool slowly. So did my father.", "We don't sweep up the ash. We file it.", "The gate's a real gear. It turned once. Nobody will say what for.", "Hand on the wall. Feel that? That's the town, thinking."],
	glow = ["Don't step on the little ones. They're listening for the big ones.", "The light's brighter when it's about to rain, or when somebody's lying.", "We grew the gate. It took ninety years, and one very patient goat.", "You get used to the glow. You never get used to the humming.", "Everything here is a mushroom, a friend, or both."],
	steppe = ["We'll be somewhere else by spring. The town comes too.", "The flags are for the wind. It gets lonely, having nothing to push.", "If you can see the smoke, you're already a guest.", "My horse knows three languages. He won't tell you which.", "Tie nothing down that you want to keep. Tie down everything you want to lose."]}
const DAYS := "%s? Follow the road %s. %d kilometres, near enough."
static func greeting(t: Dictionary, z: Dictionary) -> String:
	if t.main: return "the first town of " + (String(z.name) if String(z.name).begins_with("The ") == false else "the " + String(z.name).substr(4))
	return ["a village in %s", "a few roofs and a square, in %s", "somewhere to sleep, in %s", "a place the road goes through, in %s"][int(t.i) % 4] % (String(z.name) if String(z.name).begins_with("The ") == false else "the " + String(z.name).substr(4))
static func country(kind: String, land: Land, night: float, rain: float) -> Array:
	var t: Dictionary = land.town; var z: Dictionary = land.zones[int(t.z)]; var r := randf(); var s := ""; var here := Vector3(t.x, 0, t.q)
	if r < .30: # the next town along
		var n := land.ways.towns.filter(func(q): return q.i != t.i and absf(q.x - t.x) < 60000. and absf(q.q - t.q) < 60000.); n.sort_custom(func(a, b): return Vector2(a.x - t.x, a.q - t.q).length() < Vector2(b.x - t.x, b.q - t.q).length())
		if n.size(): var q: Dictionary = n[mini(randi() % 3, n.size() - 1)]; s = DAYS % [q.n, bearing(here, Vector2(q.x, q.q)).to_lower(), roundi(Vector2(q.x - t.x, q.q - t.q).length() * .00125 + .5)]
	elif r < .44: # something to go and look for
		var f := Finds.rumour(t.x, t.q)
		if f.size(): s = _one(["Have you seen it yet? There's %s, %s of here, %s.", "My cousin swears there's %s, %s of here, %s. My cousin also swears.", "Folk ride out to look at %s. It's %s of here, %s.", "You've the look of someone who'd go and see %s. Go %s, %s."], "f") % [f[0], bearing(here, f[1]).to_lower(), "an hour's walk" if f[2] < 5000. else "%d miles" % roundi(f[2] * .000621)]
	elif r < .54: s = _one(["You're in %s now. You know what they say: %s.", "%s, this is. %s, as my mother used to put it.", "First time in %s? There's a saying. %s."], "z") % [z.name, z.sub]
	elif r < .60: s = "There's something worth seeing %s of here. You'll know it when you're looking up at it." % bearing(here, Vector2(z.at[0], z.at[1])).to_lower()
	elif r < .66 and rain > .3: s = _one(["Come in under something. Anything. We're not proud.", "Good for the roots, bad for the hats."], "cr")
	elif r < .73 and night > .6: s = _one(["Late to be on the road. The road doesn't mind, but still.", "You can see the green light from here on a clear night. Far off, over the sea. We don't talk about it at supper."], "cn")
	elif r < .78 and KIND.has(kind) and kind in ["smith", "merchant", "pilgrim"]: s = _one(KIND[kind], kind)
	if s == "": s = _one(OF[t.way], t.way)
	return [WHO.get(kind, "Stranger") if kind != "guard" else "Watch of " + String(t.n), s]
