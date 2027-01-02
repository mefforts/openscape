class_name Tour extends CanvasLayer
## The guided film and the benchmark are the same flight: sixteen chapters baked by tools/flight.py, which proves the camera never touches geometry; one that swims with the sky-whales; three that race over the wide world; and eight worked out from the places they show.
var m: Node
## and three over the wide world: from [km east, km south], heading, then speed and height at the start and at the end
const WIDE := [
	{id = "road", title = "The Windroad", sub = "a day's walk, every ten seconds", hour = 16.8, weather = "Clear", drift = .01, secs = 26, path = [], wide = [-22., -122.], yaw = 0., pitch = -.15, rush = [260., 260., 900., 620.], ride = true},
	{id = "steppe", title = "The Violet Steppe", sub = "the wind combs it all one way", hour = 17.3, weather = "Clear", drift = .02, secs = 16, path = [], wide = [-134., -101.], yaw = 50., pitch = -.05, rush = [22., 9., 34., 16.]},
	{id = "vale", title = "Blossom Vale", sub = "it never quite finishes being spring", hour = 9.6, weather = "Clear", drift = .02, secs = 16, path = [], wide = [116., -10.], yaw = -30., pitch = -.06, rush = [20., 16., 36., 26.]}]
## and eight beside something out there: a town, a hillwalker, a wonder. keys: metres in front of it, to its side, up; then the same for what to look at
const STREET := [[152, 0, 2.5, 70, 0, 6], [112, 0, 2.7, 20, 0, 6], [74, -.6, 2.9, 0, 0, 6], [42, -2.2, 3.4, -4, 3, 6], [22, -4.5, 7.5, -8, 6, 6], [4, -19, 17, -4, 8, 4], [-20, -44, 30, 6, 14, 2]]
const ROUND := [[80, -24, 2.6, 0, 0, 10], [62, -13, 3.4, 0, 0, 12], [47, 3, 6, 0, 0, 13], [40, 21, 11, 0, 0, 12], [35, 37, 19, 0, 0, 10]]
const NEAR := [
	{id = "walkers", title = "The Hillwalkers", sub = "they were hills first", hour = 8.2, weather = "Clear", drift = .01, secs = 19, path = [], site = ["giant", "Goldenmere Downs"], keys = [[78, -34, 3, 0, 0, 17], [56, -27, 4, 0, 0, 18], [34, -24, 7, 0, 0, 19], [6, -31, 17, 0, 0, 22], [-28, -38, 33, 4, 0, 20], [-70, -44, 44, 30, 0, 12]]},
	{id = "haywain", title = "Haywain", sub = "market day, every day", hour = 10.3, weather = "Clear", drift = .01, secs = 21, path = [], site = ["town", "Haywain"], keys = STREET},
	{id = "lamps", title = "Paper Bark", sub = "nobody here has ever put a lamp out", hour = 18.75, weather = "Clear", drift = .012, secs = 18, path = [], site = ["town", "Paper Bark"], keys = STREET},
	{id = "glow", title = "Listening", sub = "it is not the trees who are", hour = 21., weather = "Clear", drift = .01, secs = 16, path = [], site = ["town", "Listening"], keys = STREET},
	{id = "f_giant", title = "", sub = "", hour = 17.4, weather = "Clear", drift = .01, secs = 11, path = [], site = ["giant_", 0], keys = ROUND},
	{id = "f_orrery", title = "", sub = "", hour = 16.4, weather = "Clear", drift = .01, secs = 11, path = [], site = ["orrery", 7], keys = ROUND},
	{id = "f_dragon", title = "", sub = "", hour = 19.7, weather = "Clear", drift = .01, secs = 11, path = [], site = ["dragon", 1], keys = ROUND},
	{id = "f_door", title = "", sub = "", hour = 20.9, weather = "Clear", drift = .01, secs = 11, path = [], site = ["door", 6], keys = ROUND}]
## and what is alive: the great landmarks, somebody on his rounds, and the hero at work. Not part of the benchmark. arm: which blade; wear: what the hero has on
const FILM := [
	{id = "z_stir", title = "The Sea Between", sub = "what is under it is older than either of them", hour = 18.35, weather = "Clear", drift = .012, secs = 15, path = [], rise = true},
	{id = "z_rise", title = "", sub = "", hour = 18.7, weather = "Clear", drift = .012, secs = 21, path = [], rise = true},
	{id = "z_open", title = "The First Lamp", sub = "it was lit so that the lands could see one another", hour = 19.4, weather = "Clear", drift = .02, secs = 24, path = [], rise = true},
	{id = "z_far", title = "", sub = "", hour = 20.8, weather = "Clear", drift = .02, secs = 14, path = [], rise = true},
	{id = "z_home", title = "Good Morning", sub = "there is a great deal to walk to", hour = 5.72, weather = "Clear", drift = .055, secs = 20, path = [], rise = true},
	{id = "x_first", title = "The Unlit", sub = "the lamps went out, and what they lit went on walking", hour = 18.1, weather = "Clear", drift = .01, secs = 19, path = [], live = "old", arm = 0, wear = []},
	{id = "m_storm", title = "", sub = "", hour = 18.6, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 6], keys = []},
	{id = "m_heron", title = "", sub = "", hour = 19.3, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 29], keys = []},
	{id = "m_kites", title = "", sub = "", hour = 10.2, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 9], keys = []},
	{id = "m_coil", title = "", sub = "", hour = 9., weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 20], keys = []},
	{id = "m_ember", title = "", sub = "", hour = 20.4, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 24], keys = []},
	{id = "m_titan", title = "", sub = "", hour = 17.6, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 17], keys = []},
	{id = "m_moon", title = "", sub = "", hour = 21.2, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 22], keys = []},
	{id = "m_robes", title = "", sub = "", hour = 17.9, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 26], keys = []},
	{id = "m_reigns", title = "", sub = "", hour = 9.4, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 16], keys = []},
	{id = "m_lamps", title = "", sub = "", hour = 19.2, weather = "Clear", drift = .01, secs = 12, path = [], site = ["mark", 31], keys = []},
	{id = "e_thanks", title = "Lanterns", sub = "they let them go on clear nights, for no reason at all", hour = 21., weather = "Clear", drift = .02, secs = 17, path = [], site = ["mark", 14], keys = [], thanks = 14},
	{id = "x_keeper", title = "The Last Lamplighter", sub = "still on his rounds, because he likes them", hour = 21.3, weather = "Clear", drift = .01, secs = 22, path = [], live = "keeper", road = 312600},
	{id = "x_vile", title = "The Vilemarch", sub = "it is rude to stare, and they would know", hour = 13., weather = "Clear", drift = .01, secs = 18, path = [], live = "old", lamp = 3, arm = 1, wear = ["h_antler", "", ""], off = 200.},
	{id = "x_tyrant", title = "The Tyrant of the Vilemarch", sub = "nobody ever finished his chair", hour = 14.2, weather = "Clear", drift = .01, secs = 26, path = [], live = "old", lamp = 6, arm = 0, wear = ["h_lantern", "b_wings", "s_drake"], off = 0.},
	{id = "x_ever", title = "The Everkiln", sub = "where the weather is made, and the stone, and the fire", hour = 18., weather = "Clear", drift = .01, secs = 18, path = [], live = "old", lamp = 9, arm = 2, wear = ["", "b_kiln", ""], off = 200.},
	{id = "x_lord", title = "The Lord of the Everkiln", sub = "he banked the first fire, and he has never sat down since", hour = 18.4, weather = "Clear", drift = .01, secs = 26, path = [], live = "old", lamp = 11, arm = 1, wear = ["h_heron", "", "s_lamp"], off = 180.},
	{id = "x_winter", title = "The Winter That Walked", sub = "it found somebody's house on the way, and has been careful with it ever since", hour = 10.2, weather = "Clear", drift = .01, secs = 22, path = [], live = "old", lamp = 12, wide = [91.77, -197.1], arm = 0, wear = ["", "b_hut", ""], off = 30.},
	{id = "x_noon", title = "The Buried Noon", sub = "they built her to hold the sun still for one afternoon", hour = 16.2, weather = "Clear", drift = .01, secs = 22, path = [], live = "old", lamp = 13, wide = [-127.16, 85.5], arm = 1, wear = ["h_noon", "", ""], off = 120.},
	{id = "x_root", title = "Grandmother Root", sub = "she grew round a chapel, and kept the window", hour = 17.7, weather = "Clear", drift = .01, secs = 22, path = [], live = "old", lamp = 14, wide = [193.74, 166.23], arm = 2, wear = ["", "", "s_garden"], off = 200.},
	{id = "x_bell", title = "The Bell Nobody Rang", sub = "so it went to see why", hour = 18.1, weather = "Clear", drift = .01, secs = 22, path = [], live = "old", lamp = 15, wide = [-40.37, 184.4], arm = 2, wear = ["h_bell", "", ""], off = 60.},
	{id = "h_bees", title = "Come In", sub = "there is somebody behind every door", hour = 10, weather = "Clear", drift = .0, secs = 6, path = [], den = "down_b"},
	{id = "h_boat", title = "", sub = "", hour = 15, weather = "Clear", drift = .0, secs = 6, path = [], den = "north_b"},
	{id = "h_clock", title = "", sub = "", hour = 18.6, weather = "Clear", drift = .0, secs = 6, path = [], den = "sand_b"},
	{id = "h_tree", title = "", sub = "", hour = 21.5, weather = "Clear", drift = .0, secs = 6, path = [], den = "glow_b"},
	{id = "h_glass", title = "", sub = "", hour = 20, weather = "Clear", drift = .0, secs = 6, path = [], den = "kiln_b"},
	{id = "h_hats", title = "Goods", sub = "one shop to a town, and nobody has ever left with only one hat", hour = 11, weather = "Clear", drift = .0, secs = 6, path = [], den = "down_s"},
	{id = "h_kites", title = "", sub = "", hour = 16, weather = "Clear", drift = .0, secs = 6, path = [], den = "steppe_s"},
	{id = "h_globe", title = "", sub = "", hour = 18.4, weather = "Clear", drift = .0, secs = 6, path = [], den = "lamp_s"},
	{id = "h_light", title = "", sub = "", hour = 21.5, weather = "Clear", drift = .0, secs = 6, path = [], den = "glow_s"},
	{id = "x_works", title = "The Drowned Lampworks", sub = "every lamp there ever was began here", hour = 20., weather = "Clear", drift = 0., secs = 24, path = [], live = "deep", which = 0, arm = 1, wear = ["h_lantern", "b_kiln", "s_lamp"]},
	{id = "x_cellar", title = "The Cellar of the World", sub = "under the oldest tree, everything is put by for later", hour = 20., weather = "Clear", drift = 0., secs = 24, path = [], live = "deep", which = 1, arm = 0, wear = ["h_moth", "b_wings", "s_leaf"]},
	{id = "x_kiln", title = "The Kiln Beneath", sub = "the masons were not born; they were fired", hour = 20., weather = "Clear", drift = 0., secs = 24, path = [], live = "deep", which = 2, arm = 2, wear = ["h_heron", "b_quiver", "s_drake"]},
	{id = "x_song", title = "The Hall That Froze Mid-Song", sub = "it is one note, and it has been going on for four hundred years", hour = 20., weather = "Clear", drift = 0., secs = 24, path = [], live = "deep", which = 3, arm = 1, wear = ["h_lantern", "b_hut", ""]},
	{id = "x_hours", title = "The Court of Buried Hours", sub = "it is always a quarter to noon in here", hour = 20., weather = "Clear", drift = 0., secs = 24, path = [], live = "deep", which = 4, arm = 0, wear = ["h_noon", "b_wings", ""]},
	{id = "x_garden", title = "The Greenhouse That Kept Going", sub = "it sank in a night, and the plants never noticed", hour = 20., weather = "Clear", drift = 0., secs = 24, path = [], live = "deep", which = 5, arm = 2, wear = ["h_moth", "", "s_garden"]}]
## the world with no game in it: the great ones standing where they stand, the lit places under the ground, and the Patchwork. They take the place of the fights
const QUIET := [
	{id = "n_wagons", title = "The Ring of Wagons", sub = "they circled them against the dark, and the dark sat down with them", hour = 18.7, weather = "Clear", drift = .012, secs = 15, path = [], site = ["spot", -1052.5, NAN, -62.7, .29], keys = [[34, 9, 3.2, 0, 0, 2.], [22, 5, 2.5, 0, -1, 1.6], [12, 1, 2.6, 0, 0, 1.3], [7.5, 3.5, 6., -3, -1, .6]]},
	{id = "n_lists", title = "The Lists", sub = "the last joust ended in a draw, and then in a picnic", hour = 9.2, weather = "Clear", drift = .012, secs = 15, path = [], site = ["spot", -852.3, NAN, -569.8, -.36], keys = [[50, 14, 4., 0, 0, 3.], [32, 9, 3., 0, -2, 2.], [14, 11, 3.4, -10, -3, 1.6], [-4, 19, 8., -6, -2, 1.]]},
	{id = "n_last", title = "Last Showing", sub = "the film ended in the spring, and nobody has liked to say so", hour = 22.3, weather = "Clear", drift = .0, secs = 18, path = [], site = ["spot", 681., NAN, 1011.7, -2.72], keys = [[44, 22, 11., -14, 0, 7.], [30, 13, 6.5, -16, 0, 7.], [18, 8, 4.2, -18, 0, 7.5], [7, 1, 2.4, -22, 0, 8.5]]},
	{id = "p_bridge", title = "The Patchwork", sub = "one square kilometre of every country, sewn together", hour = 9.3, weather = "Clear", drift = .012, secs = 24, path = [], wide = [.20, 1.5], yaw = 187., pitch = -.07, rush = [34., 46., 190., 190.]},
	{id = "p_horn", title = "", sub = "", hour = 16.6, weather = "Clear", drift = .012, secs = 20, path = [], site = ["spot", 1640., 664., 7304., 0.], keys = [[-700, 2300, -330, 0, 0, -230], [250, 1900, -190, 0, 0, -190], [1050, 1300, -20, 0, 0, -150], [1250, 350, 150, 0, 0, -130], [900, -600, 290, 0, 0, -160]]},
	{id = "p_door", title = "Any Door Will Do", sub = "the other side is two hundred kilometres away", hour = 10.2, weather = "Clear", drift = .0, secs = 9, path = [], site = ["door", 15, 0], keys = [[30, -11, 3.2, 0, 0, 4], [19, -4, 2.6, 0, 0, 3.6], [9, 0, 2.2, 0, 0, 3.], [2.4, 0, 2., -4, 0, 2.3]]},
	{id = "p_there", title = "", sub = "", hour = 10.2, weather = "Clear", drift = .01, secs = 13, path = [], site = ["door", 15, 1], keys = [[2.4, 0, 2., 30, 0, 3.], [9, 1, 2.6, 50, 0, 5], [20, 4, 6, 70, 0, 8], [38, 6, 15, 110, 0, 12]]},
	{id = "g_tyrant", title = "The Tyrant of the Vilemarch", sub = "nobody ever finished his chair", hour = 14.2, weather = "Clear", drift = .01, secs = 17, path = [], stand = 6},
	{id = "g_lord", title = "The Lord of the Everkiln", sub = "he banked the first fire, and he has never sat down since", hour = 18.4, weather = "Clear", drift = .01, secs = 17, path = [], stand = 11},
	{id = "g_winter", title = "The Winter That Walked", sub = "it found somebody's house on the way, and has been careful with it ever since", hour = 10.2, weather = "Clear", drift = .01, secs = 17, path = [], stand = 12, wide = [91.77, -197.1]},
	{id = "g_noon", title = "The Buried Noon", sub = "they built her to hold the sun still for one afternoon", hour = 16.2, weather = "Clear", drift = .01, secs = 17, path = [], stand = 13, wide = [-127.16, 85.5]},
	{id = "g_root", title = "Grandmother Root", sub = "she grew round a chapel, and kept the window", hour = 17.3, weather = "Clear", drift = .01, secs = 17, path = [], stand = 14, wide = [193.74, 166.23]},
	{id = "g_bell", title = "The Bell Nobody Rang", sub = "so it went to see why", hour = 17.6, weather = "Clear", drift = .01, secs = 17, path = [], stand = 15, mid = .30, wide = [-40.37, 184.4]},
	{id = "u_works", title = "The Drowned Lampworks", sub = "every lamp there ever was began here", hour = 20., weather = "Clear", drift = 0., secs = 17, path = [], under = 0},
	{id = "u_cellar", title = "The Cellar of the World", sub = "under the oldest tree, everything is put by for later", hour = 20., weather = "Clear", drift = 0., secs = 17, path = [], under = 1},
	{id = "u_kiln", title = "The Kiln Beneath", sub = "the masons were not born; they were fired", hour = 20., weather = "Clear", drift = 0., secs = 17, path = [], under = 2},
	{id = "u_song", title = "The Hall That Froze Mid-Song", sub = "it is one note, and it has been going on for four hundred years", hour = 20., weather = "Clear", drift = 0., secs = 17, path = [], under = 3},
	{id = "u_hours", title = "The Court of Buried Hours", sub = "it is always a quarter to noon in here", hour = 20., weather = "Clear", drift = 0., secs = 17, path = [], under = 4},
	{id = "u_garden", title = "The Greenhouse That Kept Going", sub = "it sank in a night, and the plants never noticed", hour = 20., weather = "Clear", drift = 0., secs = 17, path = [], under = 5}]
## places with weather of their own (realms.gd), a street in one of the cities and a hall under a great ruin
const REALMS := [
	{id = "r_bough", title = "The Evening Bough", sub = "the sun has been just about to set since anybody started counting", hour = 18.55, weather = "Clear", drift = .01, secs = 20, path = [], site = ["realm", "bough"], keys = [[900, 20, 6, 0, 0, 150], [700, -30, 26, 0, 0, 190], [560, -330, 130, 0, 0, 215], [300, -660, 260, 0, 0, 225], [-60, -760, 330, 0, 0, 220]]},
	{id = "r_crown", title = "The Cold Crown", sub = "everyone who ever lost a war here is still on duty", hour = 20.6, weather = "Clear", drift = .01, secs = 20, path = [], site = ["realm", "crown"], keys = [[1500, 60, 30, 0, 0, 190], [1050, -20, 70, 0, 0, 200], [680, -300, 190, 0, 0, 210], [260, -640, 330, 0, 0, 200]]},
	{id = "r_acres", title = "The Unmoored Acres", sub = "the land let go, one field at a time, and nobody had the heart to tell the farmers", hour = 17.2, weather = "Clear", drift = .01, secs = 20, path = [], site = ["realm", "acres"], keys = [[460, 40, 12, 0, 0, 110], [330, -90, 80, 0, 0, 190], [210, -300, 210, 0, 0, 270], [-120, -430, 350, 0, 0, 300]]},
	{id = "r_muster", title = "The Red Muster", sub = "they camped here for one night, ninety years ago", hour = 17.5, weather = "Clear", drift = .01, secs = 20, path = [], site = ["realm", "muster"], keys = [[880, 43, 7, 520, 20, 40], [690, 34, 7, 300, 8, 45], [480, 22, 12, 0, 0, 48], [300, -40, 40, 0, 0, 52], [120, -230, 95, 0, 0, 50]]},
	{id = "r_tide", title = "The Gilded Tide", sub = "nobody has gone to bed since it was founded", hour = 17.45, weather = "Clear", drift = .01, secs = 26, path = [], site = ["realm", "tide"], keys = [[244.2, 30.0, 1.0, 217.2, 115.5, 4], [224.7, 100.1, 0.9, 167.8, 179.9, 5], [185.7, 161.4, 0.9, 100.1, 224.7, 5], [130.4, 208.6, 1.3, 25.7, 244.7, 8], [76.0, 234.0, 16, 60, 120, 40], [150, 300, 70, 0, 20, 80], [330, 230, 130, 0, 0, 90]]},
	{id = "r_sun", title = "The Sunken Sun", sub = "they built it a house so that it would stay", hour = 17.35, weather = "Clear", drift = .01, secs = 20, path = [], site = ["realm", "sun"], keys = [[860, 5, 5, 0, 0, 90], [560, 0, 6, 0, 0, 110], [330, 0, 10, 0, 0, 125], [270, -210, 110, 0, 0, 120], [60, -400, 215, 0, 0, 130]]},
	{id = "r_street", title = "Octobermarket", sub = "thirty-two towns were asked if they would like to be cities, and nobody thought it over", hour = 16.9, weather = "Clear", drift = .015, secs = 16, path = [], site = ["spot", 118876.8, NAN, -86495.2, 1.087], keys = [[0, 0, 2.2, 60, 0, 5], [18, 0, 2.3, 80, 0, 7], [36, 0, 3.4, 100, 0, 9], [52, 0, 20, 160, 0, 10], [64, -4, 52, 220, 0, 8]]},
	{id = "r_dome", title = "Under the Great Ruins", sub = "there are thirty-two of them, and every one left the door open", hour = 12., weather = "Clear", drift = .0, secs = 16, path = [], site = ["spot", 19736.4, -79.4, -232332.7, 2.466], cave = true, keys = [[54, 3, 0, 27, 0, 13], [50, 8, 3, 26, 0, 14], [43, 15, 9, 26, 0, 14], [30, 19, 15, 26, 0, 12]]}]
var one: Foe # whose portrait this is
func _sit(c: Dictionary) -> void: # somebody great, and the hero in front of them, to show how great
	var k: int = c.stand; var key := Fray.old(k); var R: Fray = m.fray; var L: Array = Fray.OLD[k]; var o: Vector2 = m.world.land.org; if R.camps.has(key): R.strike_camp(key)
	R.pitch(key, L[0], L[1], L); one = null; for f: Foe in R.camps[key].foes: if f.D.has("boss"): one = f
	if one == null: return
	var a := one.yaw; var h: float = one.D.h; var q: Vector2 = L[0] - o + Vector2(sin(a), cos(a)) * (h * 1.5 + 4.); m.pl.set_mount(""); m.pl.global_position = Vector3(q.x, m.world.height(q.x, q.y), q.y); m.pl.body.rotation = Vector3(0, a, 0)
func _portrait(c: Dictionary, t: float) -> void:
	if one == null or not is_instance_valid(one): return
	var u: float = t / c.secs; u = u * u * (3. - 2. * u); var h: float = one.D.h; var a: float = one.yaw + lerpf(.16, 1.05, u); var g := one.global_position; var r := lerpf(h * 1.5 + 10.5, h * 1.25 + 3., u); var p := g + Vector3(sin(a) * r, 0, cos(a) * r); p.y = maxf(m.world.height(p.x, p.z) + lerpf(1.5, h * .34, u), g.y + .8); m.pl.cam.global_position = p; m.pl.cam.look_at(g + Vector3.UP * h * c.get("mid", lerpf(.56, .60, u)), Vector3.UP)
	m.pl.visible = true; m.pl.body.visible = true; m.pl.hero.visible = true; m.pl.hero.position = Vector3.ZERO; m.pl.hero.hero(get_process_delta_time(), {speed = 0., vel = Vector3.ZERO, vy = 0., ground = true, mount = "", glide = false, swim = false, dive = 0., turn = 0., tool = "", tp = 0.})
func _below(c: Dictionary, t: float) -> void: # three looks at a place under the ground: where one comes in, half way, and what lives at the end of it
	var D: Deep = m.deep; if D.at < 0: return
	var s: float = c.secs / 3.; var i := mini(int(t / s), 2); var u: float = t / s - i; var k: int = [0, 2, 4][i]; var b: Vector3 = D.mid(k); var f: Vector3 = (D.mid(k - 1) if k else Vector3(0, b.y, 0)) - b; var a: float = atan2(f.x, f.z) + [.12, -.6, .45][i] + [-.28, .8, -.7][i] * u; var r: float = [8.5, 11., 13.][i] - 2. * u; var at: Vector3 = D.room.position + b + Vector3.UP * [3., 3.4, 3.2][i]
	var p: Vector3 = at + Vector3(sin(a) * r, [1.2, 2.6, -1.4][i] + u * .8, cos(a) * r); var hit := D._cast(at, p); if hit.size(): p = at.lerp(hit.position, .9)
	m.pl.cam.global_position = p; m.pl.cam.look_at(at + Vector3.UP * .3, Vector3.UP); m.pl.global_position = D.room.position + b + Vector3.DOWN * 3.; black.color.a = maxf(black.color.a, maxf(1. - u * s / .35, 1. - (1. - u) * s / .35) if t > .9 else 0.)

var kept := {} # what was so before the hero went to work for the camera
var lamp := Vector2i.ZERO
var turn := 0.
var mid := Vector3.INF
func _stage(c: Dictionary) -> void:
	var R: Fray = m.fray; if R == null: return
	kept = {lit = Fray.lit.duplicate(), felled = Fray.felled, coin = Trade.coin, on = Wear.on.duplicate(), still = Skills.still, freed = Keeper.freed, hard = R.hard, arm = R.arm}; Skills.still = true; Keeper.freed = false; mid = Vector3.INF; var P: Player = m.pl; var o: Vector2 = m.world.land.org
	if c.live == "keeper":
		var k := int(c.road) * 4; var q: PackedFloat32Array = m.world.land.ways.pts; if R.keeper: R.keeper.queue_free(); R.keeper = null
		R.walk(Vector3(q[k] - o.x, 0, q[k + 2] - o.y), 0.); if R.keeper: R.keeper.told = true; R.keeper._along(.1); R.keeper._along(.1); return
		return
	Wear.on = Wear.BARE.duplicate(); for w: String in c.wear: if w != "": Wear.on[w[0]] = w
	m.wear.dress(); P.set_mount("")
	if c.live == "old":
		var k: int = c.get("lamp", 0); var key := Fray.old(k); lamp = key; Fray.lit.erase(key); if R.camps.has(key): R.strike_camp(key)
		var L: Array = Fray.OLD[k] if k else [Fray.OLD[0][0], "Hearthwood", "husk reed husk hound husk mason", 1.1]; var y0 := deg_to_rad(c.get("off", 0.)); var q: Vector2 = L[0] - o + Vector2(sin(y0), cos(y0)) * 19. if k else Vector2(-162, 146)
		P.warp(Vector3(q.x, m.world.height(q.x, q.y) + .2, q.y), y0 if k else -1.1); R.pitch(key, L[0], L[1], L); for f: Foe in R.camps[key].foes: if f.D.has("boss"): f.hp = f.full * .52; f.state = "hunt"; f.t = 0.; f.seen = 9.
	else:
		P.global_position = Vector3(0, Deep.UP, 0); m.deep.build(c.which, Vector3(0, Deep.UP, 0)); for i in 4: m.deep.gates[i].visible = false
		m.deep.open = 4; m.deep.told = 4; m.deep.chamber(4); m.deep.helped = 2; m.deep.boss.hp = m.deep.boss.full * .66; P.warp(m.deep.room.position + m.deep.mid(4) + Vector3(0, .3, 14), 0.)
	R.draw_arm(c.arm); R.hp = 100.; R.sips = 3; R.glow = 40.; R.bot = .8; P.set_process(true)
func _peek(c: Dictionary, t: float) -> void: # in at a door, slowly
	var H: Home = m.home; if H.room == null: return
	var u := smoothstep(-.3, 1.2, t / c.secs); var z: float = H.marks.door[0].z; var side := -1. if hash(c.id) % 2 else 1.; var p := H.room.position + Vector3(lerpf(1.7, .3, u) * side, lerpf(1.45, 1.75, u), lerpf(z - .7, z - 2.3, u)); var to := H.room.position + Vector3(lerpf(-1.4, -.2, u) * side, 1.7, -4.) - p; m.pl.cam.global_position = p; m.pl.cam.rotation = Vector3(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z), 0.); m.pl.global_position = p + Vector3.DOWN * 40.; H.update(0.)
func _strike() -> void: # everything back in its box
	if m.home and m.home.at != "": m.home._clear()
	one = null; if kept.is_empty() and m.deep.at >= 0: m.deep._clear()
	if kept.is_empty(): return
	var R: Fray = m.fray; R.bot = 0.; m.pl.auto_in = Vector2.ZERO; R.draw_arm(kept.arm); m.pl.set_process(false); if m.deep.at >= 0: m.deep._clear()
	if R.keeper: R.keeper.queue_free(); R.keeper = null
	Fray.lit = kept.lit; Fray.felled = kept.felled; Trade.coin = kept.coin; Wear.on = kept.on; Skills.still = kept.still; Keeper.freed = kept.freed; R.hp = 100.; R.glow = 0.; R.down = 0.; m.wear.dress(); kept = {}; if R.camps.has(lamp): R.strike_camp(lamp)
func _act(c: Dictionary, t: float) -> void: # the camera finds its own way round whatever is happening
	var R: Fray = m.fray; var cam: Camera3D = m.pl.cam; if R == null: return
	if c.live == "keeper":
		var K: Keeper = R.keeper; if K == null: return
		var u := smoothstep(0., 1., t / c.secs); var b := Basis(Vector3.UP, K.yaw); var p := K.global_position + b * Vector3(lerpf(-11., 15., u), 0., lerpf(44., 15., u)); p.y = maxf(m.world.height(p.x, p.z) + lerpf(1.7, 7., u), K.global_position.y + lerpf(1.7, 7., u)); cam.global_position = p; var to := K.global_position + Vector3.UP * lerpf(9., 11., u) - p; cam.rotation = Vector3(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z), 0.); m.pl.global_position = p + Vector3.DOWN * 400.; return
	var h: Vector3 = m.pl.global_position; var best := h; var bs := 1e9; var tall := 2.; for q in R.all(): var l: float = q[1].global_position.distance_to(h); if l < bs: bs = l; best = q[1].global_position; tall = q[1].D.h
	if c.live == "old" and bs > 1e8 and R.camps.has(lamp): best = R.camps[lamp].node.global_position; tall = 6.5
	var big: bool = c.live == "deep" or c.id in ["x_tyrant", "x_lord"] or c.get("lamp", 0) > 11
	if big and R.great == null and t > 3.: R.bot = 0.; m.pl.auto_in = Vector2.ZERO; best = h; tall = 5.
	var want := h.lerp(best, .4 if best.distance_to(h) < 24. else 0.); want.y = h.y + tall * .34; mid = want if mid == Vector3.INF else mid.lerp(want, .045)
	var back := atan2(h.x - best.x, h.z - best.z); turn = back if t < .1 else lerp_angle(turn, back, .025)
	var a: float = turn + .75 * sin(t * .22 + .6) if big else (.5 if big else 2.4) + t * (.13 if big else .10); var r: float = 13.5 if c.live == "deep" else 17. + (3. if c.get("lamp", 0) > 11 else 0.) if big else 8.5; var p := mid + Vector3(sin(a) * r, (1.7 if big else 1.2) + .6 * sin(t * .3), cos(a) * r)
	if c.live == "deep":
		var hit: Dictionary = m.deep._cast(mid, p)
		if hit.size(): p = mid.lerp(hit.position, .92)
	else: p.y = maxf(p.y, m.world.height(p.x, p.z) + 1.1)
	cam.global_position = p; var to := mid - p; cam.rotation = Vector3(atan2(to.y, Vector2(to.x, to.z).length()), atan2(-to.x, -to.z), 0.)
var ground: Callable # where the thing of this chapter is, so many seconds in: true x, height, true z, which way it faces
func _site(c: Dictionary) -> void:
	var land: Land = m.world.land; var q: Array = c.site
	if q[0] == "spot": ground = func(_s: float) -> Array: return [q[1], q[2], q[3], q[4]]
	elif q[0] == "door": # one of the doors of the Patchwork, or the other side of it
		var J: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://world/patchwork.json")); var g: Array = (J.there if q[2] else J.here).filter(func(o): return int(o[0]) == q[1])[0]; ground = func(_s: float) -> Array: return [g[1], g[3], g[2], g[4]]
	elif q[0] == "realm": var g: Dictionary = Realms.at.filter(func(o): return o.id == q[1])[0]; ground = func(_s: float) -> Array: return [g.x, g.y, g.z, g.yaw]
	elif q[0] == "town":
		var t: Dictionary = land.ways.towns.filter(func(o): return o.n == q[1])[0]; ground = func(_s: float) -> Array: return [t.x, t.y, t.q, t.a]
	elif q[0] == "giant":
		var Z: Dictionary = land.zones.filter(func(o): return o.name == q[1])[0]; var b: Beasts = m.beasts; var best := Vector2i.ZERO; var bd := 1e9; var c0 := Vector2i(floori(Z.at[0] / 6144.), floori(Z.at[1] / 6144.))
		for j in range(-5, 6): for i in range(-5, 6):
			var k := c0 + Vector2i(i, j); if Wilds.hs(k.x, k.y, 77) % 10 > 5 or Vector2(i, j).length() > bd: continue
			b.clock = 300.; var s: Array = b.stride(k, 0); if land.zones[maxi(land.zone_at(s[0] - land.org.x, s[1] - land.org.y), 0)].name == q[1]: bd = Vector2(i, j).length(); best = k
		ground = func(s: float) -> Array: b.clock = 300. + s; var g: Array = b.stride(best, 0); return [g[0], NAN, g[1], g[2]]
	else:
		var i: int = range(Finds.all.size()).filter(func(o): return Finds.all[o][0] == String(q[0]).rstrip("_"))[q[1]]; var w: Array = Finds.all[i]; c.title = Finds.title(i); c.sub = Finds.lore(i).to_lower().trim_suffix("."); if q[0] == "mark": # its keys from how big it is
			var Z: Array = land.zones[int(w[1])].mark[0]; var bb: AABB = m.world.lib[Z[0]].mesh.get_aabb(); var H: float = bb.size.y * Z[1]; var W_: float = maxf(bb.size.x, bb.size.z) * Z[1] * .5 + 7.; c.keys = [[W_ * 2.7, -W_ * 1.1, 2.6, 0, 0, H * .5], [W_ * 2.1, -W_ * .3, 4., 0, 0, H * .52], [W_ * 1.75, W_ * .8, H * .22 + 3., 0, 0, H * .5], [W_ * 1.1, W_ * 1.7, H * .5, 0, 0, H * .5], [W_ * .1, W_ * 2.3, H * .8, 0, 0, H * .45]] if c.id != "m_coil" else [[W_ * 2.9, -W_ * 1.3, H * .62, 0, 0, H * .55], [W_ * 2.4, -W_ * .4, H * .5, 0, 0, H * .58], [W_ * 2.1, W_ * .7, H * .52, 0, 0, H * .6], [W_ * 1.7, W_ * 1.6, H * .7, 0, 0, H * .62], [W_ * .8, W_ * 2.3, H * .95, 0, 0, H * .6]] # over the tree tops
		if q[0] == "mark" and c.id in ["m_titan", "m_moon", "m_robes"]: c.keys[0][2] += 26.; c.keys[1][2] += 24.; c.keys[2][2] += 8. # over the trees
		ground = func(_s: float) -> Array: return [w[2], w[5], w[3], w[4]]
	var a: Array = ground.call(0.); c.wide = [a[0] / 1000., a[2] / 1000.]
func _keyed(c: Dictionary) -> Array:
	var out := []; var K: Array = c.keys; var n := int(c.secs * 20.); var o: Vector2 = m.world.land.org; var last := 0.; var low := -1e9; var gy := NAN
	for i in n + 1:
		var u := float(i) / n * (K.size() - 1); var k := mini(int(u), K.size() - 2); u -= k; var v := []
		for j in 6: v.append(cubic_interpolate(K[k][j], K[k + 1][j], K[maxi(k - 1, 0)][j], K[mini(k + 2, K.size() - 1)][j], u))
		var g: Array = ground.call(i / 20.); var f := Vector3(sin(g[3]), 0, cos(g[3])); var x := Vector3(f.z, 0, -f.x); var at := Vector3(g[0] - o.x, 0, g[2] - o.y); var h: float = m.world.height(at.x, at.z) if is_nan(g[1]) else g[1]; gy = h if is_nan(gy) else lerpf(gy, h, .03); at.y = gy
		var p: Vector3 = at + f * v[0] + x * v[1] + Vector3.UP * v[2]; low = maxf(lerpf(low, m.world.height(p.x, p.z) + 1.7, .12), m.world.height(p.x, p.z) + 1.5) if i else m.world.height(p.x, p.z) + 1.7; p.y = p.y if c.has("cave") else maxf(p.y, low); var l: Vector3 = (at + f * v[3] + x * v[4] + Vector3.UP * v[5] - p).normalized()
		var yaw := atan2(-l.x, -l.z); yaw = last + wrapf(yaw - last, -PI, PI) if i else yaw; out.append([p.x, p.y, p.z, yaw, asin(l.y), clampf((yaw - last) * -3., -.08, .08) if i else 0.]); last = yaw
	if c.site[0] == "giant": m.beasts.clock = 300.
	return out
var fly_t := -1.; var fly_y := 0.
var data: Array = JSON.parse_string(FileAccess.get_file_as_string("res://world/tour.json"))
var black := ColorRect.new()
var bars: Array[ColorRect] = []
var title := Label.new()
var sub := Label.new()
var note := Label.new()
var on := false
var skip := false
var stop := false
var saved := {}

func _init(main: Node) -> void: m = main; layer = 20
func _ready() -> void:
	for i in 2: var c := ColorRect.new(); c.color = Color.BLACK; c.set_anchors_preset(Control.PRESET_FULL_RECT); c.anchor_top = [0., .895][i]; c.anchor_bottom = [.105, 1.][i]; c.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(c); bars.append(c)
	for q in [[title, 68, .70], [sub, 25, .835], [note, 16, .945]]:
		if q[0] == title: m.ui.big(title, 68, Color(.97, .90, .74), 8)
		else: m.ui.lab(q[0], q[1], Color(.95, .90, .79))
		q[0].set_anchors_preset(Control.PRESET_FULL_RECT); q[0].anchor_top = q[2]; q[0].anchor_bottom = q[2]; add_child(q[0])
	sub.add_theme_color_override("font_color", Color(.86, .82, .72)); note.add_theme_color_override("font_color", Color(1, 1, 1, .35)); note.text = "Space: next     Esc: leave the tour"
	data.insert(data.find_custom(func(c): return c.id == "frost") + 1, {id = "pod", title = "The Pod", sub = "they were here before it broke", hour = 16.2, weather = "Clear", drift = .012, secs = 27, path = []})
	for c in WIDE + NEAR + FILM + ([] if Play.game else QUIET) + REALMS:
		if Play.game: data.insert(data.size() - 1, c.duplicate())
		elif c.get("live", "keeper") == "keeper" and not c.has("rise"): data.insert(data.size() - 1, c.duplicate())
	data.insert(data.find_custom(func(c): return c.id == "vale") + 1, {id = "n_two", title = "The Two at Home", sub = "they have nowhere to be, and all day to get there", hour = 18.35, weather = "Clear", drift = .008, secs = 24, path = [], wide = [Drakes.HOME.x / 1000., Drakes.HOME.z / 1000.], two = true})
	if not Play.game: for c in FILM: if c.has("rise"): data.append(c.duplicate()) # the sea opens at the very end
	black.color = Color(0, 0, 0, 0); black.set_anchors_preset(Control.PRESET_FULL_RECT); black.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(black); visible = false

func _input(e: InputEvent) -> void:
	if not on or not (e is InputEventKey or e is InputEventMouseButton): return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.physical_keycode == KEY_ESCAPE: stop = true
		elif e.physical_keycode == KEY_SPACE: skip = true
	get_viewport().set_input_as_handled()

func begin(cinema: bool) -> void:
	on = true; stop = false; visible = true; m.benching = true; m.ui.open(""); m.ui.visible = false; m.pl.set_process(false); m.pl.cam_free = true
	saved = {org = m.world.land.org, mount = m.pl.mount, pos = m.pl.global_position, hour = m.env.hour, speed = m.env.speed, auto = m.env.auto_weather, weather = m.env.weather, fov = m.pl.cam.fov, vs = DisplayServer.window_get_vsync_mode()}
	m.env.auto_weather = false; m.env.speed = 0.; m.pl.cam.fov = 56.; note.visible = cinema
	if not Play.game: m.lamp.make(); m.lamp.up = 0.; m.lamp.open = 0.; m.lamp.fire = 0.; m.lamp.update(0.) # it is the end of the film, and the benchmark never had it
	if cinema: m.world.land.shift(Vector2.ZERO); m.world.far_sight(FAR)
	for b in bars: b.visible = cinema
func finish() -> void:
	m.drakes.film = -1.
	if m.errand: m.errand.guise = -1
	_strike(); if not Play.game: m.lamp.stand()
	elif m.lamp.made and not FirstLamp.risen: m.lamp.up = 0.; m.lamp._wet(false); m.lamp.update(0.)
	m.env.auto_weather = saved.auto; m.env.weather = saved.weather; m.env.hour = saved.hour; m.env.speed = saved.speed; m.pl.cam.fov = saved.fov; m.pl.cam_free = false; _griffin(false); if m.world.lod_k != 1.: m.world.land.shift(Vector2.ZERO); m.world.far_sight(1.)
	m.world.land.shift(saved.org); m.world.land.update(0., saved.pos, true); m.pl.warp(saved.pos); m.env.snap(m.pl.cam, saved.pos); m.pl.set_process(true); m.ui.visible = true; m.benching = false; m.motion.walker.quiet = false; visible = false; on = false

const FAR := 1.5 # in the film everything keeps its richest shape so many times as far as in play
func _rehearse(c: Dictionary) -> void: # the whole way once behind the black, so that every model on it is loaded and every shader built; then wait until nothing is on its way any more
	var t0 := Time.get_ticks_msec(); var n := 12
	for i in range(n, -1, -1):
		pose(c, c.secs * i / n); m.world.focus = m.pl.cam.global_position; await get_tree().process_frame; await get_tree().process_frame
		if stop or Time.get_ticks_msec() - t0 > 5000: break
	pose(c, 0.); m.world.focus = m.pl.cam.global_position; m.world.stream(true)
	for i in 90:
		await get_tree().process_frame; m.world.calm_in = true
		if i > 8 and m.world.stream_q.is_empty() and m.world.scan_i < 0:
			var wl: Wilds = m.world.land.wilds; if wl == null or wl.asked.is_empty() and wl.asked_w.is_empty() and wl.done.is_empty(): break
	m.world.coming.clear(); m.env.snap(m.pl.cam, m.pl.cam.global_position); fly_t = -1.
	if OS.get_environment("SNAP") != "": print("film %s  ready after %d ms" % [c.id, Time.get_ticks_msec() - t0])

const CUE := {wake = 160., king = 40., pod = 150., sea = 24.2, elder = 526.} # where the great moving things should be when a chapter opens: the pod in the arch, the sea-whale about to leap
func enter(c: Dictionary) -> void: # cut to a chapter: load its surroundings behind black
	m.motion.walker.quiet = true; m.motion.walker.ahead = 0.
	_strike(); if c.has("site"): _site(c)
	if c.get("lamp", 0) and c.lamp < 12: m.world.focus = Vector3(Fray.OLD[c.lamp][0].x, 0, Fray.OLD[c.lamp][0].y); m.pl.cam.global_position = m.world.focus + Vector3.UP * (m.world.height(m.world.focus.x, m.world.focus.z) + 6.)
	if c.has("road"): var q: PackedFloat32Array = m.world.land.ways.pts; c.wide = [q[int(c.road) * 4] / 1000., q[int(c.road) * 4 + 2] / 1000.]
	fly_t = -1.; _griffin(c.has("ride")); var to: Vector2 = m.world.land.want(c.wide[0] * 1000., c.wide[1] * 1000.) if c.has("wide") else Vector2.ZERO
	if m.world.land.org != to or c.has("wide"): m.world.land.shift(to); m.world.land.update(0., Vector3(c.wide[0] * 1000. - to.x, 0, c.wide[1] * 1000. - to.y) if c.has("wide") else Vector3.ZERO, true)
	if CUE.has(c.id): m.motion.clock = CUE[c.id]; m.motion.leapt = -1.
	if c.id == "pod": c.path = _beside(c.secs)
	if c.has("keys"): c.path = _keyed(c)
	if c.has("live"): _stage(c)
	if c.has("stand"): _sit(c)
	if c.has("under"): m.pl.global_position = Vector3(0, Deep.UP, 0); m.deep.build(c.under, Vector3(0, Deep.UP, 0))
	if c.has("den"): m.env.hour = c.hour; m.home.build(c.den, Vector3(0, Home.HIGH, 0), 1)
	m.env.weather = c.weather; m.env.hour = c.hour; pose(c, 0.); m.world.focus = m.pl.cam.global_position; m.world.stream(true); m.world.last_cell = Vector2i(99999, 9); m.env.snap(m.pl.cam, m.pl.cam.global_position)
	for i in 12: m.world.update(m.pl.cam.global_position, .3)
## up from behind the big one, over the stones on its back, and out ahead as it comes through the arch: right, up and ahead of it in metres, then what to look at
const BESIDE := [[-150, -26, -300, 0, 10, 40], [-120, 6, -215, 0, 10, 60], [-70, 66, -150, 0, 0, 60], [-16, 88, -92, 0, 6, 70], [44, 84, 6, 0, 0, 130], [118, 52, 128, 0, 0, 60], [150, 8, 290, 0, 0, 40], [104, -14, 375, 0, 5, 30]]
func _beside(secs: float) -> Array:
	var out := []; var n := int(secs * 20.); var last := 0.
	for i in n + 1:
		var u := float(i) / n * (BESIDE.size() - 1); var k := mini(int(u), BESIDE.size() - 2); u -= k; var v := []
		for j in 6: v.append(cubic_interpolate(BESIDE[k][j], BESIDE[k + 1][j], BESIDE[maxi(k - 1, 0)][j], BESIDE[mini(k + 2, BESIDE.size() - 1)][j], u))
		var tf: Transform3D = m.motion.place(0, CUE.pod + float(i) / 20.); var f := -tf.basis.z; f.y *= .5; f = f.normalized(); var x := f.cross(Vector3.UP).normalized(); var p: Vector3 = tf.origin + x * v[0] + Vector3.UP * v[1] + f * v[2]; var l: Vector3 = (tf.origin + x * v[3] + Vector3.UP * v[4] + f * v[5] - p).normalized()
		var yaw := atan2(-l.x, -l.z); yaw = last + wrapf(yaw - last, -PI, PI) if i else yaw; out.append([p.x, p.y, p.z, yaw, asin(l.y), clampf((yaw - last) * -4., -.12, .12) if i else 0.]); last = yaw
	return out
var rode := false
func _griffin(on_: bool) -> void:
	if on_ == rode: return
	rode = on_; m.pl.body.visible = true; if m.pl.stable: m.pl.stable.visible = not on_ and m.pl.mount != "" and m.pl.stable.id != ""
	var own: bool = m.pl.stable != null and m.pl.stable.visible; m.pl.grif.visible = on_ or m.pl.mount == "griffin" and not own; m.pl.horse.visible = not on_ and m.pl.mount == "horse" and not own
func _rush(c: Dictionary, t: float) -> void: # over the wide world: a straight line, at a height that follows whatever is coming
	var R: Array = c.rush; var u: float = t / c.secs; var ya := deg_to_rad(c.yaw); var f := Vector3(-sin(ya), 0, -cos(ya)); var gone: float = R[0] * t + (R[2] - R[0]) * t * t / (2. * c.secs); var v: float = lerpf(R[0], R[2], u); var land: Land = m.world.land
	var tx: float = c.wide[0] * 1000. + f.x * gone; var tz: float = c.wide[1] * 1000. + f.z * gone; var by := land.settle(Vector3(tx - land.org.x, 0, tz - land.org.y)); if by != Vector3.ZERO: m.pl.cam.global_position -= by
	var p := Vector3(tx - land.org.x, 0, tz - land.org.y); var hi := 0.; var reach := maxf(v * 2.4, 40.)
	for i in 7: hi = maxf(hi, m.world.height(p.x + f.x * reach * i / 6., p.z + f.z * reach * i / 6.))
	var want: float = hi + lerpf(R[1], R[3], u); fly_y = want if fly_t < 0. or t < fly_t or t - fly_t > 1. else lerpf(fly_y, want, 1. - exp(-(t - fly_t) * 1.3)); var dt := clampf(t - fly_t, 0., .1); fly_t = t; p.y = maxf(fly_y, m.world.height(p.x, p.z) + 3.)
	m.pl.cam.global_position = p; m.pl.cam.rotation = Vector3(c.pitch, ya + .05 * sin(t * .3), .03 * sin(t * .4)); m.pl.global_position = p + Vector3.DOWN * 400.
	if c.has("ride"):
		var g := .16 * sin(t * .55 + 1.); m.pl.global_position = p + Basis(Vector3.UP, ya) * Vector3(2.2 * sin(t * .4), -3.6 + .5 * sin(t * .9), -12.5); m.pl.body.rotation = Vector3(-.04 + .05 * sin(t * .7), ya + .12 * sin(t * .55), g)
		var S := {speed = 40., vel = Vector3(0, 0, -40.), vy = 0., ground = false, mount = "griffin", glide = false, swim = false, turn = 0., tool = "", tp = 0., bob = 0., lean = .6}; m.pl.grif.griffin(dt, S); m.pl._ride(m.pl.grif); m.pl.hero.hero(dt, S)
func pose(c: Dictionary, t: float) -> void:
	m.drakes.film = clampf(t / c.secs, 0., 1.) if c.has("two") else -1.
	if c.has("two"):
		if t == 0.: m.pl.cam.global_position = Vector3(Drakes.HOME.x - m.world.land.org.x + 430., Drakes.HOME.y + 200., Drakes.HOME.z - m.world.land.org.y); m.drakes.cue()
		return
	if c.has("rush"): _rush(c, t); return
	if c.has("den"): _peek(c, t); return
	if c.has("stand"): _portrait(c, t); return
	if c.has("under"): _below(c, t); return
	if c.has("rise"): m.lamp.act(c.id, t, c.secs); return
	if c.has("live"): _act(c, t); return
	var P: Array = c.path; var f := clampf(t / c.secs, 0., 1.) * (P.size() - 1); var i := mini(int(f), P.size() - 2); var u := f - i; var a: Array = P[i]; var b: Array = P[i + 1]
	m.pl.cam.global_position = Vector3(lerpf(a[0], b[0], u), lerpf(a[1], b[1], u), lerpf(a[2], b[2], u)); m.pl.cam.rotation = Vector3(lerpf(a[4], b[4], u), lerpf(a[3], b[3], u), lerpf(a[5], b[5], u)); m.pl.global_position = m.pl.cam.global_position + Vector3.DOWN * 400.

## only: just these chapters. With SNAP=folder in the environment a picture is kept every two seconds
func play(only := PackedStringArray(), end := true) -> void:
	begin(true); var snap := OS.get_environment("SNAP"); var vid := get_viewport().get_viewport_rid(); if snap != "": RenderingServer.viewport_set_measure_render_time(vid, true)
	for c in data:
		if only.size() and not c.id in only or only.is_empty() and c.id.begins_with("z_") and Play.game: continue # nobody is shown the end before they get there
		var gpu := 0.; var many := 0
		black.color.a = 1.; title.modulate.a = 0.; sub.modulate.a = 0.; enter(c); title.text = c.title; sub.text = c.sub; skip = false; if c.title == "" and c.has("site") and c.site[0] == "mark": title.text = Finds.MARK[int(c.site[1])][0]; sub.text = Finds.MARK[int(c.site[1])][1]
		if m.errand: m.errand.guise = c.get("thanks", -1)
		if not (c.has("den") or c.has("live") or c.has("rise")): await _rehearse(c)
		if CUE.has(c.id): m.motion.clock = CUE[c.id]; m.motion.leapt = -1.
		for i in 3: await get_tree().process_frame
		var t := 0.; var T: float = c.secs
		while t < T and not skip and not stop:
			await get_tree().process_frame; t += minf(get_process_delta_time(), .05); pose(c, t); gpu += RenderingServer.viewport_get_measured_render_time_gpu(vid); many += 1
			if snap != "" and int(t * .5) > int((t - get_process_delta_time()) * .5): get_viewport().get_texture().get_image().save_jpg("%s/%s_%02d.jpg" % [snap, c.id, int(t)], .9)
			m.env.hour = c.hour + c.drift * t; var last: bool = c == data[-1] or c.id == "z_home"
			black.color.a = maxf(1. - t / .9, smoothstep(T - .8, T, t)); title.modulate.a = smoothstep(.9, 2.4, t) * (1. if last else 1. - smoothstep(5.2, 6.6, t)); sub.modulate.a = smoothstep(1.8, 3.2, t) * (1. if last else 1. - smoothstep(5.2, 6.6, t))
		if snap != "": print("film %s  gpu %.2f ms  %.0f frames a second" % [c.id, gpu / many, many / t])
		if stop: break
	finish()
	if only.size() and end: get_tree().quit()

const COST := [["Grass", "grass"], ["Sun shadows", "sun"], ["Screen reflections", "ssr"], ["Ambient occlusion", "ssao"], ["Volumetric fog", "volumetric_fog"], ["Bloom", "glow"], ["MSAA 2x", "msaa"]]
func _fx(k: String, v: bool) -> void:
	match k:
		"grass": m.world.set_grass(2 if v else 0)
		"sun": m.env.sun.shadow_enabled = v; m.env.moonl.shadow_enabled = v
		"fine": m.world.mat("surface").set_shader_parameter("fine", 1. if v else 0.)
		"smaa": get_viewport().screen_space_aa = Viewport.SCREEN_SPACE_AA_SMAA if v else Viewport.SCREEN_SPACE_AA_DISABLED
		"sky": m.env.env.background_mode = Environment.BG_SKY if v else Environment.BG_COLOR
		"lamps": for l in m.world.pool: l.light_cull_mask = 0xFFFFFFFF if v else 0
		"terrain": for r in m.world.clip: for t in r: t.visible = v
		"water": for r in m.world.wclip: for t in r: t.transparency = 0. if v else 1.; t.layers = 1 if v else 0
		"adjust": m.env.env.adjustment_enabled = v
		"pcss": for l in [m.env.sun, m.env.moonl]: l.light_angular_distance = .5 if v else 0.
		"filter": RenderingServer.directional_soft_shadow_filter_set_quality(3 if v else 2)
		"filter1": RenderingServer.directional_soft_shadow_filter_set_quality(3 if v else 1)
		"blend": for l in [m.env.sun, m.env.moonl]: l.directional_shadow_blend_splits = v
		"map3k": RenderingServer.directional_shadow_atlas_set_size(4096 if v else 3072, true)
		"splits": for l in [m.env.sun, m.env.moonl]: l.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if v else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS; l.directional_shadow_split_1 = .05 if v else .17
		"aolow": RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_LOW if v else RenderingServer.ENV_SSAO_QUALITY_VERY_LOW, true, .5, 2, 50., 300.)
		"things": for gi in m.world.live: for r in m.world.live[gi]: RenderingServer.instance_set_visible(r, v)
		"rates": get_viewport().vrs_mode = Viewport.VRS_TEXTURE if v else Viewport.VRS_DISABLED; m.env.we.compositor.compositor_effects[1].enabled = v
		"ssao":
			if m.env.quality == 2: m.env.touch.enabled = v
			else: m.env.env.ssao_enabled = v
		"lean3": RenderingServer.directional_soft_shadow_filter_set_quality(4 if v else 3)
		"lean_b": for l in [m.env.sun, m.env.moonl]: l.directional_shadow_blend_splits = v
		"lean_b3": _fx("lean3", v); _fx("lean_b", v)
		"lean_b2": RenderingServer.directional_soft_shadow_filter_set_quality(4 if v else 2); _fx("lean_b", v)
		"lean_b3d": _fx("lean_b3", v); for l in [m.env.sun, m.env.moonl]: l.directional_shadow_max_distance = 420. if v else 300.
		"lean_all": _fx("lean_b3d", v); RenderingServer.directional_shadow_atlas_set_size(8192 if v else 6144, not v)
		"sdfgi": m.env.env.sdfgi_enabled = v
		"ssil": m.env.env.ssil_enabled = v
		"msaa4": get_viewport().msaa_3d = Viewport.MSAA_4X if v else Viewport.MSAA_2X
		"far_sun": for l in [m.env.sun, m.env.moonl]: l.directional_shadow_max_distance = 420. if v else 220.
		"old": m.env.touch.enabled = v; m.env.env.ssao_enabled = not v
		"parts": for q in m.find_children("*", "GPUParticles3D", true, false): q.visible = v
		"folk": m.people.visible = v
		"covers": for g in m.world.covers: g.layers = 1 if v else 0
		"wear": m.world.mat("surface").set_shader_parameter("wear", 1. if v else 0.)
		"lod2": get_viewport().mesh_lod_threshold = 1. if v else 2.
		"lod3": get_viewport().mesh_lod_threshold = 1. if v else 3.
		"lod6": get_viewport().mesh_lod_threshold = 1. if v else 6.
		"wilds": m.world.land.wilds.visible = v
		"life": m.life.visible = v
		"nothing": m.get_viewport().disable_3d = not v
		"half": get_viewport().scaling_3d_scale = 1. if v else .5
		"msaa": get_viewport().msaa_3d = Viewport.MSAA_2X if v else Viewport.MSAA_DISABLED
		_: m.env.env.set(k + "_enabled", v)
func _pipes() -> int:
	var n := 0
	for q in [Performance.PIPELINE_COMPILATIONS_CANVAS, Performance.PIPELINE_COMPILATIONS_MESH, Performance.PIPELINE_COMPILATIONS_SURFACE, Performance.PIPELINE_COMPILATIONS_DRAW, Performance.PIPELINE_COMPILATIONS_SPECIALIZATION]: n += int(Performance.get_monitor(q))
	return n
func _gpu(n: int) -> float: # average over frames, after a few to let the change settle
	var id := get_viewport().get_viewport_rid(); var s := 0.
	for i in 8 + n:
		await get_tree().process_frame
		if i >= 8: s += RenderingServer.viewport_get_measured_render_time_gpu(id)
	return s / n
var draw0 := 0
var draw_ms := 0. # how long handing the last frame to the card took, waiting for it included
func _tally() -> void: # which models of the islands hold the triangles in the picture
	var W: World = m.world; var cam: Camera3D = m.pl.cam; var by := {}; var tri := {}
	for gi in W.live:
		var g: Array = W.groups[gi]; var a: Dictionary = W.assets[int(g[0])]; var e: Dictionary = W.lib[a.name]; var box: AABB = e.mesh.get_aabb(); var rad := box.size.length() * .5
		for k in int(g[2]):
			var t := W.xform(int(g[1]) + k); var c := t * box.get_center(); var d := c.distance_to(cam.global_position); var s := t.basis.x.length(); if d > rad * s and (c - cam.global_position).normalized().dot(-cam.global_basis.z) < .45: continue
			var far: float = a.far if a.far > 0 else a.view; var q := "mesh"; if d > far * s and e.far: q = "far"
			elif e.mid and d > far * .38 * s: q = "mid"
			if d > maxf(a.view, a.imp) * s: continue
			var ms: Mesh = e[q]; if not tri.has(ms): var n := 0; for i in ms.get_surface_count(): n += ms.surface_get_array_index_len(i) / 3; tri[ms] = n
			var z: Array = by.get_or_add(a.name + " " + q, [0, 0, 1e9]); z[0] += tri[ms]; z[1] += 1; z[2] = minf(z[2], d)
			if e.det and d < 60.: if not tri.has(e.det): var n := 0; for i in e.det.get_surface_count(): n += e.det.surface_get_array_index_len(i) / 3; tri[e.det] = n
			if e.det and d < 60.: var y: Array = by.get_or_add(a.name + " det", [0, 0, 1e9]); y[0] += tri[e.det]; y[1] += 1; y[2] = minf(y[2], d)
	var L := by.keys(); L.sort_custom(func(x, y): return by[x][0] > by[y][0]); print("tally ", "  |  ".join(L.slice(0, 26).map(func(x): return "%s %dk x%d from %d m" % [x, by[x][0] / 1000, by[x][1], by[x][2]])))
func costs(only: PackedStringArray) -> void: ## -- --costs=vale,mere : at three moments of each chapter, what each thing costs the card when it alone is turned off
	begin(false); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); m.env.lock = true; var what := ["grass", "sun", "ssao", "volumetric_fog", "glow", "msaa", "fine", "wear", "sky", "lamps", "terrain", "water", "filter", "blend", "splits", "pcss", "things", "rates", "folk", "covers", "parts", "half", "lod2", "lod3", "lod6", "wilds", "life"]; if m.env.quality == 3: what.append_array(["sdfgi", "ssil", "msaa4", "far_sun"]); if OS.has_environment("ONLY"): what = Array(OS.get_environment("ONLY").split(","))
	for c in data:
		if not c.id in only: continue
		enter(c); await _rehearse(c)
		for s in [.2, .5, .8]:
			pose(c, c.secs * s); black.color.a = 0.; sub.text = ""; title.text = ""
			for i in 30: await get_tree().process_frame
			if OS.has_environment("TALLY"): _tally(); continue
			var b := await _gpu(40); var o := []
			for w in what:
				_fx(w, false); var v := await _gpu(24); var tr := RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6; _fx(w, true); await _gpu(1); o.append([b - v, w, tr])
			o.sort_custom(func(x, y): return x[0] > y[0]); print("costs %-8s %.1f  whole %.2f  tris %.2fM  draws %d   " % [c.id, s, b, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1e6, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME)], "  ".join(o.slice(0, 20).map(func(q): return "%s %.2f (%.1fM)" % [q[1], q[0], q[2]])))
	get_tree().quit()
func _raced(c: Dictionary) -> bool: return not (c.id[1] == "_" and c.id[0] in ["x", "m", "z", "p", "g", "u", "n", "r"]) # what was added after the first benchmarks is left out, so that they can be compared
func bench_mins() -> int: # how long the benchmark takes: every stop at double speed, a little loading before each, and then the effects one at a time
	var s := 45.
	for c in data: if _raced(c): s += c.secs * .5 + 1.5
	return ceili(s / 60.)
func bench(rate := 2., probe := true, only := PackedStringArray()) -> void: ## same flight at double speed, uncapped; then each effect is switched off in turn to see what it costs
	begin(false); DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); var id := get_viewport().get_viewport_rid(); var all: Array[float] = []; var line := "%-28s %5.0f fps   %5.2f ms   99%% %5.2f ms   gpu %5.2f   cpu %5.2f\n"
	if only.size(): RenderingServer.frame_pre_draw.connect(func(): draw0 = Time.get_ticks_usec()); RenderingServer.frame_post_draw.connect(func(): draw_ms = (Time.get_ticks_usec() - draw0) / 1000.)
	var out := "Openscape benchmark 2\nGPU: %s\nCPU: %s, %d threads   Memory: %.0f GB\nResolution: %s   Quality: %d, %s\nCaptured %s\n\n" % [RenderingServer.get_video_adapter_name(), OS.get_processor_name(), OS.get_processor_count(), OS.get_memory_info().physical / 1073741824., DisplayServer.window_get_size(), m.env.quality, ["Low", "Medium", "High", "Ultra"][m.env.quality], Time.get_datetime_string_from_system(false, true)]
	for c in data:
		if only.size() and not c.id in only or only.is_empty() and not _raced(c): continue
		var log_ := []; m.world.slow_log = [] if only.size() else null
		black.color.a = 1.; title.modulate.a = 0.; sub.modulate.a = 1.; sub.text = c.title; enter(c)
		for i in 20: await get_tree().process_frame
		black.color.a = 0.; var ms: Array[float] = []; var g := 0.; var cp := 0.; var t := 0.; var last := Time.get_ticks_usec()
		while t < c.secs and not stop:
			await get_tree().process_frame; var now := Time.get_ticks_usec(); var d := (now - last) / 1000.; last = now; t += d * .001 * rate; pose(c, t); m.env.hour = c.hour + c.drift * t; ms.append(d); if only.size(): log_.append([d, t, RenderingServer.viewport_get_measured_render_time_gpu(id), Performance.get_monitor(Performance.TIME_PROCESS) * 1000., m.world.stream_q.size(), _pipes(), "physics %.1f   draw %.1f   " % [Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000., draw_ms] + str(m.world.slow_log)]); m.world.slow_log.clear()
			g += RenderingServer.viewport_get_measured_render_time_gpu(id); cp += RenderingServer.viewport_get_measured_render_time_cpu(id) + RenderingServer.get_frame_setup_time_cpu()
		if stop: break
		all.append_array(ms); ms.sort(); var a: float = ms.reduce(func(x, y): return x + y) / ms.size(); out += line % [c.title if c.title else "  " + c.id.substr(2), 1000. / a, a, ms[int(ms.size() * .99)], g / ms.size(), cp / ms.size()]
		for q in range(log_.size() - 1, 0, -1): log_[q][5] -= log_[q - 1][5]
		if log_.size(): log_[0][5] = 0
		m.world.slow_log = null
		log_.sort_custom(func(x, y): return x[0] > y[0])
		for q in log_.slice(0, 30): out += "   %6.2f ms at %5.1f s   gpu %5.2f   worst script in the second before %5.2f   waiting to load %d   shaders built %d   %s\n" % q
	if not stop:
		all.sort(); var av: float = all.reduce(func(x, y): return x + y) / all.size(); out += "\n%-28s %5.0f fps   %5.2f ms   99%% %5.2f ms   %d frames\n" % ["Overall", 1000. / av, av, all[int(all.size() * .99)], all.size()]
	if probe and not stop:
		out += "\nWhat each effect costs, in GPU milliseconds\n%-22s" % ""; var rows := {}; var spots := [["wake", .3], ["king", .1], ["city", .3], ["jungle", .3]]; m.env.lock = true; var base := []
		for q in spots: var c: Dictionary = data.filter(func(x): return x.id == q[0])[0]; out += "%12s" % c.id
		for q in spots:
			var c: Dictionary = data.filter(func(x): return x.id == q[0])[0]; enter(c); pose(c, c.secs * q[1]); sub.text = "measuring effects"
			for i in 20: await get_tree().process_frame
			base.append(await _gpu(40))
			for e in COST: _fx(e[1], false); var v: float = await _gpu(40); _fx(e[1], true); rows.get_or_add(e[0], []).append(base[-1] - v); await _gpu(1)
		out += "\n%-22s" % "Whole frame"; for b in base: out += "%12.2f" % b
		for e in rows: out += "\n%-22s" % e; for v in rows[e]: out += "%12.2f" % v
		m.env.lock = false; m.env.set_quality(m.env.quality)
	print(out); var f := FileAccess.open("user://benchmark.txt", FileAccess.WRITE); f.store_string(out); f.close(); DisplayServer.window_set_vsync_mode(saved.vs); finish()
	if only.size() or "--bench" in OS.get_cmdline_user_args(): get_tree().quit(); return
	m.ui.result(out)
