class_name Relogio
extends Control
## Mostrador de quem dirige: rotação em arco, velocidade no meio, marcha embaixo, combustível e temperatura nas pontas.

const A0 := 2.42              ## começo e tamanho do arco, em radianos
const ARCO := 4.58
var rpm := 0.0
var corte := 7000.0
var faixa := 6200.0
var vel := "0"
var marcha := "P"
var tanque := 1.0
var agua := 25.0
var modo := ""


func _init() -> void:
	custom_minimum_size = Vector2(312, 312); mouse_filter = MOUSE_FILTER_IGNORE


func _draw() -> void:
	var c := size * 0.5; var r := size.x * 0.5 - 16.0
	var f := Style.font(); var fb := Style.font(700); var fm := Style.font(600)
	draw_circle(c, r + 13.0, Color(.035, .045, .055, .74), true, -1.0, true)
	var topo := ceilf((corte + 200.0) / 1000.0) * 1000.0
	var ang := func(x: float) -> float: return A0 + ARCO * clampf(x / topo, 0.0, 1.0)
	draw_arc(c, r, A0, ang.call(faixa), 72, Color("ffffff1e"), 9.0, true)
	draw_arc(c, r, ang.call(faixa), A0 + ARCO, 20, Color(Style.RED, 0.45), 9.0, true)
	var cor := Style.RED if rpm >= faixa else Style.YELLOW if rpm >= faixa - 900.0 else Style.GREEN
	if rpm > 30.0:
		var a: float = ang.call(rpm)
		draw_arc(c, r, A0, a, 72, cor, 9.0, true)
		draw_line(c + Vector2.from_angle(a) * (r - 14.0), c + Vector2.from_angle(a) * (r + 7.0), Color.WHITE, 3.0, true)
	for i in int(topo / 1000.0) + 1:
		var a: float = ang.call(i * 1000.0); var d := Vector2.from_angle(a)
		draw_line(c + d * (r - 9.0), c + d * (r - 17.0), Color("ffffff80"), 2.0, true)
		if i > 0 and i < int(topo / 1000.0): draw_string(fm, c + d * (r - 32.0) + Vector2(-15, 6), str(i), HORIZONTAL_ALIGNMENT_CENTER, 30, 16, Style.RED if i * 1000.0 >= faixa else Style.DIM)
	draw_string(fb, c + Vector2(-110, 18), vel, HORIZONTAL_ALIGNMENT_CENTER, 220, 86, Color.WHITE)
	draw_string(f, c + Vector2(-60, 42), "km/h", HORIZONTAL_ALIGNMENT_CENTER, 120, 17, Style.DIM)
	draw_string(fb, c + Vector2(-60, 98), marcha, HORIZONTAL_ALIGNMENT_CENTER, 120, 46, Style.YELLOW)
	draw_string(f, c + Vector2(-60, -72), modo, HORIZONTAL_ALIGNMENT_CENTER, 120, 15, Style.DIM)
	# combustível à esquerda e água à direita da marcha
	for q in [[-1.0, tanque, Style.RED if tanque < 0.1 else Color("d5dcde"), "tanque"], [1.0, clampf((agua - 40.0) / 80.0, 0.0, 1.0), Style.RED if agua > 112.0 else Style.BLUE if agua < 60.0 else Color("d5dcde"), ""]]:
		var x: float = c.x + q[0] * 66.0; var y := c.y + 70.0
		draw_rect(Rect2(x - 22, y + 16, 44, 4), Color("ffffff22")); draw_rect(Rect2(x - 22, y + 16, 44.0 * q[1], 4), q[2])
		if q[3] != "": draw_texture_rect(Style.icone("tanque", 20), Rect2(x - 10, y - 8, 20, 20), false, q[2])
		else: draw_string(fm, Vector2(x - 30, y + 9), "%d°" % roundi(agua), HORIZONTAL_ALIGNMENT_CENTER, 62, 16, q[2])
