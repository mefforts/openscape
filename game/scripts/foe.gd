class_name Foe extends Node3D
## One of the Unlit. Stiff parts that hover a hand's width apart, held together by a sick little light (models: tools/foes.py): there is no skeleton, every limb is turned here.
## moves: how it is done, seconds of warning, seconds until the blow is over, seconds to recover, reach, how wide (radians), harm
static var KIND := _whole() # everybody: these, and the champions of the countries (champs.gd)
static func _whole() -> Dictionary: var a := WHO.duplicate(); a.merge(Champs.kinds()); return a
const WHO := {
	husk = {name = "Husk", hp = 60., walk = 1.7, run = 4.2, r = .5, h = 2.2, poise = 30., xp = 35., coins = 4, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .72, .16, .85, 3.0, .9, 16.], ["sweep", .62, .20, .80, 3.2, 2.2, 12.]]},
	mason = {name = "Mason", hp = 160., walk = 1.3, run = 2.9, r = .95, h = 3.6, poise = 95., xp = 90., coins = 11, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.10, .16, 1.30, 5.2, TAU, 30.], ["sweep", .95, .24, 1.05, 4.0, 2.4, 24.]]},
	reed = {name = "Reed", hp = 44., walk = 2.0, run = 4.0, r = .45, h = 2.6, poise = 14., xp = 45., coins = 6, keep = 15., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["bow", 1.05, .10, 1.10, 34., .3, 15.]]},
	hound = {name = "Hound", hp = 38., walk = 2.4, run = 7.6, r = .6, h = 1.4, poise = 16., xp = 30., coins = 3, keep = 0., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .50, .42, .90, 5.6, 1.1, 13.]]},
	glare = {base = 1.321, name = "Glare", hp = 34., walk = 2.2, run = 4.6, r = .8, h = 1.6, poise = 12., xp = 45., coins = 7, keep = 11., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.25, .16, 1.30, 26., .3, 18.]]},
	foreman = {name = "The Foreman", fam = "mason", big = 1.95, boss = true, hp = 440., walk = 1.6, run = 3.6, r = 1.9, h = 7., poise = 330., xp = 700., coins = 90, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.35, .18, 1.25, 8.4, TAU, 34.], ["sweep", 1.05, .28, 1.05, 7.4, 2.5, 27.], ["sweep", .70, .24, .55, 7.0, 2.3, 20.]]},
	digger = {name = "Old Digger", fam = "hound", big = 3.4, boss = true, hp = 500., walk = 2.6, run = 9.5, r = 2.1, h = 5.2, poise = 280., xp = 800., coins = 100, keep = 0., jump = 11., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .85, .60, 1.45, 13., 1.0, 28.], ["leap", .66, .55, .95, 12., 1.0, 22.], ["slam", 1.05, .16, 1.10, 7.6, TAU, 28.]]},
	first = {name = "The First One Fired", fam = "husk", big = 3.5, boss = true, hp = 620., walk = 1.9, run = 4.4, r = 1.6, h = 8., poise = 340., xp = 1000., coins = 130, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", 1.05, .20, 1.05, 8.6, 1.0, 38.], ["sweep", .95, .26, .85, 8.2, 2.6, 28.], ["slam", 1.45, .18, 1.35, 9.8, TAU, 36.]]},
	# the western island (tools/fiends.py): the Vilemarch, then the Everkiln
	imp = {name = "Lamp Thief", fam = "husk", big = .64, hp = 34., walk = 2.6, run = 6.2, r = .4, h = 1.4, poise = 12., xp = 30., coins = 9, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .48, .14, .55, 2.4, 1., 9.], ["sweep", .42, .16, .50, 2.6, 2.2, 8.]]},
	gnasher = {name = "Gnasher", fam = "hound", big = 1.35, hp = 70., walk = 2.4, run = 8.2, r = .9, h = 2., poise = 34., xp = 55., coins = 6, keep = 0., jump = 6., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .60, .44, .95, 7., 1.1, 19.]]},
	brute = {name = "Gaoler", fam = "mason", big = 1.12, hp = 190., walk = 1.4, run = 3.2, r = 1.05, h = 4., poise = 110., xp = 110., coins = 16, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.10, .16, 1.25, 5.6, TAU, 32.], ["sweep", .85, .24, .95, 5.0, 2.5, 26.]]},
	gazer = {base = 1.373, name = "Gazer", fam = "glare", big = 1., hp = 46., walk = 2.4, run = 5., r = .8, h = 1.6, poise = 14., xp = 55., coins = 8, keep = 12., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.15, .16, 1.25, 28., .3, 20.]]},
	tyrant = {name = "The Tyrant of the Vilemarch", fam = "husk", big = 4., boss = true, hp = 980., walk = 2., run = 4.8, r = 1.9, h = 9., poise = 420., xp = 1600., coins = 260, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", 1.05, .20, 1.05, 10.5, 1.0, 40.], ["sweep", .95, .28, .75, 10., 2.7, 30.], ["sweep", .60, .26, .80, 10., 2.7, 26.], ["slam", 1.50, .18, 1.40, 11., TAU, 38.]]},
	cinder = {name = "Cinder", fam = "husk", big = 1.1, hp = 66., walk = 2., run = 5.2, r = .5, h = 2.4, poise = 26., xp = 50., coins = 6, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["sweep", .55, .20, .60, 3.4, 2.4, 14.], ["over", .66, .16, .75, 3.2, .9, 18.]]},
	magma = {name = "Magma Mason", fam = "mason", big = 1.22, hp = 210., walk = 1.2, run = 2.8, r = 1.15, h = 4.4, poise = 130., xp = 120., coins = 15, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.20, .16, 1.35, 6.2, TAU, 35.], ["sweep", 1.0, .24, 1.05, 4.8, 2.4, 27.]]},
	whirl = {base = 1.119, name = "Whirl", fam = "glare", big = 1.1, hp = 48., walk = 2.8, run = 6., r = .9, h = 1.8, poise = 16., xp = 60., coins = 8, keep = 10., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.05, .16, 1.10, 26., .3, 20.]]},
	kilnlord = {name = "The Lord of the Everkiln", fam = "mason", big = 3.05, boss = true, hp = 1150., walk = 1.6, run = 3.8, r = 2.6, h = 11., poise = 520., xp = 2000., coins = 320, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.50, .18, 1.35, 12.5, TAU, 40.], ["sweep", 1.10, .30, 1.00, 11., 2.6, 32.], ["slam", .95, .18, 1.10, 10., TAU, 30.]]},
	# the masters of the second three (tools/bosses2.py)
	cantor = {name = "The Cantor", fam = "mason", big = 2.05, boss = true, hp = 520., walk = 1.5, run = 3.7, r = 2.1, h = 7.5, poise = 360., xp = 900., coins = 120, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.45, .18, 1.35, 9.4, TAU, 33.], ["over", 1.05, .20, 1.0, 8.6, .9, 34.], ["sweep", .90, .28, .90, 8.0, 2.5, 25.]]},
	hours = {name = "The Keeper of Hours", fam = "husk", big = 3.5, boss = true, hp = 470., walk = 2.3, run = 5.6, r = 1.5, h = 8., poise = 300., xp = 1000., coins = 150, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["sweep", 1.0, .26, .55, 8.8, 2.7, 27.], ["sweep", .52, .24, .85, 8.6, 2.7, 24.], ["over", .95, .18, 1.0, 9.0, .9, 36.]]},
	gardener = {name = "The Head Gardener", fam = "hound", big = 3.9, boss = true, hp = 560., walk = 2.4, run = 8.6, r = 2.3, h = 6.4, poise = 330., xp = 1100., coins = 140, keep = 0., jump = 10., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .85, .58, 1.35, 13., 1.0, 29.], ["slam", 1.05, .16, 1.10, 8.6, TAU, 29.], ["leap", .64, .52, .95, 11.5, 1.0, 23.]]},
	# the wide countries (tools/wilds.py): the Rimebound, the Sunken Court, the Overgrown, and four lords
	rime = {name = "Rimewatch", fam = "husk", big = 1.05, hp = 84., walk = 1.8, run = 4.4, r = 0.55, h = 2.4, poise = 34., xp = 55., coins = 7, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .74, .16, .80, 3.8, 1.0, 19.], ["sweep", .62, .20, .75, 4.0, 2.4, 15.]]},
	drift = {name = "Drift", fam = "mason", big = 1.12, hp = 200., walk = 1.2, run = 3.0, r = 1.05, h = 4.2, poise = 120., xp = 115., coins = 15, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.15, .16, 1.30, 6.0, TAU, 33.], ["sweep", .90, .24, 1.0, 5.0, 2.5, 26.]]},
	skate = {name = "Skate", fam = "hound", big = 1.1, hp = 56., walk = 2.6, run = 9.2, r = 0.7, h = 1.6, poise = 22., xp = 45., coins = 5, keep = 0., jump = 7., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .48, .40, .80, 7.5, 1.0, 15.]]},
	usher = {name = "Usher", fam = "reed", big = 1.0, hp = 58., walk = 2.0, run = 4.2, r = 0.45, h = 2.8, poise = 18., xp = 60., coins = 9, keep = 16., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["bow", 1.0, .10, 1.0, 36., .3, 17.]]},
	plinth = {name = "Plinth", fam = "mason", big = 1.18, hp = 215., walk = 1.2, run = 2.8, r = 1.1, h = 4.4, poise = 135., xp = 120., coins = 18, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.10, .16, 1.35, 6.2, TAU, 34.], ["over", .95, .18, 1.0, 5.4, 1.0, 30.]]},
	scarab = {name = "Scarab", fam = "hound", big = 1.1, hp = 78., walk = 2.0, run = 7.0, r = 0.85, h = 1.6, poise = 40., xp = 55., coins = 8, keep = 0., jump = 3., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .62, .42, .95, 6.2, 1.1, 18.]]},
	mirage = {base = 1.266, name = "Mirage", fam = "glare", big = 1.0, hp = 46., walk = 2.6, run = 5.4, r = 0.85, h = 1.8, poise = 14., xp = 60., coins = 10, keep = 12., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.10, .16, 1.15, 28., .3, 20.]]},
	bramble = {name = "Bramble Knight", fam = "husk", big = 1.05, hp = 80., walk = 1.8, run = 4.6, r = 0.5, h = 2.4, poise = 30., xp = 55., coins = 7, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["sweep", .60, .20, .70, 4.6, 2.6, 15.], ["over", .72, .16, .85, 4.2, .9, 19.]]},
	bogback = {name = "Bogback", fam = "mason", big = 1.12, hp = 205., walk = 1.1, run = 2.7, r = 1.1, h = 4.2, poise = 125., xp = 115., coins = 14, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.20, .16, 1.30, 6.4, TAU, 33.], ["sweep", 1.0, .24, 1.0, 5.0, 2.5, 27.]]},
	wisp = {base = 1.008, name = "Foxfire", fam = "glare", big = 1.0, hp = 42., walk = 2.8, run = 5.6, r = 0.8, h = 1.7, poise = 12., xp = 55., coins = 8, keep = 11., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.15, .16, 1.10, 26., .3, 18.]]},
	# the Kept, who hold the Stillwatch (tools/kept.py, hold.gd)
	warder = {name = "Warder", fam = "husk", big = 1.05, hp = 120., walk = 1.5, run = 3.9, r = .6, h = 2.4, poise = 70., xp = 70., coins = 9, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .78, .16, .80, 3.4, .9, 20.], ["sweep", .66, .20, .70, 3.5, 2.3, 16.], ["over", .50, .14, .95, 3.3, .8, 15.]]},
	pike = {name = "Halberdier", fam = "husk", big = 1.1, hp = 92., walk = 1.7, run = 4.3, r = .55, h = 2.5, poise = 42., xp = 70., coins = 9, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .90, .18, .95, 5.2, .7, 23.], ["sweep", .80, .24, .85, 5.2, 2.5, 18.]]},
	bolt = {name = "Arbalist", fam = "reed", big = 1., hp = 78., walk = 1.6, run = 3.6, r = .5, h = 2.4, poise = 26., xp = 75., coins = 10, keep = 15., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["bow", 1.35, .10, 1.55, 40., .3, 21.]]},
	maul = {name = "Bell-Helm", fam = "mason", big = 1.12, hp = 300., walk = 1.3, run = 3.3, r = 1.1, h = 4.2, poise = 170., xp = 190., coins = 30, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.20, .16, 1.30, 6.4, TAU, 36.], ["sweep", .95, .26, .90, 6.0, 2.5, 29.], ["over", .80, .18, 1.10, 6.0, .9, 31.]]},
	mastiff = {name = "War Dog", fam = "hound", big = 1.1, hp = 62., walk = 2.4, run = 8.6, r = .7, h = 1.6, poise = 24., xp = 45., coins = 4, keep = 0., jump = 6., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .50, .42, .85, 6.4, 1.1, 16.]]},
	censer = {base = 1.546, name = "Censer", fam = "glare", big = 1.1, hp = 64., walk = 2.2, run = 4.8, r = .85, h = 2., poise = 20., xp = 80., coins = 12, keep = 11., parts = ["eye", "ring", "veil"],
		moves = [["beam", 1.20, .16, 1.15, 26., .3, 22.]]},
	gaunt = {name = "Ser Nobody", fam = "husk", big = 1.9, boss = true, hp = 640., walk = 2.0, run = 5.0, r = 1.1, h = 4.6, poise = 260., xp = 1100., coins = 160, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", .95, .18, .80, 5.8, .7, 31.], ["sweep", .82, .26, .55, 5.6, 2.5, 25.], ["sweep", .50, .24, .85, 5.6, 2.5, 22.]]},
	castellan = {name = "The Castellan", fam = "husk", big = 2.5, boss = true, hp = 1050., walk = 1.8, run = 4.6, r = 1.4, h = 6., poise = 430., xp = 2600., coins = 420, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["over", 1.10, .20, 1.00, 7.6, .9, 40.], ["sweep", .98, .28, .60, 7.4, 2.7, 31.], ["sweep", .56, .26, .90, 7.4, 2.7, 27.], ["slam", 1.50, .18, 1.35, 8.6, TAU, 36.]]},
	winter = {name = "The Winter That Walked", fam = "mason", big = 3.05, boss = true, hp = 1250., walk = 1.7, run = 4.0, r = 2.6, h = 11., poise = 540., xp = 2400., coins = 380, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["slam", 1.55, .18, 1.40, 12.5, TAU, 40.], ["over", 1.15, .20, 1.05, 12., .9, 40.], ["sweep", 1.05, .30, .95, 11., 2.6, 31.]]},
	sunken = {name = "The Buried Noon", fam = "husk", big = 5.2, boss = true, hp = 1200., walk = 2.1, run = 4.9, r = 2.2, h = 12., poise = 500., xp = 2400., coins = 420, keep = 0., parts = ["body", "head", "arm_l", "arm_r", "leg_l", "leg_r"],
		moves = [["sweep", 1.05, .28, .80, 12., 2.6, 32.], ["over", 1.10, .20, 1.10, 12.5, .9, 42.], ["sweep", .62, .26, .85, 11.5, 2.6, 27.], ["slam", 1.55, .18, 1.40, 12., TAU, 38.]]},
	mother = {name = "Grandmother Root", fam = "hound", big = 6.2, boss = true, hp = 1150., walk = 2.8, run = 10.0, r = 2.8, h = 9., poise = 480., xp = 2400., coins = 360, keep = 0., jump = 14., parts = ["body", "head", "leg_fl", "leg_fr", "leg_bl", "leg_br", "tail"],
		moves = [["leap", .95, .62, 1.45, 17., 1.0, 32.], ["leap", .72, .56, .95, 15., 1.0, 25.], ["slam", 1.15, .16, 1.15, 10., TAU, 32.]]},
	toll = {base = 5.676, name = "The Bell Nobody Rang", fam = "glare", big = 5.0, boss = true, hp = 1000., walk = 2.6, run = 5.2, r = 2.8, h = 9., poise = 420., xp = 2400., coins = 400, keep = 0., parts = ["eye", "ring", "veil"],
		moves = [["slam", 1.60, .18, 1.40, 12., TAU, 36.], ["beam", 1.20, .16, .95, 40., .3, 28.], ["slam", 1.15, .18, 1.05, 10.5, TAU, 29.]]}}
## where each part turns, in metres from the ground between the feet (Astra's NOTES.md)
const AT := {
	warder = {leg_r = [-0.156, 1.035, 0], leg_l = [0.156, 1.035, 0], body = [0, 1.058, 0], head = [0, 1.932, 0.023], arm_r = [-0.46, 1.771, 0], arm_l = [0.46, 1.771, 0]},
	pike = {leg_r = [-0.135, 1.08, 0], leg_l = [0.135, 1.08, 0], body = [0, 1.104, 0], head = [0, 2.016, 0.022], arm_r = [-0.388, 1.848, 0], arm_l = [0.388, 1.848, 0]},
	bolt = {leg_r = [-0.15, 1.035, 0], leg_l = [0.15, 1.035, 0], body = [0, 1.058, 0], head = [0, 1.932, 0.023], arm_r = [-0.442, 1.771, 0], arm_l = [0.442, 1.771, 0]},
	maul = {leg_r = [-0.411, 1.8, 0], leg_l = [0.411, 1.8, 0], body = [0, 1.84, 0], head = [0, 3.36, 0.047], arm_r = [-1.299, 3.08, 0], arm_l = [1.299, 3.08, 0]},
	mastiff = {body = [0, 1.02, 0], tail = [0, 1.05, -0.855], head = [0, 1.155, 1.005], leg_fr = [-0.315, 1.08, 0.495], leg_fl = [0.315, 1.08, 0.495], leg_br = [-0.27, 1.08, -0.66], leg_bl = [0.27, 1.08, -0.66]},
	censer = {eye = [0., 0., 0.], ring = [0., 0., -.386], veil = [0., -.464, 0.]},
	castellan = {leg_r = [-0.411, 2.52, 0], leg_l = [0.411, 2.52, 0], body = [0, 2.576, 0], head = [0, 4.704, 0.056], arm_r = [-1.27, 4.312, 0], arm_l = [1.27, 4.312, 0]},
	gaunt = {leg_r = [-0.272, 1.98, 0], leg_l = [0.272, 1.98, 0], body = [0, 2.024, 0], head = [0, 3.696, 0.041], arm_r = [-0.825, 3.388, 0], arm_l = [0.825, 3.388, 0]},
	husk = {body = [0, 0.9889, 0], head = [0, 1.7414, 0.129], leg_r = [-0.1548, 0.9889, 0], arm_r = [-0.3655, 1.6339, 0], leg_l = [0.1548, 0.9889, 0], arm_l = [0.3655, 1.6339, 0]},
	mason = {body = [0, 1.3337, 0], head = [0, 2.8898, 0.5928], leg_r = [-0.4075, 1.3337, 0], arm_r = [-1.2596, 2.6675, 0], leg_l = [0.4075, 1.3337, 0], arm_l = [1.2596, 2.6675, 0]},
	reed = {body = [0, 1.2069, 0], head = [0, 1.9705, 0.0985], leg_r = [-0.133, 1.2069, 0], arm_r = [-0.303, 1.8719, 0], leg_l = [0.133, 1.2069, 0], arm_l = [0.303, 1.8719, 0]},
	hound = {body = [0, 1.0352, 0], head = [0, 0.992, 0.9058], leg_fr = [-0.23, 0.9777, 0.5032], leg_br = [-0.1869, 0.9777, -0.6182], leg_fl = [0.23, 0.9777, 0.5032], leg_bl = [0.1869, 0.9777, -0.6182], tail = [0, 0.992, -0.8195]},
	glare = {eye = [0, 0, 0], ring = [0, 0, 0], veil = [0, -0.2528, -0.1379]},
	foreman = {body = [0., 2.05, 0.], head = [0., 5.71, 1.134], arm_l = [2.285, 5.08, 0.], arm_r = [-2.285, 5.08, 0.], leg_l = [.66, 1.96, 0.], leg_r = [-.66, 1.96, 0.]},
	digger = {body = [0., 3.506, 0.], head = [0., 3.778, 2.369], leg_fl = [1.593, 3.906, 1.26], leg_fr = [-1.593, 3.906, 1.26], leg_bl = [1.47, 3.724, -1.32], leg_br = [-1.47, 3.724, -1.32], tail = [0., 3.738, -2.286]},
	cantor = {body = [0, 1.951, 0], head = [0, 5.457, 0.579], leg_r = [-0.763, 1.565, 0], arm_r = [-2.459, 4.888, 0], leg_l = [0.763, 1.565, 0], arm_l = [2.459, 4.888, 0]},
	hours = {body = [0, 2.89, 0], head = [0, 6.14, 0], leg_r = [-0.425, 2.78, 0], arm_r = [-1.57, 5.76, 0], leg_l = [0.425, 2.78, 0], arm_l = [1.57, 5.76, 0]},
	gardener = {body = [0, 2.462, 0], head = [0, 2.423, 1.718], leg_fr = [-1.511, 2.619, 1.396], leg_br = [-1.511, 2.619, -1.38], leg_fl = [1.511, 2.619, 1.396], leg_bl = [1.511, 2.619, -1.38], tail = [0, 2.364, -1.699]},
	first = {body = [0., 2.606, 0.], head = [0., 6.293, .227], arm_l = [2.926, 5.645, 0.], arm_r = [-2.926, 5.645, 0.], leg_l = [.804, 2.525, 0.], leg_r = [-.804, 2.525, 0.]},
	imp = {body = [0, 0.2992, 0], head = [0, 0.5728, 0.1453], leg_r = [-0.0769, 0.2992, 0], arm_r = [-0.2137, 0.5472, 0], leg_l = [0.0769, 0.2992, 0], arm_l = [0.2137, 0.5472, 0]},
	gnasher = {body = [0, 1.6344, 0], head = [0, 1.735, 1.5841], leg_fr = [-0.5673, 1.7099, 0.8801], leg_br = [-0.4609, 1.7099, -1.0812], leg_fl = [0.5673, 1.7099, 0.8801], leg_bl = [0.4609, 1.7099, -1.0812], tail = [0, 1.735, -1.4333]},
	brute = {body = [0, 1.7713, 0], head = [0, 3.6311, 0.7085], leg_r = [-0.4871, 1.7713, 0], arm_r = [-1.3285, 3.3654, 0], leg_l = [0.4871, 1.7713, 0], arm_l = [1.3285, 3.3654, 0]},
	gazer = {eye = [0, 0, 0], ring = [0, 0, 0], veil = [0, -0.2627, -0.1433]},
	tyrant = {body = [0., 3.30075, 0.], head = [0., 6.84, .92475], arm_l = [3.49875, 6.345, 0.], arm_r = [-3.49875, 6.345, 0.], leg_l = [.88425, 2.78775, 0.], leg_r = [-.88425, 2.78775, 0.]},
	cinder = {body = [0, 1.2469, 0], head = [0, 2.1301, 0.1299], leg_r = [-0.1714, 1.2469, 0], arm_r = [-0.3637, 1.9742, 0], leg_l = [0.1714, 1.2469, 0], arm_l = [0.3637, 1.9742, 0]},
	magma = {body = [0, 1.795, 0], head = [0, 3.8892, 0.7978], leg_r = [-0.5485, 1.795, 0], arm_r = [-1.6953, 3.59, 0], leg_l = [0.5485, 1.795, 0], arm_l = [1.6953, 3.59, 0]},
	whirl = {eye = [0, 0, 0], ring = [0, 0, 0], veil = [0, -0.2273, -0.0699]},
	kilnlord = {body = [0., 3.8325, 0.], head = [0., 8.2025, 1.9225], arm_l = [5.07, 7.5, 0.], arm_r = [-5.07, 7.5, 0.], leg_l = [1.2325, 3.0875, 0.], leg_r = [-1.2325, 3.0875, 0.]},
	rime = {leg_r = [-0.1522, 1.0391, 0], arm_r = [-0.3866, 1.764, 0], leg_l = [0.1522, 1.0391, 0], arm_l = [0.3866, 1.764, 0], body = [0, 1.0633, 0], head = [0, 1.9332, 0.0725]},
	drift = {leg_r = [-0.5436, 1.4949, 0], arm_r = [-1.7667, 3.0351, 0], leg_l = [0.5436, 1.4949, 0], arm_l = [1.7667, 3.0351, 0], body = [0, 1.5402, 0], head = [0, 3.3069, 0.7248]},
	skate = {leg_br = [-0.431, 0.9698, -0.6645], leg_fr = [-0.431, 0.9698, 0.6645], leg_bl = [0.431, 0.9698, -0.6645], leg_fl = [0.431, 0.9698, 0.6645], body = [0, 1.0237, 0], head = [0, 1.0237, 0.9878], tail = [0, 0.9518, -1.0237]},
	usher = {leg_r = [-0.1348, 1.2424, 0], arm_r = [-0.3701, 2.009, 0], leg_l = [0.1348, 1.2424, 0], arm_l = [0.3701, 2.009, 0], body = [0, 1.2424, 0], head = [0, 2.1147, 0.0264], arrow = [-0.4229, 1.0309, 0.0793]},
	plinth = {leg_r = [-0.5182, 1.5547, 0], arm_r = [-1.6489, 3.2507, 0], leg_l = [0.5182, 1.5547, 0], arm_l = [1.6489, 3.2507, 0], body = [0, 1.6018, 0], head = [0, 3.6275, 0.4711]},
	scarab = {leg_br = [-0.6512, 0.7392, -0.528], leg_fr = [-0.6512, 0.7392, 0.528], leg_bl = [0.6512, 0.7392, -0.528], leg_fl = [0.6512, 0.7392, 0.528], body = [0, 0.7568, 0], head = [0, 0.792, 0.8272], tail = [0, 0.8096, -0.9856]},
	mirage = {eye = [0., 0., 0.], ring = [0., 0., 0.], veil = [0., -0.3234, -0.45]},
	bramble = {leg_r = [-0.1548, 0.9067, 0], arm_r = [-0.376, 1.5481, 0], leg_l = [0.1548, 0.9067, 0], arm_l = [0.376, 1.5481, 0], body = [0, 0.9288, 0], head = [0, 1.6808, 0.0663]},
	bogback = {leg_r = [-0.4845, 1.2299, 0], arm_r = [-1.3417, 2.3479, 0], leg_l = [0.4845, 1.2299, 0], arm_l = [1.3417, 2.3479, 0], body = [0, 1.2671, 0], head = [0, 2.2734, 0.7081]},
	wisp = {eye = [0, 0, 0], ring = [0, 0, 0], veil = [0, -0.2839, 0]},
	winter = {leg_r = [-1.07269, 2.82801, 0.], leg_l = [1.07269, 2.82801, 0.], body = [0., 3.02305, 0.], head = [0., 6.43617, 1.95036], arm_r = [-4.77837, 6.0461, 0.195035], arm_l = [4.77837, 6.0461, 0.195035]},
	sunken = {leg_r = [-0.75, 4.78125, 0.], leg_l = [0.75, 4.78125, 0.], body = [0., 4.875, 0.], head = [0., 8.0625, 0.28125], arm_r = [-3., 7.40625, 0.], arm_l = [3., 7.40625, 0.]},
	mother = {body = [0., 3.46825, 0.], leg_br = [-2.18651, 3.31746, -2.56349], leg_bl = [2.18651, 3.31746, -2.56349], leg_fr = [-2.18651, 3.54365, 2.56349], leg_fl = [2.18651, 3.54365, 2.56349], head = [0., 3.84524, 4.07143], tail = [0., 3.46825, -3.61905]},
	toll = {eye = [0., 0., 0.], ring = [0., -0.3274, -3.0561], veil = [0., -1.8009, -0.8186]}}
var kind := ""
var fam := "" # which of the five it is put together and moves like
var J: Dictionary
var D: Dictionary
var fray
var at := Vector3.ZERO # metres from the middle of the camp; y is a height above the sea
var yaw := 0.
var home := Vector3.ZERO
var hp := 1.
var full := 1.
var hard := 1.
var poise := 0.
var state := "idle" # idle, walk, hunt, wind, blow, rest, reel, dead
var t := 0.
var mv: Array = []
var hit := false
var ph := 0.
var go := 0. # how fast it is going, 0 to 1 of a run
var rng := RandomNumberGenerator.new()
var part := {}
var far: MeshInstance3D
var side := 1.
var goal := Vector3.ZERO
var from := Vector3.ZERO
var aim := Vector3.ZERO
var white := 0. # just been struck
var bits := [] # what it falls into
var beam: MeshInstance3D
var seen := 0.

static var skinned := {}
static func model(w: World, n: String, size: Vector3) -> Array: # [near, details, far]; a plain block while there is no model
	if ResourceLoader.exists("res://models/%s.glb" % n): var e := w.load_asset(n); if not skinned.has(n): skinned[n] = true; for q in [e.mesh, e.det, e.far]: if q: w.skin_mesh(q)
	if ResourceLoader.exists("res://models/%s.glb" % n): var e: Dictionary = w.lib[n]; return [e.mesh, e.det, e.far]
	var b := BoxMesh.new(); b.size = size; var m := StandardMaterial3D.new(); m.albedo_color = Color(.25, .27, .32); b.material = m; return [b, null, b]
var chill := 0. # how long it will go slowly, and how long it will burn (armoury.gd)
var burn := 0.
var leap := 6. # how far a lord jumps: to where you stood, not through you
func setup(f, k: String, p: Vector3, seed_: int, tier: float) -> void:
	fray = f; kind = k; D = KIND[k]; fam = D.get("fam", k); J = AT.get(k, Champs.joints[k].at if Champs.joints.has(k) else AT[fam]); var own := ResourceLoader.exists("res://models/fo_%s_%s.glb" % [k, D.parts[0]]) or fam == k; var mk := k if own else fam
	if not own: J = AT[fam]; scale = Vector3.ONE * float(D.big)
	at = p; home = p; rng.seed = seed_; hard = .85 + .30 * tier; full = D.hp * (1.45 + .45 * tier); if D.get("boss", false): hard = .80 + .17 * tier; full = D.hp * (1.35 + .22 * tier)
	hp = full; poise = D.poise; yaw = rng.randf() * TAU; t = rng.randf() * 4.; side = 1. if rng.randf() < .5 else -1.; ph = rng.randf() * 6.
	for n in D.parts:
		var mi := MeshInstance3D.new(); var m := model(f.w, "fo_%s_%s" % [mk, n], Vector3(.4, D.h * .3, .3)); mi.mesh = m[0]; add_child(mi); part[n] = mi
		if m[1]: var de := MeshInstance3D.new(); de.mesh = m[1]; de.visibility_range_end = 18. if fam == k else 45.; de.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; mi.add_child(de)
	far = MeshInstance3D.new(); far.mesh = model(f.w, "fo_%s_all" % mk, Vector3(.8, D.h, .6))[2]; add_child(far); far.visible = false; if fam == "glare": far.position.y = -float(D.get("base", 1.6))
	if D.has("boss"): # the light it is held together by falls on the rest of it
		var col: Color = D.col if D.has("col") else {foreman = Color(.75, 1., .5), digger = Color(1., .85, .5), first = Color(1., .7, .45), cantor = Color(1., .72, .42), hours = Color(1., .9, .62), gardener = Color(.86, .62, 1.), tyrant = Color(.62, 1., .45), kilnlord = Color(1., .58, .28), winter = Color(.60, .88, 1.), sunken = Color(1., .82, .48), mother = Color(.80, .62, 1.), toll = Color(1., .78, .42), gaunt = Color(1., .88, .60), castellan = Color(1., .82, .45)}.get(k, Color(1, 1, 1))
		for q in [[Vector3(0, D.h * .62, D.h * .75), 1.], [Vector3(-D.h * .7, D.h * 1.05, -D.h * .45), .8]]: var l := OmniLight3D.new(); l.position = q[0]; l.light_color = col if q[1] == 1. else Color(.72, .80, 1.); l.omni_range = D.h * 2.1; l.light_energy = q[1] * 2.6; l.omni_attenuation = .9; add_child(l)
	if far.mesh == null: far.mesh = model(f.w, "fo_%s_all" % mk, Vector3.ONE)[0]
func hover() -> float: return 0. if fam != "glare" else 2.7 if not D.has("boss") else float(D.base) # how high above the ground its eye floats
func aloft() -> float: return hover() if D.has("boss") else 0. # what is not counted when one asks whether a blade reaches it
func middle() -> Vector3: return global_position + Vector3.UP * (D.h * .55 if fam != "glare" else 0.)
func alive() -> bool: return state != "dead"

static func swing(u: float) -> float: return lerpf(0., 1., ease(u, -1.8)) # winding up
func pose(d: float, look: Vector3) -> void:
	var w := Time.get_ticks_msec() * .001 + ph; var wu := 0.; var bl := 0.; var name_: String = mv[0] if mv.size() else ""
	if state == "wind": wu = swing(clampf(t / mv[1], 0., 1.))
	elif state == "blow": wu = 1. - clampf(t / (mv[2] * .7), 0., 1.); bl = 1. - wu
	elif state == "rest": bl = 1. - smoothstep(.35, 1., t / mv[3])
	ph += d * (3. + 5.5 * go) * (1. if go > .03 else 0.) * (1.7 if fam == "hound" else .75 if fam == "mason" else 1.) * (.5 if D.has("boss") else 1.); var a := sin(ph); var c := cos(ph); var reel := sin(clampf(t / (1.2 if not D.has("boss") else 1.6), 0., 1.) * PI) if state == "reel" else 0.
	var lk := clampf(wrapf(atan2(look.x - global_position.x, look.z - global_position.z) - yaw, -PI, PI), -1.1, 1.1) * (1. if state != "idle" or not Play.game else .2)
	var B := {}; var O := {}; for n in J: B[n] = Basis(); O[n] = Vector3(J[n][0], J[n][1], J[n][2])
	if fam == "glare":
		var fast := 1. + wu * 9.; ring_ += d * fast * 1.1; var bob := Vector3(0, sin(w * 1.4) * .16, 0); var tilt := Basis(Vector3.RIGHT, clampf(atan2(global_position.y - look.y, Vector2(look.x - global_position.x, look.z - global_position.z).length()), -1.2, 1.2) if state != "idle" else .2)
		if D.has("boss"): tilt = Basis(Vector3.RIGHT, .10 + .16 * sin(w * .9) + (-.35 * wu + .2 * bl if name_ == "slam" else .12 * wu)) * Basis(Vector3.BACK, .10 * sin(w * .7)); bob *= 2.; ring_ -= d * fast * .75 # so great a bell swings, slowly
		B.eye = tilt * Basis.from_scale(Vector3.ONE * (1. + (.22 * wu - .5 * bl) * (1. if not D.has("boss") else .12))); B.ring = tilt * Basis(Vector3.BACK, ring_) * Basis.from_scale(Vector3.ONE * (1. - .22 * wu + .35 * bl)); B.veil = Basis(Vector3.RIGHT, .25 * go + .12 * sin(w * 1.9)) * Basis(Vector3.BACK, .1 * sin(w * 1.3)); for n in O: O[n] += bob + Vector3(0, 0, -.5 * reel)
	elif fam == "hound":
		var cr := wu * .34; var gal := smoothstep(.45, .8, go); var sw := .62 * minf(go * 2.4, 1.); var lift := sin(clampf(t / mv[2], 0., 1.) * PI) if state == "blow" else 0.
		var big: float = float(D.get("big", 1.)) if scale.x < 1.01 else 1.; var y: float = (-cr + absf(c) * .07 * go - .25 * reel) * big; var bp := .26 * wu - .42 * lift * (1. - 2. * bl) + a * .10 * gal; B.body = Basis(Vector3.RIGHT, bp) * Basis(Vector3.BACK, .5 * reel)
		for n in ["leg_fl", "leg_fr", "leg_bl", "leg_br"]:
			var fr: bool = n[4] == "f"; var lf: bool = n[5] == "l"; var q := ph + (0. if fr == lf else PI) * (1. - gal) + (0. if fr else PI * .9) * gal + (.35 if lf else 0.) * gal; B[n] = Basis(Vector3.RIGHT, sin(q) * sw * (1. - lift) + (-1. if fr else 1.) * (.9 * lift + .35 * wu)); O[n].y += maxf(cos(q), 0.) * .10 * go * big
		B.head = Basis(Vector3.UP, lk * .8) * Basis(Vector3.RIGHT, .30 * wu - .35 * lift + .08 * sin(w * 1.7)); B.tail = Basis(Vector3.UP, sin(w * 5.) * (.15 + .35 * go)) * Basis(Vector3.RIGHT, .25 * wu); for n in O: O[n].y += y
	else:
		var lum: float = {husk = 1., mason = .55, reed = .8}[fam]; var y: float = (absf(c) - .5) * .09 * go * D.h * .4 - .07 * D.h * reel - .05 * D.h * wu; var by := 0.; var bp := .10 * lum + .16 * go; var ar := Vector2(a * .55 * go, 0.); var al := Vector2(-a * .55 * go, 0.); var out := .10 + .03 * sin(w * 1.3)
		match name_:
			"over": ar = ar.lerp(Vector2(-2.85, 0), wu).lerp(Vector2(-.55, .1), bl); bp += -.28 * wu + .42 * bl; by = -.35 * wu + .25 * bl; al = al.lerp(Vector2(-.9, 0), maxf(wu, bl) * .7)
			"sweep": ar = ar.lerp(Vector2(-1.45, -1.45), wu).lerp(Vector2(-1.35, 1.15), bl); by = -.75 * wu + .65 * bl; bp += .12 * bl; al = al.lerp(Vector2(.5, 0), wu)
			"slam": ar = ar.lerp(Vector2(-2.9, .1), wu).lerp(Vector2(-.75, .15), bl); al = al.lerp(Vector2(-2.9, -.1), wu).lerp(Vector2(-.75, -.15), bl); bp += -.32 * wu + .55 * bl; y -= .10 * D.h * bl
			"bow": var k := maxf(wu, bl); al = al.lerp(Vector2(-1.55 + aim.y, .55), k); ar = ar.lerp(Vector2(-1.55 + aim.y, .55 - .9 * wu), k); by = .75 * k; bp = lerpf(bp, 0., k)
		if state == "reel": bp -= .55 * reel; ar = ar.lerp(Vector2(.6, -.6), reel); al = al.lerp(Vector2(.6, .6), reel)
		var bb := Basis(Vector3.UP, by) * Basis(Vector3.RIGHT, bp) * Basis(Vector3.BACK, .05 * a * go); B.body = bb; var hip: Vector3 = O.body
		for n in ["head", "arm_l", "arm_r"]: O[n] = hip + bb * (O[n] - hip)
		B.head = bb * Basis(Vector3.UP, lk - by) * Basis(Vector3.RIGHT, -bp * .7 + .07 * sin(w * .9) + .3 * reel) * Basis(Vector3.BACK, .12 * sin(w * .6))
		B.arm_r = bb * Basis(Vector3.UP, ar.y) * Basis(Vector3.BACK, -out) * Basis(Vector3.RIGHT, ar.x); B.arm_l = bb * Basis(Vector3.UP, al.y) * Basis(Vector3.BACK, out) * Basis(Vector3.RIGHT, al.x)
		B.leg_l = Basis(Vector3.RIGHT, a * .62 * go + .1 * wu); B.leg_r = Basis(Vector3.RIGHT, -a * .62 * go - .25 * maxf(wu, bl)); O.leg_l.y += maxf(c, 0.) * .10 * go * D.h * .4; O.leg_r.y += maxf(-c, 0.) * .10 * go * D.h * .4
		for n in O: O[n].y += y
	for n in part: part[n].transform = Transform3D(B[n], O[n] + Vector3(0, .012 * sin(w * 2.1 + n.length()), 0))
var ring_ := 0.

var turned := false # has stopped holding back
func strike(harm: float, push: Vector3, force: float) -> void: # struck by the hero
	if state == "dead": return
	hp -= harm; white = 1.; poise -= force; seen = 9.; if state in ["idle", "walk"]: state = "hunt"; t = 0.
	at += push * (0. if D.has("boss") else .25 if fam == "mason" else .8); if hp <= 0.: fall(push); return
	if poise <= 0. and state != "reel": poise = D.poise * 2.2; state = "reel"; t = 0.; mv = []; _dark()
func _dark() -> void: if beam: beam.queue_free(); beam = null
func fall(push: Vector3) -> void:
	state = "dead"; t = 0.; _dark(); far.visible = false
	for n in part: var p: MeshInstance3D = part[n]; p.visible = true; bits.append([p, push * rng.randf_range(1., 3.) + Vector3(rng.randf_range(-1.6, 1.6), rng.randf_range(1.5, 4.5), rng.randf_range(-1.6, 1.6)), Vector3(rng.randf() - .5, rng.randf() - .5, rng.randf() - .5).normalized(), rng.randf_range(2., 7.)])
func _tumble(d: float) -> bool: # true when there is nothing left
	t += d
	for q in bits:
		var p: MeshInstance3D = q[0]; q[1].y -= 16. * d; var o: Vector3 = p.global_position + q[1] * d; var g: float = fray.floor_(o) + .16
		if o.y < g: o.y = g; q[1] = Vector3(q[1].x * .55, -q[1].y * .28 if q[1].y < -1.5 else 0., q[1].z * .55); q[3] *= .5
		p.global_transform = Transform3D(Basis(q[2], q[3] * d) * p.global_transform.basis, o); if t > 2.6: p.scale *= maxf(1. - d * 2.6, .01)
	return t > 4.2
var wait := 1. # seconds before it dares again
var lift := 0.
func mv_reach() -> float: return D.moves[0][4]
