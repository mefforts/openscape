class_name Ornament extends Control
## Small line ornaments for the interface: hairline rules with a lozenge, corner brackets, and the hotbar's icons. All drawn, no images.
const GOLD := Color(.86, .72, .46)
var kind := "rule"
var alpha := 1.
var key := ""

static func rule(w: float, h := 14.) -> Ornament: var o := Ornament.new(); o.custom_minimum_size = Vector2(w, h); o.size_flags_horizontal = Control.SIZE_SHRINK_CENTER; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; return o
static func frame() -> Ornament: var o := Ornament.new(); o.kind = "frame"; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; return o
static func icon(k: String) -> Ornament: var o := Ornament.new(); o.kind = "icon"; o.key = k; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; return o

func _notification(w: int) -> void: if w == NOTIFICATION_RESIZED: queue_redraw()

func _fade(a: Vector2, b: Vector2, wd := 1.) -> void: # brightest in the middle, gone at the ends
	var m := (a + b) * .5; var c := Color(GOLD, alpha); var z := Color(GOLD, 0.); draw_polyline_colors([a, m, b], [z, c, z], wd, true)
func _dia(c: Vector2, r: float, col := GOLD) -> void: draw_colored_polygon([c + Vector2(0, -r), c + Vector2(r, 0), c + Vector2(0, r), c + Vector2(-r, 0)], Color(col, alpha))

func _draw() -> void:
	var s := size
	match kind:
		"rule":
			var y := s.y * .5; var m := s.x * .5; _fade(Vector2(0, y), Vector2(s.x, y), 1.2); _dia(Vector2(m, y), 4.5); _dia(Vector2(m - 13, y), 2.); _dia(Vector2(m + 13, y), 2.)
		"frame":
			var c := Color(GOLD, .55 * alpha); var i := 5.; draw_rect(Rect2(Vector2(i, i), s - Vector2(i, i) * 2.), Color(GOLD, .20 * alpha), false, 1.)
			for q in [[0, 0, 1, 1], [1, 0, -1, 1], [0, 1, 1, -1], [1, 1, -1, -1]]: # corners cut back on themselves
				var p := Vector2(q[0] * s.x, q[1] * s.y); var u := Vector2(q[2], 0); var v := Vector2(0, q[3]); draw_polyline([p + u * 34, p, p + v * 34], c, 1.5, true); draw_polyline([p + u * 22 + v * i, p + u * 12 + v * 12, p + v * 22 + u * i], c, 1., true); _dia(p + (u + v) * 5., 2.5)
		"icon": _icon(s)

func _icon(s: Vector2) -> void:
	var k := minf(s.x, s.y) / 24.; draw_set_transform((s - Vector2(24, 24) * k) * .5, 0., Vector2(k, k)); var c := Color(GOLD.lightened(.25), alpha); var d := Color(GOLD.darkened(.35), alpha)
	match key:
		"axe": draw_line(Vector2(6, 21.5), Vector2(15.5, 5), d, 1.8, true); draw_colored_polygon([Vector2(12.6, 6.2), Vector2(14.8, 2.4), Vector2(18.5, 2.6), Vector2(22, 6.5), Vector2(21.6, 12.6), Vector2(18.4, 9.6), Vector2(15.2, 9.4)], c)
		"pick": draw_line(Vector2(12, 22), Vector2(12, 5), d, 1.8, true); draw_colored_polygon([Vector2(2, 11.5), Vector2(6, 6), Vector2(12, 3.6), Vector2(18, 6), Vector2(22, 11.5), Vector2(17, 8.4), Vector2(12, 7), Vector2(7, 8.4)], c)
		"rod": draw_line(Vector2(3, 22), Vector2(19.5, 3), c, 1.6, true); draw_line(Vector2(19.5, 3), Vector2(19.5, 14), d, .8, true); draw_arc(Vector2(17.7, 14.5), 1.8, 0, PI * 1.1, 10, c, 1.2, true); draw_circle(Vector2(7.6, 16.6), 1.9, d)
		"blade": draw_colored_polygon([Vector2(20.5, 2.5), Vector2(20.8, 5.6), Vector2(9.6, 17.0), Vector2(7.2, 14.6), Vector2(17.6, 3.0)], c); draw_line(Vector2(4.6, 12.6), Vector2(11.6, 19.6), d, 2., true); draw_line(Vector2(7.4, 16.8), Vector2(3.6, 20.6), d, 1.8, true); draw_circle(Vector2(3.4, 20.8), 1.5, c)
		"Skyhop Boots": draw_colored_polygon([Vector2(9, 5), Vector2(15, 5), Vector2(14.6, 13), Vector2(20.5, 16), Vector2(21, 19), Vector2(8.5, 19)], c); draw_line(Vector2(8, 20.6), Vector2(21.4, 20.6), d, 1.4, true); for i in 3: draw_line(Vector2(8, 7.5 + i * 3.4), Vector2(1.8 + i * 1.3, 4.5 + i * 3.6), c, 1.5, true)
		"Featherfall Mantle":
			var p: PackedVector2Array = []; for i in 11: var t := i / 10.; p.append(Vector2(19, 2.5).lerp(Vector2(7, 18), t) + Vector2(-.79, -.61) * sin(t * PI) * 4.6)
			for i in 11: var t := 1. - i / 10.; p.append(Vector2(19, 2.5).lerp(Vector2(7, 18), t) + Vector2(.79, .61) * sin(t * PI) * 3.6 + Vector2(.01, .01))
			draw_colored_polygon(p, c); draw_line(Vector2(18, 4), Vector2(3.5, 22.2), d, 1.1, true); draw_line(Vector2(12.4, 11.2), Vector2(14.8, 13.4), Color(0, 0, 0, .5 * alpha), 1., true)
		"Blink Stone": for q in [[15.5, 12., 7., 0], [7.6, 12., 4.2, 1], [2.8, 12., 2.2, 1]]: var o := Vector2(q[0], q[1]); draw_colored_polygon([o + Vector2(0, -q[2] * 1.25), o + Vector2(q[2] * .8, 0), o + Vector2(0, q[2] * 1.25), o + Vector2(-q[2] * .8, 0)], c if q[3] == 0 else Color(d, (.9 if q[2] > 3. else .6) * alpha))
		"horse": draw_arc(Vector2(12, 10.5), 7.4, PI * .82, PI * 2.18, 26, c, 3.6, true); draw_line(Vector2(5.9, 14.6), Vector2(7.6, 20.4), c, 3.4, true); draw_line(Vector2(18.1, 14.6), Vector2(16.4, 20.4), c, 3.4, true); for a in [3.0, 3.75, 4.71, 5.67, 6.42]: draw_circle(Vector2(12, 10.5) + Vector2(cos(a), sin(a)) * 7.4, .7, Color(0, 0, 0, .8 * alpha))
		"griffin": for i in 5: var a := Vector2(4.5 + i * .5, 18.5 - i * 1.); var b := Vector2(22 - i * 2.1, 3.2 + i * 3.7); var n := (b - a).orthogonal().normalized(); draw_colored_polygon([a, a.lerp(b, .55) - n * 1.6, b, a.lerp(b, .6) + n * 1.2], c.lerp(d, i * .2))
	draw_set_transform(Vector2.ZERO)
