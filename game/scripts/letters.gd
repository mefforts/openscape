class_name Letters
## Letters. People in the towns of the wide world ask you to carry them, to someone in another town who has something to say about it. Kept in user://letters.cfg.
const MOST := 3
const FIRST := {down = "Mag Bram Tilda Jory Nell Hobb Wenna Osk", north = "Sigrun Hakk Torva Ulf Ylva Orm Bryn Skadda", sand = "Zahira Omri Safiya Dunn Leilat Kasim Noor Idrun", lamp = "Aiko Bao Mei Shun Ren Hana Tsuji Lian", kiln = "Ember Doss Brunna Grit Cole Vesta Tamp Hild", glow = "Fennel Mott Sprig Lumen Tansy Pip Murk Dew", steppe = "Altan Borte Chagan Saran Temur Oyun Dzol Naran"}
const LAST := {down = "Thistle Underbough Pepperday Marrow Latch Copperfield", north = "Longwinter Ravensdottir Ironkettle Halfaxe Snowborn", sand = "of the Nine Wells al-Dusk Bluetile Farwalker of the Shade", lamp = "Paperlantern Still Carpwatcher Ninebells Teahouse", kiln = "Hammerfall Ashby Slowbronze Tongs Cinder", glow = "Softcap Underleaf Moonpot Gillwright Hush", steppe = "Swiftmare Skydrum Two-Horses Longgrass Windward"}
const KEEP := {down = "Honey cake in a cloth", north = "Small carved bear", sand = "Blue tile", lamp = "Folded paper crane", kiln = "Thumb-sized bronze bell", glow = "Jar of light", steppe = "Braided ribbon"}
## [what the one who writes says of it, what the one who reads it says]
const TALES := [
	["We fell out over a goat, nineteen years back. I'd like to stop now.", "He's sorry about the goat? He's sorry. Well. It was a terrible goat."],
	["It's a recipe. She'll say it's wrong. It isn't.", "It's wrong. I'll make it anyway. She always did put in too much ginger."],
	["Don't shake it. It's only paper. Just don't shake it.", "Oh, it's a pressed moth. He remembered the moth."],
	["Tell nobody it came from me. You can tell them it's urgent.", "I know that handwriting. Tell him yes. No. Don't tell him anything. Tell him yes."],
	["It's a bill. Look sad when you hand it over, it helps.", "You looked very sad. It's nearly worth paying."],
	["We're having a baby. I mean we've had one. I've been meaning to write.", "A baby? It says here she's four."],
	["He bet me I'd never write. So that's a letter, that is. That's all it says.", "It says 'a letter'. That's all it says. I owe that fool a cow."],
	["It's the last page of a book I borrowed. I kept it by mistake. For a while.", "Eleven years I've been wondering who did it! ...The aunt. Of course it was the aunt."],
	["Just a map. She said she'd come if she only knew the way.", "He's drawn the whole road, look. Every tree. I'd best pack."],
	["My mother's button. My sister should have it. We've been taking turns.", "Is it my turn already? Hello, button."],
	["I've written down what I saw on the hill. I want somebody else to have read it.", "...Thank you. If you see a light up there, don't wave. That's what it says. Don't wave."],
	["He's my oldest friend and I owe him one move. We play by post.", "Bishop takes. Bishop takes! Sixteen weeks I've waited for that, and I never saw it."],
	["It's a song. I can't send the tune, so she'll have to guess.", "I know this. I know how this goes. She used to hum it over the washing."],
	["Tell him the bees are fine. He'll know. He worries.", "The bees are fine! Sit, sit down, have something. The bees are fine."],
	["Nothing in it. She likes to get post.", "Empty again. Bless him. I've a whole drawer of these."],
	["It's a key. I don't know what to. It came with a note saying the note was for him.", "So that's where it went. No, I don't know either. But now it's here, isn't it."],
	["I said some things about her soup.", "He says it was the best soup he ever ate and he was frightened of it. That's the nicest thing anyone's said."],
	["It wants signing. In two places. Everything wants signing in two places.", "Hold still, I need your back. There. And there. Done, we own a boat."],
	["I was going to ask her in person. Then I saw how far it was.", "He's asked me. By post! I'm going to make him wait a week. ...A day. Have you a pencil?"],
	["Seeds. My grandfather's beans. They don't care for our soil any more.", "They'll like it here. Come back in the spring. I'll owe you a bowl."],
	["It's a drawing of our street, for when he forgets what he left.", "She's put herself in the window. That's not how the street looks. That's how it looks to come home to."],
	["You'll laugh. It's a joke. It takes two letters, this is the second half.", "...'So the horse says, I know, I married her!' Oh, that's awful. Oh, that's very good."]]
const RANK := [[0, "nobody in particular"], [1, "somebody going that way"], [3, "a runner"], [7, "a rider"], [15, "a post-rider"], [30, "the mail"], [60, "the long road itself"], [120, "the reason people write"]]
static var held: Array = [] # {to, who, tale, from}
static var done := 0
static var told := {} # tales already carried
static var stamps := {} # towns delivered to
static var quiet := false
static var friends := {} # animals that have let you ride them: kind -> coat
static var steed := "" # and the one that comes when called; nobody = the horse
static var gifts := {} # what you have brought back from behind the lone doors (elsewhere.gd)
static func load_() -> void:
	var c := ConfigFile.new(); if quiet or c.load("user://letters.cfg") != OK: return
	held = c.get_value("l", "held", []); done = c.get_value("l", "done", 0); told = c.get_value("l", "told", {}); stamps = c.get_value("l", "stamps", {}); friends = c.get_value("l", "friends", {}); steed = c.get_value("l", "steed", ""); gifts = c.get_value("l", "gifts", {})
static func save_() -> void:
	if quiet: return
	var c := ConfigFile.new(); c.set_value("l", "held", held); c.set_value("l", "done", done); c.set_value("l", "told", told); c.set_value("l", "stamps", stamps); c.set_value("l", "friends", friends); c.set_value("l", "steed", steed); c.set_value("l", "gifts", gifts); c.save("user://letters.cfg")
static func rank() -> String:
	var s := ""; for q in RANK: if done >= q[0]: s = q[1]
	return s
static func somebody(way: String) -> String: var a: PackedStringArray = FIRST[way].split(" "); var b: PackedStringArray = LAST[way].split(" ") if way != "sand" else PackedStringArray(["of the Nine Wells", "al-Dusk", "Bluetile", "Farwalker", "of the Shade"]); return a[randi() % a.size()] + " " + b[randi() % b.size()]
static func to_town(i: int): # the letter for this town, if you have one
	for l in held: if int(l.to) == i: return l
	return null
static func give(land: Land, t: Dictionary) -> String: # somebody hands you one, or "" if there is nobody to write to
	if held.size() >= MOST + Skills.lv("post") / 10 or held.any(func(l): return int(l.from) == int(t.i)): return ""
	var near := land.ways.towns.filter(func(q): return q.i != t.i and to_town(q.i) == null and Vector2(q.x - t.x, q.q - t.q).length() < 60000.); if near.is_empty(): return ""
	near.sort_custom(func(a, b): return Vector2(a.x - t.x, a.q - t.q).length() + (30000. if stamps.has(int(a.i)) else 0.) < Vector2(b.x - t.x, b.q - t.q).length() + (30000. if stamps.has(int(b.i)) else 0.))
	var q: Dictionary = near[mini(randi() % 4, near.size() - 1)]; var free := range(TALES.size()).filter(func(i): return not told.has(i)); if free.is_empty(): told.clear(); free = range(TALES.size())
	var k: int = free.pick_random(); told[k] = true; var l := {to = int(q.i), who = somebody(q.way), tale = k, from = int(t.i)}; held.append(l); save_()
	return "Going anywhere near %s? This is for %s. %s, %d kilometres or so. %s" % [q.n, l.who, Talk.bearing(Vector3(t.x, 0, t.q), Vector2(q.x, q.q)), roundi(Vector2(q.x - t.x, q.q - t.q).length() * .00125 + .5), TALES[k][0]]
static func take(l: Dictionary, t: Dictionary) -> Array: # delivered: [who, what they say, what they press into your hand]
	held.erase(l); done += 1; stamps[int(t.i)] = true; save_(); return [l.who, TALES[int(l.tale)][1], KEEP[t.way]]
static func nearest(land: Land, x: float, z: float) -> Array: # [letter, town, metres] of the one you are closest to delivering
	var out := []; var bd := INF
	for l in held: var t: Dictionary = land.ways.towns[int(l.to)]; var d := Vector2(t.x - x, t.q - z).length(); if d < bd: bd = d; out = [l, t, d]
	return out
