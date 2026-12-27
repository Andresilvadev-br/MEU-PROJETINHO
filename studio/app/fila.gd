class_name Fila
extends Node
## Fila de trabalhos: um por vez (a placa e o Blender não dividem bem), com pausa, cancelamento, registro e retomada.
## Cada trabalho é um processo separado (ferramentas/roda.py): se a janela fechar, o que já foi feito continua no disco.

signal mudou
signal terminou(t: Dictionary)

const ESPERA := "na fila"
const RODA := "rodando"
const PAUSA := "pausado"
const PRONTO := "pronto"
const ERRO := "erro"
const CANCELADO := "cancelado"

var itens: Array[Dictionary] = []
var raiz := ""
var _pos := 0
var _t := 0.0


func iniciar(r: String) -> void:
	raiz = r
	DirAccess.make_dir_recursive_absolute(raiz + "/studio/workspace/log/fila")
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(_arq())) if FileAccess.file_exists(_arq()) else null
	if j is Array:
		for t: Dictionary in j:
			if t.estado in [RODA, PAUSA]:
				t.estado = ERRO
				t.erro = "O Studio foi fechado no meio deste trabalho. Use Repetir."
			itens.append(t)


## Fechar a janela encerra o trabalho em andamento: nada fica usando a placa às escondidas.
func _exit_tree() -> void:
	var t := atual()
	if not t.is_empty():
		cancelar(t)


func _arq() -> String:
	return raiz + "/studio/workspace/fila.json"


func _salva() -> void:
	var f := FileAccess.open(_arq(), FileAccess.WRITE)
	f.store_string(JSON.stringify(itens.slice(-60), " "))
	f.close()
	mudou.emit()


## ia = usa o ambiente da IA. depois = o que a interface deve fazer quando ficar pronto.
func por(nome: String, script: String, args: PackedStringArray, ia := false, depois := {}) -> Dictionary:
	var id := "%d_%d" % [Time.get_unix_time_from_system(), itens.size()]
	var t := {"id": id, "nome": nome, "script": script, "args": Array(args), "ia": ia, "estado": ESPERA, "pct": 0.0, "etapa": "", "log": "studio/workspace/log/fila/%s.log" % id, "depois": depois, "erro": "", "ini": 0.0, "seg": 0.0, "dados": {}}
	itens.append(t)
	_salva()
	return t


func atual() -> Dictionary:
	for t in itens:
		if t.estado in [RODA, PAUSA]:
			return t
	return {}


func esperando() -> int:
	return itens.filter(func(t: Dictionary) -> bool: return t.estado == ESPERA).size()


func python(ia: bool) -> String:
	return raiz + ("/.tools/venv-ai/Scripts/python.exe" if ia else "/.tools/venv-studio/Scripts/python.exe")


func _comeca(t: Dictionary) -> void:
	var a := PackedStringArray([raiz + "/studio/ferramentas/roda.py", raiz + "/" + t.log, python(t.ia), raiz + "/studio/" + t.script])
	a.append_array(PackedStringArray(t.args))
	t.pid = OS.create_process(python(false), a)
	t.ini = Time.get_unix_time_from_system()
	t.estado = RODA if t.pid > 0 else ERRO
	if t.pid <= 0:
		t.erro = "Não consegui abrir o Python do Studio (.tools/venv-studio)."
	_pos = 0
	_salva()


func pausar(t: Dictionary) -> void:
	if not t.estado in [RODA, PAUSA]:
		return
	var p: String = raiz + "/" + t.log + ".pausa"
	if t.estado == RODA:
		FileAccess.open(p, FileAccess.WRITE).close()
		t.estado = PAUSA
	else:
		DirAccess.remove_absolute(p)
		t.estado = RODA
	_salva()


func cancelar(t: Dictionary) -> void:
	if t.estado in [RODA, PAUSA]:
		DirAccess.remove_absolute(raiz + "/" + t.log + ".pausa")
		OS.execute("taskkill", ["/T", "/F", "/PID", str(int(t.pid))])
	elif t.estado != ESPERA:
		return
	t.estado = CANCELADO
	_salva()


func repetir(t: Dictionary) -> void:
	por(t.nome, t.script, PackedStringArray(t.args), t.ia, t.depois)


func limpar() -> void:
	itens = itens.filter(func(t: Dictionary) -> bool: return t.estado in [ESPERA, RODA, PAUSA])
	_salva()


func texto_log(t: Dictionary) -> String:
	var p: String = raiz + "/" + t.log
	return FileAccess.get_file_as_string(p) if FileAccess.file_exists(p) else ""


func _process(d: float) -> void:
	_t += d
	if _t < 0.2:
		return
	_t = 0.0
	var t := atual()
	if t.is_empty():
		for q in itens:
			if q.estado == ESPERA:
				_comeca(q)
				return
		return
	if t.estado == PAUSA:
		return
	t.seg = Time.get_unix_time_from_system() - t.ini
	var p: String = raiz + "/" + t.log
	var fim := -1
	if FileAccess.file_exists(p):
		var f := FileAccess.open(p, FileAccess.READ)
		if f and f.get_length() > _pos:
			f.seek(_pos)
			var bruto := f.get_buffer(f.get_length() - _pos)
			var ult := bruto.rfind(10)              # só linhas completas
			if ult >= 0:
				_pos += ult + 1
				for l in bruto.slice(0, ult).get_string_from_utf8().split("\n"):
					if not l.begins_with("{"):
						continue
					var j: Variant = JSON.parse_string(l)
					if not j is Dictionary:
						continue
					if j.has("fim"):
						fim = int(j.codigo)
					elif j.has("etapa"):
						t.etapa = j.etapa
						t.pct = float(j.get("pct", t.pct))
						if j.etapa == "erro":
							t.erro = j.get("erro", "")
						elif j.etapa == "pronto":
							t.dados = j
	if fim < 0 and not OS.is_process_running(int(t.pid)):
		fim = 1
		if t.erro == "":
			t.erro = "O programa fechou sem terminar. Veja o registro."
	if fim >= 0:
		t.estado = PRONTO if fim == 0 else ERRO
		if fim == 0:
			t.pct = 1.0
		elif t.erro == "":
			t.erro = "Terminou com o código %d. Veja o registro." % fim
		_salva()
		terminou.emit(t)
	mudou.emit()
