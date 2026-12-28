class_name Entorno
extends Node3D
## A luz e o reflexo do lugar onde o carro está. Duas sondas se revezam: uma vale enquanto a outra fotografa o ponto novo, uma face por quadro,
## e a troca é gradual. Só o carro recebe; rua e casas continuam com o céu e o mapa de luz. Serve a qualquer veículo, sem configurar nada.

const MEIO := 60.0                  ## meia caixa da sonda: o carro fica sempre no miolo
const FACES := 8                    ## quadros até a foto ficar pronta: seis faces e uma folga
const ALCANCE := [0.0, 90.0, 160.0, 260.0]
const PASSO := [9.0, 5.0, 3.0, 2.0]          ## anda isto e fotografa de novo
var ativo := true
var trocas := 0
var _s: Array[ReflectionProbe] = []
var _vale := 0
var _fase := -1                     ## -1 parado, 0..FACES fotografando, depois a passagem
var _peso := 0.0
var _onde := Vector3(1e9, 0, 0)
var _idade := 0.0
var _nivel := 2


func _ready() -> void:
	for i in 2:
		var p := ReflectionProbe.new()
		p.size = Vector3.ONE * MEIO * 2.0
		p.update_mode = ReflectionProbe.UPDATE_ONCE
		p.cull_mask = 1
		p.reflection_mask = VehicleView.CAMADA_LUZ
		p.enable_shadows = false
		p.mesh_lod_threshold = 4.0
		p.ambient_mode = ReflectionProbe.AMBIENT_ENVIRONMENT
		p.position = Vector3(0, -5000, 0)
		add_child(p); _s.append(p)
		_pesa(i, 0.0)


func qualidade(i: int) -> void:
	_nivel = i
	ativo = i > 0
	for p in _s:
		p.visible = ativo
		p.max_distance = maxf(ALCANCE[i], 10.0)


## O peso sai da distância até a borda da caixa: a engine não tem um controle direto.
func _pesa(i: int, w: float) -> void:
	_s[i].blend_distance = (MEIO - 3.0) / maxf(w, 0.0005)


func recomeca() -> void:
	_onde = Vector3(1e9, 0, 0)


func atualiza(dt: float, p: Vector3, vel: Vector3, muda: bool) -> void:
	if not ativo:
		return
	_idade += dt
	var nova := 1 - _vale
	if _fase < 0:
		if p.distance_to(_onde) < PASSO[_nivel] and _idade < (0.5 if muda else 4.0):
			return
		_onde = p; _idade = 0.0; _fase = 0; trocas += 1
		_s[nova].position = p + Vector3(0, 0.95, 0) + vel * 0.12          # adianta um pouco: a foto demora alguns quadros
		return
	_fase += 1
	if _fase <= FACES:
		return
	# primeiro a nova aparece, depois a antiga sai: suave seja qual for a que a engine soma primeiro
	_peso += dt / 0.11
	_pesa(nova, clampf(_peso, 0.0, 1.0))
	_pesa(_vale, clampf(2.0 - _peso, 0.0, 1.0))
	if _peso >= 2.0:
		_peso = 0.0; _fase = -1; _vale = nova


## O mundo andou para trás (origem flutuante): as fotos vão junto e continuam valendo, porque o lugar é o mesmo.
func desloca(d: Vector3) -> void:
	for p in _s:
		p.position += d
	_onde += d
