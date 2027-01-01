class_name Errand extends Node3D
## Thirty-two errands: somebody stands at the foot of every country's great landmark, and would like a small thing seen to. One entry of ALL is one errand, in the order of the countries (tools/zones.py). Kept in user://errands.cfg.
## Kinds of step: [kind, what of it, what you were asked, what happens]
##   find KIND: go to the nearest wonder of that kind (Finds.OF)   town: ask anybody in the nearest town (%s is its name)   lamp: light any dead lamp in this country
##   bring SORT N: wood, ore or fish, handed over on the spot      night: be at the landmark after dark              high M: be that far above it
const ALL := [
	{who = "Tilda Grist, Miller", fig = 10, ask = "She won't grind. Three days of good wind and she only looks at it. I think she's waiting for somebody. Ask in %s, would you? I can't leave her like this.",
		steps = [["town", 0, "Ask in %s who the mill is waiting for", "Waiting? Course she is. The miller's boy used to ring the old bell out in the grass when dinner was ready. He moved away in spring. Nobody's rung it since."], ["find", "bell", "Ring the old bell in the grass", "You put your shoulder to it. It is cracked right through, and it rings like a dropped pan. Far behind you, something large begins to creak."]],
		end = "There she goes! Hear that? That's flour, that is. ...He's fourteen, you know. I'll write and tell him she missed him.", keep = "Bag of Patient Flour", about = "it rises when it is ready"},
	{who = "Perrin Hark, Horn-warden", fig = 9, ask = "Shh. It's heard something. There, that tick. We've no clocks out here, the damp gets them. Find whatever is ticking, and tell it that it's all right.",
		steps = [["find", "clock", "Find what is ticking", "It has stopped. No. It is only ticking very slowly, the way you breathe when you don't want to be found. You tell it that it's all right."], ["night", 0, "Stand by the horn after dark", "The horn goes quiet in a new way. Then, out of all that listening, comes one small tock."]],
		end = "It answered! Forty years I've sat by this thing, and that's the first time it's ever had a reply.", keep = "Borrowed Tock", about = "to be given back when asked for"},
	{who = "Corrie Clapper, Ringer", fig = 14, ask = "Twelve of them ring for the tide. The thirteenth's for whoever is late, and it rang this morning all by itself. Somebody's out past their time. Look on the quay first, they mostly are.",
		steps = [["find", "harbour", "See who is waiting on the quay", "A ship's cat sits on the very end of the pier, looking at the sea. It has clearly been told to wait. You sit with it a while. A sail comes round the point."]],
		end = "With the cat! That'll be old Fenn. Nine weeks late, and he'll say it was the wind. Thank you, love. Now I can have my tea.", keep = "Thirteenth Clapper", about = "wrapped in a sock, so as not to start anything"},
	{who = "Nadir, Keeper of the Log", fig = 17, ask = "My family has kept this buoy since there was water. We write down every ship. There has not been one since my great-grandfather. But this morning I heard something sing. Go and see what I should write.",
		steps = [["find", "whale", "Find what was singing", "Barnacles as big as cartwheels, and windows in his side. Behind the third window a kettle is just coming to the boil."], ["high", 170, "Look at the salt from high above the buoy", "From up here you can see it. The salt still has waves in it. The whole desert is a sea holding its breath."]],
		end = "One whale, inbound, kettle on. Sea calm. ...I shall write that in ink.", keep = "Log of No Ships", about = "one entry"},
	{who = "Skadda Icewright", fig = 16, ask = "The river's asleep, and somebody's let the lights go out. You don't leave anyone to sleep in the dark without asking them. Light one of the waylamps in these hills. Any of them.",
		steps = [["lamp", 0, "Light a dead lamp in these hills", "The light goes up. Somewhere under a great deal of ice, something turns over and is comfortable."], ["bring", "wood", 6, "And that's for me. I'm not a river."]],
		end = "Warm as toast, the both of us. It'll be spring in, oh, four hundred years. I'll tell it you came by.", keep = "Splinter of River", about = "it has not melted. It is thinking about it"},
	{who = "Holm, Postmaster", fig = 15, ask = "It's been stuck here since before there were stamps. I've read the label. It's for whoever lives behind the door with no house. Tell them it's on its way, would you? That's all anybody wants to know.",
		steps = [["find", "door", "Knock at the door with no house", "Nobody comes. But the light behind it goes out, and on again, and out, and on, the way it would if somebody were suddenly very busy tidying up."]],
		end = "Tidying! Then they know. Oh, that's good. That's nearly the same as getting it.", keep = "Frozen Stamp", about = "a picture of the sleigh, arriving"},
	{who = "Ylva, Storm-minder", fig = 16, ask = "Hush, it's only just gone off. It gets frightened on its own up there when it can't see anybody. Would you go up? High as you can, over the towers. Give it a wave.",
		steps = [["high", 240, "Fly high over the towers, and wave", "You wave. Far below, in the middle of seven towers, the lightning goes off once, softly, like somebody turning over in bed."]],
		end = "Did you see? That was a smile. People say it's a storm. I say it's a storm that's had a good day.", keep = "Lightning in a Thimble", about = "for reading by"},
	{who = "Askel Rope-and-a-Half", fig = 15, ask = "Everybody lives on the anchor and nobody ever looks up for the ship. I do. I've a crick in my neck from it. There's a stone giant sat down inland with a lamp. Ask him if he's dropped anything.",
		steps = [["find", "giant", "Ask the giant if he has dropped anything", "He doesn't say. But there is a loop of old rope round his wrist, thick as an oak, and the end of it has been cut clean through."]],
		end = "Cut it himself! He wasn't lost, then. He stopped. ...I'll leave it where it is. It's a good place to stop.", keep = "Yard of Giant's Rope", about = "it takes two people to hold it, and a third to believe it"},
	{who = "Wenna Halfmoon, Reader", fig = 13, ask = "She measured everything there is, and wrote down one line a night for sixty years. The last line only says 'ask him'. There's one him for miles, and he's made of stone. Would you?",
		steps = [["find", "giant", "Ask him", "He is holding his lamp at just the height of a person's face. The step in front of him is worn to a hollow, sixty years deep."]],
		end = "So that's where she went in the evenings. ...I'm going to finish the book for her. I'll put: 'Asked. He kept the light on.'", keep = "The Last Line", about = "in two different hands"},
	{who = "Naran, Kite-mother", fig = 26, ask = "The red one's missing. It always was a show-off. It'll be somewhere it can be looked at from all sides. And bring wood back with you. It'll have broken its nose.",
		steps = [["find", "chess", "Find where a show-off would stand", "There it is, in the middle of the board, very straight, pretending to be a bishop."], ["bring", "wood", 4, "That'll do for a nose. Hold still, you."]],
		end = "A bishop! You ridiculous thing. ...Look at it go. You'd think it had been to the moon.", keep = "Red Tail", about = "it points at whoever is watching"},
	{who = "Kasim of the Shade, Tea Seller", fig = 17, ask = "Four o'clock has gone missing. The shadow goes three, and then five. Nobody minds but the tea sellers, and I am a tea seller. There's a clock come down in the sand. Look behind it.",
		steps = [["find", "clock", "Look behind the fallen clock", "Behind the great face, in the cool, lies an hour's worth of shade with nothing there to cast it. Two goats and a boy are asleep in it."]],
		end = "Asleep! Well, it is the best hour for it. Leave it. Leave it there. I'll sell them tea when they wake.", keep = "Slice of Four O'Clock", about = "keep out of the sun"},
	{who = "Zahira of the Nine Wells", fig = 18, ask = "A thousand basins, and the last one has never been full. They say it leaks. It does not leak. Somebody is drinking it. The pipe goes off towards that old engine that won't stop.",
		steps = [["find", "spindle", "Follow the pipe to the old engine", "The rope goes down, the bucket comes up. At the bottom of the shaft, very small and a long way off, somebody is watering a garden."]],
		end = "A garden? Under all this? ...Then it isn't the last basin, is it. It's only the last one we could see.", keep = "Copper Cup", about = "nearly full"},
	{who = "Safiya Bluetile, Glazier", fig = 18, ask = "One pane left. His eye. I've tried every colour, and he looks surprised in all of them. There's a giant over the dunes with a lamp that has never gone out. Tell me what colour that is.",
		steps = [["find", "giant", "Look at the giant's lamp", "You look for a long time. It isn't yellow. It is the colour a window is when you are nearly home."], ["bring", "ore", 3, "That will melt nicely. Nearly home, you said?"]],
		end = "Nearly home. ...Yes. Hold the ladder. There. Look at him. He knows us.", keep = "Offcut of an Eye", about = "it looks surprised"},
	{who = "Leilat Farwalker", fig = 18, ask = "It closed a petal this morning. Only one, but I count them. I expect somebody has told it there's a dark lamp in its own country. The wind gossips.",
		steps = [["lamp", 0, "Light a dead lamp in this country", "The lamp catches. Away over the gold grass, something unfolds that had been folded."]],
		end = "All of them! Count them. No, you have to count them, that's how it knows you looked.", keep = "Fallen Petal", about = "still warm"},
	{who = "Hobb Marrow, Leaf-counter", fig = 7, ask = "It's dropped a leaf. I know. I know. But this one was green. All my days I've not seen it drop a green one. The wind took it over to where those two hills have their game. I'd like to know why.",
		steps = [["find", "chess", "Find the green leaf", "The leaf is lying on the board, one square in front of the white king. It is, now you look at it, a very good move."]],
		end = "It's playing! All these years I thought it was dropping leaves. It's been making suggestions.", keep = "The Green Leaf", about = "a very good move"},
	{who = "Mei Paperlantern", fig = 20, ask = "Ten umbrellas, nine people. I count them every night. Somebody's not come home to be under hers. She'll be up that stair of books, I should think. She never could put one down.",
		steps = [["find", "library", "Look for her on the stair of books", "On the top step there is a cushion, and a note for a bookmark: 'Just this chapter.' It is dated eleven springs ago. The cushion is warm."], ["night", 0, "Wait by the umbrellas after dark", "The smallest umbrella tips politely to one side, the way you would to let somebody in."]],
		end = "She's finished it, then. ...Was it good? No, never mind. She'll tell me. She'll tell me the whole of it.", keep = "The Smallest Umbrella", about = "room for one more"},
	{who = "Bram Copperfield, Steward", fig = 9, ask = "Nine kings, one crown, and not one of them was glad of it. People will keep asking me who's next. I'd like to say 'nobody', and be right. There's a library in the grass. See what the rule is.",
		steps = [["find", "library", "Look up the Law of Reigns", "Law of Reigns, second volume. The page is worn thin with being looked at. 'When nobody asks for it,' it says, 'it belongs to the tree.'"]],
		end = "The tree! Well. Long live the tree. ...You know, it looks better already.", keep = "Acorn of the Realm", about = "next in line"},
	{who = "Tamsin of the Thumb", fig = 14, ask = "My kitchen's in the thumb, it's very snug. But I do worry about his other hand. Cold, up here, with only one glove. There are two hands lying out past the hill with a pond in them. See if they're cold.",
		steps = [["find", "hands", "Feel whether the stone hands are cold", "You lay your palm flat on one. It has been out in the sun all day with nothing to do but hold a pond, and it is warm."]],
		end = "Warm! Oh, good. Oh, that is good. Then we can keep the house.", keep = "Very Large Thread", about = "or a very small rope"},
	{who = "Grit Slowbronze, Gaffer", fig = 21, ask = "It sat down for lunch a hundred and six years ago. I could blow the whistle, I've got it here. But I look at those knees and I think: one more day. Fetch it some ore, would you? So there's something hot when it does get up.",
		steps = [["bring", "ore", 6, "That's its breakfast. Now tell them in the village to get their washing off its legs."], ["town", 0, "Tell %s to take the washing off the legs", "Off the legs? Again? ...It's all right. We only ever use the one peg."]],
		end = "Fed, and clear. Right. I'll blow it tomorrow. ...I said that yesterday as well. Don't tell it.", keep = "The Pea from the Whistle", about = "so that nobody can, by accident"},
	{who = "Tansy, Second Voice", fig = 24, ask = "The marsh sings along with them, a little flat. It's been flat since my sister went. She had the low part. I'm not asking you to bring her back. Only go and stand by a dragon. They hum low.",
		steps = [["find", "dragon", "Listen to the dragon's bones", "You put your ear to the ribs. It is less a sound than a floor. You hum it all the way back, so as not to lose it."]],
		end = "Do it again. ...There. Hear the bells come up to meet it? That was her. That was exactly her.", keep = "The Low Part", about = "you find you still know it"},
	{who = "Hana Carpwatcher", fig = 20, ask = "It's guarding the flower. But the flower is guarding something too, I've seen it breathe. You can't just look. You have to have brought something. Fish, I should think. Three.",
		steps = [["bring", "fish", 3, "Put them there. Not so close. Now we wait for dark, and we don't talk."], ["night", 0, "Wait by the serpent after dark", "The flower opens. Inside it, asleep, is an extremely small serpent, with a bud on its nose."]],
		end = "A little one! That's why it never moves. ...Shh. Walk backwards. Keep smiling.", keep = "Bud of Jade", about = "it will open when it wants to"},
	{who = "Olwen Idle, Retired", fig = 13, ask = "Somebody winds it. Forty summers I've been here, and I've never met them. I leave a bun, the bun goes. I'd just like to say thank you. Come after dark, they'll be shy in the day.",
		steps = [["night", 0, "Watch the lighthouse after dark", "The light goes round. For one turn there is a shape in it: small, on tiptoe, with a key as long as its arm. It is eating a bun."]],
		end = "On tiptoe? ...Then I'll leave a box out as well. To stand on.", keep = "The Spare Key", about = "in case it is ever your turn"},
	{who = "Ren Ninebells", fig = 19, ask = "He's had it since Tuesday. He says it was cold, and he was warm, and that was that. But there may be people somewhere going without. Ask in %s if anybody's missing one.",
		steps = [["town", 0, "Ask in %s if anybody is missing the moon", "The moon? No, we've got ours. ...He's got one as well? Then there's two. Somebody ought to go up and make sure."], ["high", 190, "Go up above the moon fisher and count the moons", "You can see them both from here: the one in the sky, and the one that was cold. They are very alike. They are looking at each other."]],
		end = "Two! Then he needn't give it back. He only has to hold it where the other one can see.", keep = "Moon on a Thread", about = "it is only borrowed. They all are"},
	{who = "Vesta Hammerfall", fig = 22, ask = "He put it down to wipe his forehead. Then he retired. Nobody has told the anvils, they're still up there waiting for the next blow. Light a lamp, any that's dark. Let them see there's work being done.",
		steps = [["lamp", 0, "Light a dead lamp in this country", "The lamp catches, with a noise like a small blow on a large anvil."], ["bring", "ore", 4, "And that's to be getting on with."]],
		end = "Hear that? They rang. He'll have heard it, wherever he is, and he'll have thought: ah. They're managing.", keep = "The Spark That Stayed", about = "it has been no trouble"},
	{who = "Doss Ashby, Guide", fig = 21, ask = "It's a model. That's what I tell the visitors. Only, last week, somebody on it lit a fire. A tiny one. I'd like to answer, and I don't know how. There's a bronze sky out in the ash. Whoever built that would have known.",
		steps = [["find", "orrery", "Look for an answer in the bronze sky", "On the inside of the smallest planet somebody has scratched: 'To answer: one light, held still. That is all a star is.'"], ["night", 0, "Hold up a light beside the ember world after dark", "You hold it up, and you hold it still. After a while, on the dark side of the world, somebody does the same."]],
		end = "They answered. ...I'm not telling the visitors. You're not to tell the visitors.", keep = "Greetings from the Dark Side", about = "a very small postcard"},
	{who = "Lumen Underleaf", fig = 23, ask = "It hums when you're not listening. I've tried to catch it at it. Never once. You go. Have a look at that old engine, think about something else, and then come and tell me what you've got stuck in your head.",
		steps = [["find", "spindle", "Look at the old engine and think of something else", "The wheels go round. You think about lunch. You notice that you have been humming for some time."]],
		end = "That's it! That's the tune! ...Don't listen to it! Quick, talk about something. What was the lunch?", keep = "Something Stuck in Your Head", about = "sorry"},
	{who = "Hush, Who Lives Nearby", fig = 24, ask = "People say it's a funeral. I asked the last one, the little one, and it said 'Careful.' That was all. I think it's the dark ahead they mind. Would you light something for them?",
		steps = [["lamp", 0, "Light a dead lamp in these woods", "A light stands up among the grey trees, a long way ahead. Behind you seven very large people let out one breath."]],
		end = "They've moved! A hand's breadth! ...It isn't a funeral. You don't carry a light that carefully to a funeral. They're taking it to somebody.", keep = "Drip of Old Wax", about = "the shape of a very large thumb"},
	{who = "Altan Two-Horses", fig = 25, ask = "The eldest isn't speaking to the youngest. You can hear it, there's a pause. It's about a bell. The youngest swears it was cracked when she got there. Would you go and look? Properly. Look at the edges.",
		steps = [["find", "bell", "Look at the edges of the crack", "The edges are worn round and soft. Birds have nested in it for a great many years. It has not been anybody's fault for centuries."]],
		end = "Worn round! Did you hear that, the pair of you? Round! ...There. Listen. No pause.", keep = "Feather from the Bell", about = "an apology, accepted"},
	{who = "Mag Underbough", fig = 10, ask = "Every window has the kettle on, and number forty's gone out. He went to look at a pond he'd heard about, held up in two hands. He'll have forgotten the time. He'll have forgotten it on purpose.",
		steps = [["find", "hands", "Look for number forty at the pond", "There is a small chair by the water, and a small man in it, who looks at you as if you were rain. 'Is it the kettle?' he says. 'Tell her ten minutes.'"]],
		end = "Ten minutes! That's what he said on Thursday. ...Did he look happy? ...Make it twenty.", keep = "Number Forty's Teaspoon", about = "he will want it back, eventually"},
	{who = "Orm Halfaxe, Ferryman", fig = 15, ask = "Three hundred years on one leg, so as not to wake the lake. I'd like to give it an hour off, but I can't stand that still. The stone fellow can. Go and ask whether he'd mind.",
		steps = [["find", "giant", "Ask the giant to stand in for an hour", "There is a heron on his shoulder, a small one, an ordinary one. It is standing on one leg. They both look at you until you feel loud."]],
		end = "He's teaching one already? ...Then there's another coming, and it knows. That's why it's never tired.", keep = "Grey Feather", about = "it stands up by itself"},
	{who = "Osk Latch, Second Gardener", fig = 11, ask = "The shears go by themselves. Opinions, they've got. They've started on the antlers, and between you and me they're wrong, he was a twelve-pointer. Somebody in %s will remember.",
		steps = [["town", 0, "Ask in %s how many points the stag had", "The stag? My gran met him. Fourteen. He had fourteen, and he was vain about it."], ["bring", "wood", 5, "Two more points. Up you go. Mind the opinions."]],
		end = "Look, they've stopped. The shears. They're having a look at it. ...They're nodding. Can shears nod?", keep = "The Fourteenth Point", about = "he was right to be vain"},
	{who = "Seren, Who Keeps the Hooks", fig = 13, ask = "Every lamp that ever went out comes home here in the end. There's one place kept free, at the top. He's still out with it, on the road, doing his rounds. I won't send you after him. Only light one. So there's one less for him to do tonight.",
		steps = [["lamp", 0, "Light a dead lamp in this country", "It burns. Far off on some other road, somebody very tall stops, counts on his fingers, and walks past one."]],
		end = "One fewer. ...I put the kettle on up there, you know. Every evening. He'll be in, one of these days.", keep = "The Empty Hook", about = "polished"}]
static var got := {} # country -> [how many steps are behind you, the lamps that burned there when the step began]; END once it is all done
const END := 99
var main
var w: World
var pl: Player
var stand := -1 # whose keeper stands at the landmark near us
var spot := Vector3.ZERO
var org := Vector2.ZERO
var guise := -1 # for the film and for pictures: shown as done, whatever the book says
var t := 0.
var mark: MeshInstance3D
var glad: MultiMeshInstance3D
static func done() -> int: return got.values().filter(func(q): return q[0] == END).size()
func setup(m) -> void:
	main = m; w = m.world; pl = m.pl; var c := ConfigFile.new(); if not Letters.quiet and c.load("user://errands.cfg") == OK: got = c.get_value("e", "got", {})
	mark = MeshInstance3D.new(); var g := SphereMesh.new(); g.radius = .17; g.height = .62; g.radial_segments = 4; g.rings = 1; mark.mesh = g; var mt := StandardMaterial3D.new(); mt.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; mt.albedo_color = Color(3.4, 2.1, .7); mark.material_override = mt; mark.visible = false; mark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(mark)
func _glad(on: bool, at_ := Vector3.ZERO, wide := 40.) -> void: # lanterns let go round the landmark
	if not on: if glad: glad.queue_free(); glad = null
	if not on: return
	if glad: glad.position = at_; (glad.material_override as ShaderMaterial).set_shader_parameter("night", w.night); return
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; var b := BoxMesh.new(); b.size = Vector3(2.6, 3.4, 2.6); mm.mesh = b; mm.instance_count = 90; var r := RandomNumberGenerator.new(); r.seed = 5
	var bf := PackedFloat32Array(); for i in 90: bf.append_array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, r.randf(), r.randf(), r.randf(), r.randf()])
	mm.buffer = bf
	glad = MultiMeshInstance3D.new(); glad.multimesh = mm; var sm := ShaderMaterial.new(); sm.shader = load("res://shaders/wishes.gdshader"); glad.material_override = sm; glad.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; glad.custom_aabb = AABB(Vector3(-90, -10, -90), Vector3(180, 260, 180)); glad.position = at_; add_child(glad)
	sm.set_shader_parameter("wide", wide); sm.set_shader_parameter("night", w.night)
func save_() -> void:
	if Letters.quiet: return
	var c := ConfigFile.new(); c.set_value("e", "got", got); c.save("user://errands.cfg")
func seat(i: int) -> Array: # [x, z, y, how far its level ground goes], true positions
	for q in Finds.all: if q[0] == "mark" and int(q[1]) == i: return [q[2], q[3], q[5], q[6]]
	return []
func front(i: int) -> float: # how far before the middle of the landmark its keeper stands: outside its clearing and its own edge
	var q: Array = w.land.zones[i].mark[0]; var s := seat(i); return maxf(float(s[3]) + 1., (w.lib[q[0]].mesh as Mesh).get_aabb().end.z * float(q[1]) + 3.5) if w.lib.has(q[0]) and w.lib[q[0]].get("mesh") != null else float(s[3]) + 1.
func me() -> Vector2: var p: Vector3 = pl.cam.global_position if pl.cam_free else pl.global_position; return Vector2(p.x + w.land.org.x, p.z + w.land.org.y)
func town_of(i: int) -> Dictionary:
	var s := seat(i); var bd := INF; var out := {}
	for q in w.land.ways.towns: var l := Vector2(q.x - s[0], q.q - s[1]).length(); if l < bd: bd = l; out = q
	return out
func find_of(i: int, kind: String) -> int:
	var s := seat(i); var bd := INF; var out := -1
	for k in Finds.all.size(): var q: Array = Finds.all[k]; if q[0] == kind: var l := Vector2(q[2] - s[0], q[3] - s[1]).length(); if l < bd: bd = l; out = k
	return out
func lamps(i: int) -> int: return Fray.lit.values().filter(func(q): return q is Array and w.land.wilds != null and w.land.wilds.zone_of(q[0], q[1]) == i).size()
func step(i: int) -> Array: var n: int = got[i][0]; return ALL[i].steps[n] if n < ALL[i].steps.size() else []
func asks(i: int) -> String: # what is to be done now, in a line
	var s := step(i); if s.is_empty(): return "Go back to %s" % String(ALL[i].who).split(",")[0]
	if s[0] == "bring": return "Bring %s %d %s" % [String(ALL[i].who).split(",")[0], s[2], {wood = "logs", ore = "pieces of ore", fish = "fish"}[s[1]]]
	return s[2] % town_of(i).n if "%s" in s[2] else s[2]
func goal(i: int) -> Vector2: # and where
	var s := step(i); var c := seat(i)
	if s.size() and s[0] == "find": var q: Array = Finds.all[find_of(i, s[1])]; return Vector2(q[2], q[3])
	if s.size() and s[0] == "town": var q := town_of(i); return Vector2(q.x, q.q)
	if s.size() and s[0] == "lamp": var l := _dark(i); return l if l != Vector2.INF else Vector2(c[0], c[1])
	return Vector2(c[0], c[1])
func _dark(i: int) -> Vector2: # a dead lamp of this country that is up at the moment
	var bd := INF; var out := Vector2.INF
	for k in main.fray.camps:
		var c: Dictionary = main.fray.camps[k]; if c.lit or c.has("pit") or w.land.wilds.zone_of(c.mid.x, c.mid.y) != i: continue
		var l: float = (c.mid as Vector2).distance_to(me()); if l < bd: bd = l; out = c.mid
	return out
func nearest() -> int: # the errand in hand whose next step is closest
	var bd := INF; var out := -1
	for i: int in got: if got[i][0] != END: var l := goal(i).distance_to(me()); if l < bd: bd = l; out = i
	return out
func line() -> String: # for the corner of the screen
	if w.land == null or main.env.beyond.size() or not Play.game: return ""
	var i := nearest(); if i < 0: return ""
	var s := step(i); var a := asks(i); if s.size() and s[0] == "lamp" and _dark(i) == Vector2.INF: return a
	var g := goal(i); var l := g.distance_to(me()); if l < 60.: return a
	return "%s:  %s %s" % [a, "%.1f km" % (l * .001) if l > 950. else "%d m" % (roundi(l / 10.) * 10), Talk.bearing(Vector3(me().x, 0, me().y), g).to_lower()]
func update(d: float) -> void:
	if w.land == null or w.land.wilds == null or w.land.ways == null: return
	if mark.visible: mark.rotation.y += d * 1.6; mark.position.y = spot.y + 2.75 + .10 * sin(Time.get_ticks_msec() * .002)
	t -= d; if t > 0.: return
	t = .4; if main.env.beyond.size() or main.home.at != "": mark.visible = false; _glad(false); stand = -1; return
	_people(); var p := pl.global_position; var at := me(); if main.tour.on or not Play.game: return
	for i: int in got:
		var s := step(i) if got[i][0] != END else []; if s.is_empty(): continue
		var c := seat(i); var l := Vector2(c[0], c[1]).distance_to(at); var h: float = main.env.hour
		if s[0] == "find" and goal(i).distance_to(at) < 42. and p.y - w.height(p.x, p.z) < 30. or s[0] == "lamp" and lamps(i) > int(got[i][1]) or s[0] == "night" and l < front(i) + 60. and (h > 20.4 or h < 4.6) or s[0] == "high" and l < 320. and p.y > c[2] + float(s[1]): _did(i, s[3], Finds.title(find_of(i, s[1])) if s[0] == "find" else Finds.MARK[i][0]); break
func _did(i: int, said: String, where_: String) -> void:
	got[i] = [int(got[i][0]) + 1, lamps(i)]; save_(); Fx.sound(self, "discover", -7., 1.12); main.ui.speak(where_, said); Skills.gain("wander", 120.); main.ui.post_t = 0.
func asked(town: Dictionary) -> Array: # somebody in a town is spoken to: [] or [who, what they say]
	for i: int in got:
		var s := step(i) if got[i][0] != END else []; if s.is_empty() or s[0] != "town" or int(town_of(i).i) != int(town.i): continue
		got[i] = [int(got[i][0]) + 1, lamps(i)]; save_(); Fx.sound(self, "discover", -7., 1.12); Skills.gain("wander", 120.); main.ui.post_t = 0.; return ["Somebody who would know", s[3]]
	return []
func _people() -> void: # the keeper of the nearest landmark takes up their place
	var at := me(); var best := -1; var bd := 4000.
	for q in Finds.near(at.x, at.y, 4000.): var f: Array = Finds.all[q]; if f[0] == "mark": var l := Vector2(f[2] - at.x, f[3] - at.y).length(); if l < bd: bd = l; best = int(f[1])
	if best != stand or org != w.land.org:
		if stand >= 0 and spot != Vector3.ZERO and main.home.at == "": main.home._lodge(false); if main.people: main.people.guests(3, [], [], Vector3.ZERO)
		stand = best; org = w.land.org; spot = Vector3.ZERO; mark.visible = false; _glad(false)
	if best < 0: return
	var s := seat(best); _glad(best == guise or not Play.game or got.has(best) and got[best][0] == END, Vector3(s[0] - org.x, s[2], s[1] - org.y), s[3])
	if bd > 640. and spot != Vector3.ZERO: main.home._lodge(false); spot = Vector3.ZERO; mark.visible = false; if main.people: main.people.guests(3, [], [], Vector3.ZERO)
	if bd > 480. and spot == Vector3.ZERO: return
	var x: float = s[0] - org.x + 7.; var z: float = s[1] - org.y + front(best); var y := w.height(x, z)
	if absf(y - spot.y) > .05 or spot == Vector3.ZERO: spot = Vector3(x, y, z); _stand(best)
	mark.visible = Play.game and not Letters.quiet and bd < 400. and not main.tour.on and main.ui.root.visible and not (got.has(best) and (got[best][0] == END or step(best).size() and step(best)[0] != "bring")); mark.position = spot + Vector3.UP * 2.75
func pose(i: int, over: bool) -> void: # for pictures
	guise = i if over else -1
	var s := seat(i); org = w.land.org; var x: float = s[0] - org.x + 7.; var z: float = s[1] - org.y + front(i); spot = Vector3(x, w.height(x, z), z); mark.visible = not over; mark.position = spot + Vector3.UP * 2.75; _glad(false); _glad(over, Vector3(s[0] - org.x, s[2], s[1] - org.y), s[3]); _stand(i)
func _stand(i: int) -> void:
	if main.people == null: return
	var r := RandomNumberGenerator.new(); r.seed = i * 77 + 3; var L: Array = Towns.LOOKS[town_of(i).way]; main.home._lodge(true)
	main.people.guests(3, [], [[ALL[i].fig, spot.x, spot.z, .6, -1., 0., 1., spot.x, 1., 0., PI, spot.y, 0., 1., 0., spot.z, People.pack(L[0][r.randi() % 4]), People.pack(L[1][r.randi() % 3]), People.pack(Towns.HAIR[r.randi() % 8]), People.pack(Towns.SKIN[r.randi() % 8]), 0., spot.y, 0., 0., 0.]], Vector3(spot.x, 0, spot.z))
func seek(p: Vector3) -> String:
	return "Speak to %s" % String(ALL[stand].who).split(",")[0] if Play.game and stand >= 0 and spot != Vector3.ZERO and p.distance_to(spot) < 3. and main.ui.hush < .2 else ""
func act() -> void:
	var i := stand; if i < 0: return
	var A: Dictionary = ALL[i]; var say := func(s: String): main.ui.speak(A.who, s % town_of(i).n if "%s" in s else s, 1.32 if A.fig in [10, 13, 14, 16, 18, 20, 22, 24, 26] else .86); main.ui.post_t = 0.
	if not got.has(i): got[i] = [0, lamps(i)]; save_(); Fx.sound(self, "page", -4.); say.call(A.ask); return
	if got[i][0] == END: say.call(["You again! Look up. No, look up. That's for you.", "I tell everybody. They don't believe me. It's all right, I've got the lanterns.", "Sit down, if you like. There's nothing needs doing."][randi() % 3]); return
	var s := step(i)
	if s.size() and s[0] == "bring":
		if Trade.have(s[1]) < int(s[2]): say.call(asks(i).replace("Bring %s" % String(A.who).split(",")[0], "I could do with") + ". You have %d." % Trade.have(s[1])); return
		Trade.pay(s[1], s[2]); got[i] = [int(got[i][0]) + 1, lamps(i)]; save_(); main.trade.save_(); Fx.sound(self, "discover", -7., 1.12); say.call(s[3]); if step(i).size(): return
		await get_tree().create_timer(3.4).timeout; if stand != i or got[i][0] == END: return
		s = []
	if s.size(): say.call(asks(i) + ". No hurry."); return
	got[i] = [END, 0]; Trade.coin += 60 + 30 * A.steps.size(); save_(); main.trade.save_(); say.call(A.end); Fx.sound(self, "relit", -4., 1.15); Skills.gain("wander", 400.); var n := done()
	main.ui.announce(A.keep, A.about, 58); main.ui.look_t = 7.; for k in 4: get_tree().create_timer(k * .35).timeout.connect(func(): Fx.ring(self, spot + Vector3.UP * (.3 + k * .7), Color(3., 1.9, .8, .8), 5. + k * 5., 1.5))
	if n == ALL.size(): get_tree().create_timer(9.).timeout.connect(func(): Trade.coin += 3000; main.trade.save_(); main.ui.announce("Somebody They Know", "thirty-two countries, and there is a cup with your name on it in every one", 60))
