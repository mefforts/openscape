class_name Play
## Whether there is a game in the world. There is not, for now: the world is for walking about in and looking at, so nobody means you any harm, nobody wants anything done, and nothing is for sale.
## Everything that was made for it is still here (fray, foe, champs, gather, trade, letters, errand, arcade, mending, skills) and is switched on with --game, by the checks that test it, and by pictures that ask for it.
static var game := _asked()
static func _asked() -> bool:
	var a := OS.get_cmdline_user_args()
	return not "--world" in a and ("--game" in a or "--selftest" in a or a.size() > 0 and a[0].begins_with("--shots"))
