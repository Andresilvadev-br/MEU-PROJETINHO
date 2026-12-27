#include "midia.h"
#include "synth.h"
#include <godot_cpp/classes/audio_frame.hpp>
#include <godot_cpp/classes/audio_server.hpp>
#include <godot_cpp/classes/audio_stream.hpp>
#include <godot_cpp/classes/audio_stream_playback.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/godot.hpp>
#include <memory>

using namespace godot;
using projetinho::Shared;
using projetinho::Synth;

class ProjetinhoEnginePlayback : public AudioStreamPlayback {
	GDCLASS(ProjetinhoEnginePlayback, AudioStreamPlayback)
protected:
	static void _bind_methods() {}
public:
	std::shared_ptr<Shared> q; Synth syn; bool on = false; std::vector<float> buf;
	void init(std::shared_ptr<Shared> p, float rate) { q = p; syn.prepare(rate); buf.resize(8192); }
	void _start(double) override { on = true; }
	void _stop() override { on = false; }
	bool _is_playing() const override { return on; }
	int32_t _get_loop_count() const override { return 0; }
	double _get_playback_position() const override { return 0; }
	void _seek(double) override {}
	int32_t _mix(AudioFrame *out, float, int32_t frames) override {
		int done = 0;
		while (done < frames) { int n = std::min<int>(frames - done, int(buf.size())); if (on && q) syn.render(*q, buf.data(), n); else std::fill_n(buf.data(), n, 0.f); for (int i = 0; i < n; i++) out[done + i].left = out[done + i].right = buf[i]; done += n; }
		return frames;
	}
};

class ProjetinhoEngineStream : public AudioStream {
	GDCLASS(ProjetinhoEngineStream, AudioStream)
	std::shared_ptr<Shared> q = std::make_shared<Shared>();
protected:
	static void _bind_methods() {
		ClassDB::bind_method(D_METHOD("set_param", "name", "value"), &ProjetinhoEngineStream::set_param);
		ClassDB::bind_method(D_METHOD("get_param", "name"), &ProjetinhoEngineStream::get_param);
		ClassDB::bind_method(D_METHOD("set_params", "values"), &ProjetinhoEngineStream::set_params);
		ClassDB::bind_method(D_METHOD("set_firing", "cycle_fractions"), &ProjetinhoEngineStream::set_firing);
		ClassDB::bind_method(D_METHOD("set_kind", "kind"), &ProjetinhoEngineStream::set_kind);
		ClassDB::bind_method(D_METHOD("get_kind"), &ProjetinhoEngineStream::get_kind);
		ClassDB::bind_method(D_METHOD("render_offline", "frames", "mix_rate"), &ProjetinhoEngineStream::render_offline);
		ADD_PROPERTY(PropertyInfo(Variant::INT, "kind"), "set_kind", "get_kind");
	}
	static int find(const String &n) { for (int i = 0; i < projetinho::P_COUNT; i++) if (n == projetinho::PARAM_NAMES[i]) return i; return -1; }
	std::unique_ptr<Synth> off; float off_rate = 0;
public:
	bool set_param(const String &n, float v) { int i = find(n); if (i < 0) { ERR_PRINT("Projetinho Sound: parâmetro desconhecido: " + n); return false; } q->v[i].store(v); return true; }
	float get_param(const String &n) const { int i = find(n); return i < 0 ? 0.f : q->v[i].load(); }
	void set_params(const Dictionary &d) { Array k = d.keys(); for (int i = 0; i < k.size(); i++) set_param(k[i], d[k[i]]); }
	void set_firing(const PackedFloat32Array &f) { for (int i = 0; i < f.size() && i < 8; i++) q->offs[i].store(f[i]); q->v[projetinho::P_CYLINDERS].store(float(f.size())); }
	void set_kind(int k) { q->kind.store(k); }
	int get_kind() const { return q->kind.load(); }
	// usado pelos testes: gera áudio sem placa de som, mantendo o estado entre chamadas
	PackedFloat32Array render_offline(int frames, float rate) { if (!off || off_rate != rate) { off = std::make_unique<Synth>(); off->prepare(rate); off_rate = rate; } PackedFloat32Array a; a.resize(frames); off->render(*q, a.ptrw(), frames); return a; }
	Ref<AudioStreamPlayback> _instantiate_playback() const override { Ref<ProjetinhoEnginePlayback> p; p.instantiate(); p->init(q, AudioServer::get_singleton()->get_mix_rate()); return p; }
	double _get_length() const override { return 0; }
	bool _is_monophonic() const override { return false; }
	String _get_stream_name() const override { return "Projetinho Sound"; }
};

// O que toca nos outros programas do notebook, para a central do carro mostrar e comandar.
class ProjetinhoMidia : public RefCounted {
	GDCLASS(ProjetinhoMidia, RefCounted)
protected:
	static void _bind_methods() {
		ClassDB::bind_method(D_METHOD("liga"), &ProjetinhoMidia::liga);
		ClassDB::bind_method(D_METHOD("desliga"), &ProjetinhoMidia::desliga);
		ClassDB::bind_method(D_METHOD("estado"), &ProjetinhoMidia::estado);
		ClassDB::bind_method(D_METHOD("capa"), &ProjetinhoMidia::capa);
		ClassDB::bind_method(D_METHOD("manda", "ordem", "valor"), &ProjetinhoMidia::manda, DEFVAL(0.0));
	}
public:
	void liga() { midia::liga(); }
	void desliga() { midia::desliga(); }
	Dictionary estado() const {
		midia::Estado e = midia::estado(); Dictionary d;
		d["disponivel"] = e.disponivel; d["tem"] = e.tem; d["tocando"] = e.tocando; d["proxima"] = e.pode_proxima; d["anterior"] = e.pode_anterior; d["ir"] = e.pode_ir;
		d["titulo"] = String(e.titulo.c_str()); d["artista"] = String(e.artista.c_str()); d["app"] = String(e.app.c_str()); d["pos"] = e.pos; d["dur"] = e.dur; d["capa"] = int64_t(e.capa); return d;
	}
	PackedByteArray capa() const { std::vector<uint8_t> v = midia::capa(); PackedByteArray a; a.resize(int64_t(v.size())); if (!v.empty()) std::copy(v.begin(), v.end(), a.ptrw()); return a; }
	void manda(int o, double v) { if (o >= midia::ALTERNA && o <= midia::VAI_PARA) midia::manda(midia::Ordem(o), v); }
};

static void init_mod(ModuleInitializationLevel l) { if (l == MODULE_INITIALIZATION_LEVEL_SCENE) { GDREGISTER_CLASS(ProjetinhoEnginePlayback); GDREGISTER_CLASS(ProjetinhoEngineStream); GDREGISTER_CLASS(ProjetinhoMidia); } }
static void end_mod(ModuleInitializationLevel l) { if (l == MODULE_INITIALIZATION_LEVEL_SCENE) midia::desliga(); }
extern "C" GDExtensionBool GDE_EXPORT projetinho_init(GDExtensionInterfaceGetProcAddress g, const GDExtensionClassLibraryPtr l, GDExtensionInitialization *r) {
	GDExtensionBinding::InitObject o(g, l, r); o.register_initializer(init_mod); o.register_terminator(end_mod); o.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE); return o.init();
}
