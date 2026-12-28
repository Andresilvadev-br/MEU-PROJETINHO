extends SceneTree
## Grava pneus, freio, suspensão, vento e chuva em cada situação.
const SR := 48000
func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://tests/out/som")
	var casos := {"asfalto_40": [0, {"vel": 11.0}], "asfalto_110": [0, {"vel": 30.5}], "gasto_60": [0, {"vel": 17.0, "aspero": 1.0}], "molhado_80": [0, {"vel": 22.0, "agua": 1.0}], "paralelepipedo_30": [0, {"vel": 8.5, "liso": .35, "bloco": 1.0, "aspero": .5}], "terra_40": [0, {"vel": 11.0, "liso": .1, "terra": .6, "cascalho": .7}], "areia_30": [0, {"vel": 8.0, "liso": 0.0, "terra": 1.0, "cascalho": .25}], "canta_curva": [0, {"vel": 18.0, "lado": .75, "carga": 1.3}], "canta_leve": [0, {"vel": 18.0, "lado": .35, "carga": 1.2}], "freada_travada": [0, {"vel": 20.0, "desliza": .9, "carga": 1.3, "freio": 1.0}], "freada_molhada": [0, {"vel": 20.0, "desliza": .9, "carga": 1.1, "agua": 1.0}], "freada_abs": [0, {"vel": 20.0, "desliza": .25, "carga": 1.3, "abs": 1.0, "freio": 1.0}], "freio_parando": [0, {"vel": .8, "freio": .5}], "buraco": [0, {"vel": 11.0, "bate": 1.0}], "rolo_100": [0, {"vel": 27.0, "rolo": 1.0}],
		"vento_60_dentro": [1, {"vel": 17.0, "dentro": 1.0}], "vento_120_dentro": [1, {"vel": 33.0, "dentro": 1.0}], "vento_120_janela": [1, {"vel": 33.0, "dentro": 1.0, "janela": 1.0}], "vento_120_fora": [1, {"vel": 33.0}], "chuva_dentro": [1, {"dentro": 1.0, "chuva": 1.0}], "chuva_fora": [1, {"chuva": 1.0}], "asfalto_110_dentro": [0, {"vel": 30.5, "dentro": 1.0}]}
	for c in casos:
		var st: AudioStream = ClassDB.instantiate("ProjetinhoRodagem"); st.set("tipo", casos[c][0]); st.call("parametros", {"vel": casos[c][1].get("vel", 0.0)}); st.call("grava", SR / 4); st.call("parametros", casos[c][1]); var t0 := Time.get_ticks_usec(); var a: PackedFloat32Array = st.call("grava", SR * 3); var us := Time.get_ticks_usec() - t0
		var w := AudioStreamWAV.new(); w.format = AudioStreamWAV.FORMAT_16_BITS; w.mix_rate = SR; var b := PackedByteArray(); b.resize(a.size() * 2)
		for i in a.size(): b.encode_s16(i * 2, int(clampf(a[i], -1, 1) * 32700))
		w.data = b; w.save_to_wav("res://tests/out/som/rod_%s.wav" % c); print("%s %.1f%%" % [c, us / 3.0e4])
	quit()
