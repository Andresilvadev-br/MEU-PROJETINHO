class_name Atualizador
extends Node
## Atualização dentro do jogo. Lê atualizacao.json na versão mais nova publicada no GitHub, baixa só os trechos que mudaram,
## confere tudo por SHA-256 e reabre o jogo já atualizado. A garagem fica em user:// e nunca é tocada.
## Arquivos em uso não podem ser trocados no Windows: a versão nova abre completa de uma pasta provisória, espera a antiga fechar e se
## instala no lugar dela.

signal mudou
enum {PARADO, PROCURANDO, DISPONIVEL, BAIXANDO, REABRINDO, ERRO}

const REPO := "https://github.com/Andresilvadev-br/MEU-PROJETINHO/releases"
const PASTA := "user://atualizacao"
const PCK := "MeuProjetinho.pck"
const MAPA := "MeuProjetinho.mapa"
const BLOCO := 16 << 20
var estado := PARADO
var info := {}
var erro := ""
var pct := 0.0
var baixar_mb := 0.0
var fonte := ""
var dir := ""
var acabou_de_atualizar := false
var trocou := false
var _feito := 0.0
var _req: HTTPRequest
var _planos := []


static func versao() -> String:
	return str(ProjectSettings.get_setting("application/config/version"))


static func mais_nova(a: String, b: String) -> bool:
	var x := a.split(".")
	var y := b.split(".")
	for i in 3:
		var p := int(x[i]) if i < x.size() else 0
		var q := int(y[i]) if i < y.size() else 0
		if p != q:
			return p > q
	return false


func _ready() -> void:
	dir = OS.get_executable_path().get_base_dir()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--fonte-atualizacao=http://127.0.0.1:"):       # só para teste neste computador
			fonte = a.trim_prefix("--fonte-atualizacao=")
	if not OS.has_feature("template") or not FileAccess.file_exists(dir + "/" + PCK):
		return
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--trocar="):
			dir = a.trim_prefix("--trocar=")
			_troca()
			return
	_limpa()
	if App.settings.updates and (fonte != "" or not Array(OS.get_cmdline_user_args()).any(func(a: String) -> bool: return a.begins_with("--roteiro="))):
		procurar()


func _poe(e: int, msg := "") -> void:
	estado = e
	erro = msg
	mudou.emit()


func _limpa() -> void:
	if DirAccess.dir_exists_absolute(PASTA):
		for f in DirAccess.get_files_at(PASTA):
			DirAccess.remove_absolute(ProjectSettings.globalize_path(PASTA + "/" + f))
	_limpa_dir()


# ---------- rede
func _pede(url: String, cab := PackedStringArray()) -> Array:
	_req = HTTPRequest.new()
	_req.use_threads = true
	_req.download_chunk_size = 1 << 18
	_req.timeout = 0.0 if not cab.is_empty() else 15.0
	add_child(_req)
	var r: Array = [HTTPRequest.RESULT_CANT_CONNECT, 0, [], PackedByteArray()]
	if _req.request(url, cab) == OK:
		r = await _req.request_completed
	_req.queue_free()
	_req = null
	return r


func procurar() -> void:
	if estado in [PROCURANDO, BAIXANDO, REABRINDO]:
		return
	_poe(PROCURANDO)
	var r: Array = await _pede((fonte if fonte != "" else REPO + "/latest/download") + "/atualizacao.json")
	if r[0] != HTTPRequest.RESULT_SUCCESS or r[1] != 200:
		_poe(ERRO, "Não consegui procurar atualizações. Confira a internet; o jogo funciona normalmente sem ela.")
		return
	var j: Variant = JSON.parse_string((r[3] as PackedByteArray).get_string_from_utf8())
	if not j is Dictionary or not j.has("versao") or not j.has("arquivos"):
		_poe(ERRO, "A página de atualização respondeu algo que não entendi.")
		return
	info = j
	if not mais_nova(info.versao, versao()):
		_poe(PARADO)
		return
	await _tarefa(_planeja)
	_poe(DISPONIVEL)


func _tarefa(f: Callable) -> Variant:
	var saida := []
	var id := WorkerThreadPool.add_task(func() -> void: saida.append(f.call()))
	while not WorkerThreadPool.is_task_completed(id):
		await get_tree().process_frame
	WorkerThreadPool.wait_for_task_completion(id)
	return saida[0]


static func sha(p: String) -> String:
	var f := FileAccess.open(p, FileAccess.READ)
	if f == null:
		return ""
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA256)
	while f.get_position() < f.get_length():
		h.update(f.get_buffer(mini(BLOCO, f.get_length() - f.get_position())))
	return h.finish().hex_encode()


## Compara o que está instalado com a versão nova e separa o que precisa vir da internet.
func _planeja() -> bool:
	_planos = []
	var falta := 0
	for a: Dictionary in info.arquivos:
		var nome := str(a.nome).get_file()
		var p := dir + "/" + nome
		if FileAccess.file_exists(p) and FileAccess.get_size(p) == int(a.tamanho) and sha(p) == a.sha256:
			continue
		var plano := {"nome": nome, "tamanho": int(a.tamanho), "sha256": a.sha256, "partes": []}      # partes: [de onde (-1 = internet), posição, tamanho]
		var tenho := {}
		if a.has("mapa") and FileAccess.file_exists(dir + "/" + MAPA):
			var m: Variant = JSON.parse_string(FileAccess.get_file_as_string(dir + "/" + MAPA))
			var o := 0
			if m is Array:
				for s: Array in m:
					tenho[s[1]] = o
					o += int(s[0])
				if o != FileAccess.get_size(p):
					tenho = {}
		var pos := 0
		for s: Array in a.get("mapa", [[a.tamanho, ""]]):
			var de: int = tenho.get(s[1], -1)
			var ult: Array = plano.partes[-1] if plano.partes.size() else []
			if ult.size() and ((de == -1 and ult[0] == -1) or (de >= 0 and ult[0] >= 0 and ult[0] + ult[2] == de)):
				ult[2] += int(s[0])
			else:
				plano.partes.append([de, pos, int(s[0])])
			pos += int(s[0])
			if de == -1:
				falta += int(s[0])
		_planos.append(plano)
	baixar_mb = falta / 1048576.0
	return true


func _process(_d: float) -> void:
	if estado == BAIXANDO:
		var agora := float(_req.get_downloaded_bytes()) / 1048576.0 if _req else 0.0
		pct = clampf((_feito + agora) / maxf(baixar_mb, 0.001), 0.0, 1.0)


func atualizar() -> void:
	if estado != DISPONIVEL:
		return
	# pasta protegida: descobrir antes de baixar
	var t := FileAccess.open(dir + "/teste.antigo", FileAccess.WRITE)
	if t == null:
		_poe(ERRO, "O Windows não deixa gravar nesta pasta. Mova a pasta do jogo para Documentos ou para a Área de Trabalho e abra de novo.")
		return
	t.close()
	DirAccess.remove_absolute(dir + "/teste.antigo")
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(PASTA))
	_feito = 0.0
	pct = 0.0
	_poe(BAIXANDO)
	for p: Dictionary in _planos:
		var e: String = await _monta(p)
		if e != "":
			_poe(ERRO, e)
			return
	_poe(REABRINDO)
	_aplica()


func _monta(p: Dictionary) -> String:
	var url: String = (fonte if fonte != "" else REPO + "/download/v" + info.versao) + "/" + p.nome
	var out := FileAccess.open(PASTA + "/" + p.nome, FileAccess.WRITE)
	if out == null:
		return "Não há espaço ou permissão para guardar a atualização."
	for q: Array in p.partes:
		if q[0] >= 0:
			var ok: bool = await _tarefa(func() -> bool:
				var f := FileAccess.open(dir + "/" + p.nome, FileAccess.READ)
				f.seek(q[0])
				var n: int = q[2]
				while n > 0:
					var b := f.get_buffer(mini(BLOCO, n))
					if b.is_empty() or not out.store_buffer(b):
						return false
					n -= b.size()
				return true)
			if not ok:
				return "O disco recusou a gravação. Veja se há espaço livre."
			continue
		var i: int = q[1]
		var fim: int = q[1] + q[2]
		while i < fim:
			var n := mini(BLOCO, fim - i)
			var b := PackedByteArray()
			for tenta in 4:
				var r: Array = await _pede(url, PackedStringArray(["Range: bytes=%d-%d" % [i, i + n - 1]]))
				if r[0] == HTTPRequest.RESULT_SUCCESS and (r[1] == 206 or (r[1] == 200 and r[3].size() == n)) and r[3].size() == n:
					b = r[3]
					break
				await get_tree().create_timer(1.0 + tenta * 2.0).timeout
			if b.is_empty():
				return "A internet caiu durante o download. Nada foi alterado; tente de novo."
			if not out.store_buffer(b):
				return "O disco recusou a gravação. Veja se há espaço livre."
			_feito += n / 1048576.0
			i += n
	out.close()
	if await _tarefa(func() -> String: return sha(PASTA + "/" + p.nome)) != p.sha256:
		return "O arquivo baixado veio diferente do publicado e foi descartado. Nada foi alterado; tente de novo."
	return ""


## A pasta provisória recebe o jogo completo: o que veio da internet e uma cópia do que não mudou.
func _aplica() -> void:
	App.save_state()
	var pasta := ProjectSettings.globalize_path(PASTA)
	var novos := _planos.map(func(p: Dictionary) -> String: return p.nome)
	var ok: bool = await _tarefa(func() -> bool:
		for a: Dictionary in info.arquivos:
			var n := str(a.nome).get_file()
			if not n in novos and DirAccess.copy_absolute(dir + "/" + n, pasta + "/" + n) != OK:
				return false
			if a.has("mapa"):
				var m := FileAccess.open(PASTA + "/" + MAPA, FileAccess.WRITE)
				if m == null or not m.store_string(JSON.stringify(a.mapa)):
					return false
		return true)
	if not ok:
		_poe(ERRO, "Não consegui preparar a versão nova. Veja se há espaço livre no disco. Nada foi alterado.")
		return
	var args := PackedStringArray(["--", "--trocar=" + dir])
	for x in OS.get_cmdline_user_args():                             # o teste automático continua na versão nova
		if x.begins_with("--roteiro="):
			args.append(x)
	if OS.create_process(pasta + "/" + OS.get_executable_path().get_file(), args) <= 0:
		_poe(ERRO, "Não consegui reabrir o jogo. Nada foi alterado.")
		return
	get_tree().quit()


## Já na versão nova, aberta da pasta provisória: copia tudo ao lado dos arquivos antigos e só então troca, de uma vez.
func _troca() -> void:
	acabou_de_atualizar = true
	var pasta := OS.get_executable_path().get_base_dir()
	var ok: bool = await _tarefa(func() -> bool:
		var l := Array(DirAccess.get_files_at(pasta)).filter(func(n: String) -> bool: return not n.ends_with(".log"))
		for n: String in l:
			if DirAccess.copy_absolute(pasta + "/" + n, dir + "/" + n + ".novo") != OK or FileAccess.get_size(dir + "/" + n + ".novo") != FileAccess.get_size(pasta + "/" + n):
				return false
		for i in 60:                                                     # a versão antiga pode levar alguns segundos para fechar
			var feitos := []
			for n: String in l:
				var d: String = dir + "/" + n
				if FileAccess.file_exists(d) and DirAccess.rename_absolute(d, d + ".antigo") != OK:
					break
				if DirAccess.rename_absolute(d + ".novo", d) != OK:
					if FileAccess.file_exists(d + ".antigo"):
						DirAccess.rename_absolute(d + ".antigo", d)
					break
				feitos.append(d)
			if feitos.size() == l.size():
				return true
			for d: String in feitos:                                       # volta tudo como estava e tenta de novo
				DirAccess.rename_absolute(d, d + ".novo")
				if FileAccess.file_exists(d + ".antigo"):
					DirAccess.rename_absolute(d + ".antigo", d)
			OS.delay_msec(500)
		return false)
	_limpa_dir()
	trocou = ok
	if not ok:
		info = {"versao": versao()}
		_poe(ERRO, "A versão nova está aberta, mas não consegui guardá-la na pasta do jogo. Feche o jogo, confira se há espaço livre e atualize de novo.")


func _limpa_dir() -> void:
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".antigo") or f.ends_with(".novo"):
			DirAccess.remove_absolute(dir + "/" + f)
