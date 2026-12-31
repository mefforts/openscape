class_name Tales extends Node
## The sixteen places by the roads where something happened (models sc_*, tools/scenes.py; Ways.spots stands them up). Nobody explains them. Look closely and you get what can be seen, and which way they were going: the nearest of the great ruins, marked on your map.
const SAW := {
	laststand = ["Nine Shields", "Nine shields in a ring, and all the dents are on the outside. In the last helm somebody has stood a candle. It is a new one."],
	cart = ["The Cart", "The traces were cut, not broken. They saved the horses first. A small coat is drying on the upper wheel, and it is nearly dry."],
	gauntlet = ["The Iron Hand", "A hand from something the size of a hill. A shepherd has walled up the gaps between the fingers. The sheep like it. It keeps the wind off."],
	duel = ["Both of Them", "Each found the way through the other's plate in the same moment. They have been leaning on one another ever since. A wren has nested where the helms touch."],
	table = ["Table for Twelve", "Eleven chairs were pushed back all at once. The twelfth is drawn up neatly, and the candle in front of it is burning."],
	ram = ["The Siege That Stayed", "They left the ram where it stopped, and the tree has closed over it. One bronze eye still shows. The sap has run from it like a tear."],
	furrow = ["Ploughed Round", "One link of a chain, as thick as a horse, coming up out of the field. Nobody has dug to see what is on the other end. The rows go round it, politely."],
	wellhouse = ["Do Not Open", "Boards, then nails, then chains, then a millstone on the top. The last nail is coming up. It is coming up from underneath."],
	graves = ["The Eighth", "Seven graves, filled and marked. The eighth is dug and empty. The digger folded a cloak beside it, and put down the spade with some care."],
	gallows = ["The Lamp on the Beam", "It was built for one thing. Somebody has hung a lamp from it instead, so that people can find the road, and planted flowers in the boot."],
	pyre = ["What Would Not Burn", "It was hot enough to run the iron into the ground. In the middle of it is a small wooden horse, and there is not a mark on it."],
	watch = ["Four Hundred Days", "The marks are cut in fives along the stone, four hundred of them. The hand is steady until the last one. Nobody came to tell him to stop."],
	boat = ["A Long Way From Water", "The hull is half mended and the tools are laid out in order. There is no water for a day in any direction. He seems to have known something."],
	mirrorstone = ["Two Prints", "The stone has parted down the middle, and there is the print of a small hand on either side of it. They match. They were pushing from both sides."],
	bridgehead = ["The Toll", "The bridge went, and the river after it. The box is still full. Nobody has liked to take it, and by now the coins are one coin."],
	throne = ["King for a Day", "Shields, stacked up for a seat, in a hurry. The nails were left in it, points up. Either nobody noticed or everybody did."]}
static var seen := {}
var main; var w: World
var at := [] # [which, true place of what there is to look at], those that stand near by
var here = null
var led := 0 # how many have shown the way to a ruin
var t := 0.

func setup(m) -> void:
	main = m; w = m.world; var c := ConfigFile.new()
	if not Letters.quiet and c.load("user://tales.cfg") == OK: seen = c.get_value("t", "seen", {})
func update(d: float) -> void:
	t -= d; if t > 0.: return
	t = .2; here = null; if w.land == null or w.land.wilds == null or w.land.wilds.towns == null or not main.env.beyond.is_empty() or main.pl.cam_free: return
	var o: Vector2 = w.land.org; var p: Vector3 = main.pl.global_position; var up: Dictionary = w.land.wilds.towns.up
	for k: String in up:
		for q: Array in up[k].get("told", []):
			var r := Vector2(q[1] - o.x - p.x, q[2] - o.y - p.z); if r.length() > 14.: continue
			var a := look(q[0]).rotated(Vector3.UP, q[3]); if Vector2(r.x + a.x, r.y + a.z).length() < 2.7: here = [String(q[0]).substr(3), q[1], q[2]]; return
func look(nm: String) -> Vector3:
	for a in w.load_asset(nm).anchors: if a[0] == "look": return a[1]
	return Vector3.ZERO
func seek(_p: Vector3) -> String: return "" if here == null else "Look closer"
func act() -> void:
	if here == null: return
	var id: String = here[0]; var new_ := not seen.has(id); seen[id] = true; var best := -1; var bd := 1e12
	for i in Greats.at.size():
		var l := Vector2(Greats.at[i][2] - here[1], Greats.at[i][3] - here[2]).length(); if not Greats.told.has(i) and l < bd: bd = l; best = i
	var way := ""
	if best >= 0:
		led += 1
		way = "\n\nWhoever it was had been going %s, towards %s." % [Greats.whither(Vector2(Greats.at[best][2] - here[1], Greats.at[best][3] - here[2])), Greats.OF[Greats.at[best][0]][1]]
		if not Finds.seen.has(Greats.first + best) and not Trade.maps.has(Greats.first + best): Trade.maps[Greats.first + best] = true; way += " You mark it on your map."
	main.ui.page(SAW[id][0], String(SAW[id][1]) + way); Fx.sound(self, "page", -3.)
	if new_: Skills.gain("find", 90.); save_()
	if new_ and seen.size() == SAW.size(): Trade.coin += 300; main.ui.announce("Every Roadside", "you have looked at all sixteen, and nobody has told you anything", 60); main.ui.look_t = 8.
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("t", "seen", seen); c.save("user://tales.cfg")
