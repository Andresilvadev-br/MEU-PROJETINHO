#include "midia.h"
#include "som/rodagem.h"
#include <godot_cpp/classes/audio_frame.hpp>
#include <godot_cpp/classes/audio_server.hpp>
#include <godot_cpp/classes/audio_stream.hpp>
#include <godot_cpp/classes/audio_stream_playback.hpp>
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/godot.hpp>
#include <memory>

using namespace godot;

// Uma fonte do carro: 0 escape, 1 cofre, 2 transmissão. O jogo escreve o estado; a placa de som puxa as amostras.
class ProjetinhoSomPlayback : public AudioStreamPlayback {
	GDCLASS(ProjetinhoSomPlayback, AudioStreamPlayback)
protected:
	static void _bind_methods() {}
public:
	std::shared_ptr<som::Comum> q; std::unique_ptr<som::Fonte> f; bool on = false; float buf[1024];
	void _start(double) override { on = true; }
	void _stop() override { on = false; }
	bool _is_playing() const override { return on; }
	int32_t _get_loop_count() const override { return 0; }
	double _get_playback_position() const override { return 0; }
	void _seek(double) override {}
	int32_t _mix(AudioFrame *out, float, int32_t n) override { for (int d = 0; d < n;) { int k = std::min(n - d, 1024); if (on && f) f->gera(buf, k); else std::fill_n(buf, k, 0.f); for (int i = 0; i < k; i++) out[d + i].left = out[d + i].right = buf[i]; d += k; } return n; }
};
class ProjetinhoSom : public AudioStream {
	GDCLASS(ProjetinhoSom, AudioStream)
	std::shared_ptr<som::Comum> q = std::make_shared<som::Comum>(); std::unique_ptr<som::Fonte> fora; mutable uint32_t sem = 1;
protected:
	static void _bind_methods() {
		ClassDB::bind_method(D_METHOD("parametros", "valores"), &ProjetinhoSom::parametros); ClassDB::bind_method(D_METHOD("set_tipo", "tipo"), &ProjetinhoSom::set_tipo); ClassDB::bind_method(D_METHOD("get_tipo"), &ProjetinhoSom::get_tipo);
		ClassDB::bind_method(D_METHOD("banco", "arquivo"), &ProjetinhoSom::banco); ClassDB::bind_method(D_METHOD("divide_banco", "outro"), &ProjetinhoSom::divide_banco); ClassDB::bind_method(D_METHOD("escape", "pecas", "d_ent", "d_sai", "t_ent", "t_sai", "reflexo"), &ProjetinhoSom::escape); ClassDB::bind_method(D_METHOD("admissao", "pecas", "d_boca", "isola_db"), &ProjetinhoSom::admissao);
		ClassDB::bind_method(D_METHOD("bloco", "semente", "comprimento", "aluminio", "ganho"), &ProjetinhoSom::bloco); ClassDB::bind_method(D_METHOD("cabine", "curva"), &ProjetinhoSom::cabine); ClassDB::bind_method(D_METHOD("fases", "ciclo"), &ProjetinhoSom::fases); ClassDB::bind_method(D_METHOD("camada", "indice", "volume"), &ProjetinhoSom::camada);
		ClassDB::bind_method(D_METHOD("grava", "amostras"), &ProjetinhoSom::grava); ClassDB::bind_method(D_METHOD("resposta", "qual"), &ProjetinhoSom::resposta); ClassDB::bind_method(D_METHOD("tem_banco"), &ProjetinhoSom::tem_banco);
		ADD_PROPERTY(PropertyInfo(Variant::INT, "tipo"), "set_tipo", "get_tipo");
	}
	std::vector<float> guarda[4]; void troca(std::shared_ptr<som::Resposta> &onde, const std::vector<float> &h, int i) { auto r = std::make_shared<som::Resposta>(som::parte(h)); guarda[i] = h; std::lock_guard<std::mutex> l(q->tranca); onde = r; q->versao++; }
	static std::vector<som::Peca> le(const PackedFloat32Array &a) { std::vector<som::Peca> v; for (int i = 0; i + 5 < a.size(); i += 6) v.push_back({ char(int(a[i])), a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 5] }); return v; }
public:
	std::shared_ptr<som::Comum> comum() const { return q; }
	void parametros(const Dictionary &d) { static HashMap<StringName, int> m; static std::mutex tm; { std::lock_guard<std::mutex> l(tm); if (m.is_empty()) for (int i = 0; i < som::A_N; i++) m.insert(StringName(som::NOMES[i]), i); } Array k = d.keys(); for (int i = 0; i < k.size(); i++) { auto it = m.find(StringName(k[i])); if (it != m.end()) q->v[it->value].store(float(d[k[i]])); else ERR_PRINT_ONCE("Projetinho Som: parâmetro desconhecido: " + String(k[i])); } }
	void set_tipo(int t) { q->tipo = t; } int get_tipo() const { return q->tipo; }
	bool banco(const PackedByteArray &a) { auto b = som::BancoMotor::abre(a.ptr(), size_t(a.size())); if (!b) { ERR_PRINT("Projetinho Som: banco inválido"); return false; } std::lock_guard<std::mutex> l(q->tranca); q->banco = b; q->versao++; return true; }
	void divide_banco(const Ref<ProjetinhoSom> &o) { if (o.is_null()) return; std::shared_ptr<som::BancoMotor> b; { std::lock_guard<std::mutex> l(o->q->tranca); b = o->q->banco; } std::lock_guard<std::mutex> l(q->tranca); q->banco = b; q->versao++; }
	bool tem_banco() const { std::lock_guard<std::mutex> l(q->tranca); return bool(q->banco); }
	void escape(const PackedFloat32Array &p, float de, float ds, float te, float ts, float rf) { troca(q->esc, som::escape(le(p), de, ds, te, ts, .12f, rf), 0); }
	void admissao(const PackedFloat32Array &p, float d, float iso) { troca(q->adm, som::admissao(le(p), d, iso), 1); }
	void bloco(int s, float c, float al, float g) { troca(q->blo, som::bloco(uint32_t(s), c, al, g), 2); }
	// curva: pares frequência (Hz) e ganho (dB), em ordem
	void cabine(const PackedFloat32Array &c) { int n = int(c.size()) / 2; if (n < 2) return; std::vector<float> f, g; for (int i = 0; i < n; i++) { f.push_back(std::log(std::max(c[i * 2], 1.f))); g.push_back(c[i * 2 + 1]); } troca(q->cab, som::fase_minima([&](float hz) { float x = std::log(std::max(hz, 1.f)); int i = 0; while (i < n - 2 && x > f[i + 1]) i++; float t = std::min(std::max((x - f[i]) / (f[i + 1] - f[i]), 0.f), 1.f); return std::pow(10.f, (g[i] + (g[i + 1] - g[i]) * t) / 20.f); }, 8192, 2048), 3); }
	void fases(const PackedFloat32Array &f) { std::lock_guard<std::mutex> l(q->tranca); q->fase.clear(); for (int i = 0; i < f.size() && i < 12; i++) q->fase.push_back(f[i]); q->versao++; }
	void camada(int i, float v) { if (i >= 0 && i < 8) q->mudo[i].store(v); }
	PackedFloat32Array resposta(int i) const { PackedFloat32Array a; if (i >= 0 && i < 4) { a.resize(int64_t(guarda[i].size())); std::copy(guarda[i].begin(), guarda[i].end(), a.ptrw()); } return a; }
	PackedFloat32Array grava(int n) { if (!fora) fora = std::make_unique<som::Fonte>(*q, 77u + uint32_t(q->tipo.load())); PackedFloat32Array a; a.resize(n); fora->gera(a.ptrw(), n); return a; }
	Ref<AudioStreamPlayback> _instantiate_playback() const override { Ref<ProjetinhoSomPlayback> p; p.instantiate(); p->q = q; p->f = std::make_unique<som::Fonte>(*q, 11u + 5u * sem++); return p; }
	double _get_length() const override { return 0; }
	bool _is_monophonic() const override { return false; }
	String _get_stream_name() const override { return "Projetinho Som"; }
};

// Pneus (tipo 0, um por roda), vento e carroceria (tipo 1)
#define TOCADOR(NOME, COMUM, MAQUINA) \
	class NOME : public AudioStreamPlayback { GDCLASS(NOME, AudioStreamPlayback) protected: static void _bind_methods() {} public: std::shared_ptr<COMUM> q; std::unique_ptr<MAQUINA> f; bool on = false; float buf[1024]; \
		void _start(double) override { on = true; } void _stop() override { on = false; } bool _is_playing() const override { return on; } int32_t _get_loop_count() const override { return 0; } double _get_playback_position() const override { return 0; } void _seek(double) override {} \
		int32_t _mix(AudioFrame *out, float, int32_t n) override { for (int d = 0; d < n;) { int k = std::min(n - d, 1024); if (on && f) f->gera(buf, k); else std::fill_n(buf, k, 0.f); for (int i = 0; i < k; i++) out[d + i].left = out[d + i].right = buf[i]; d += k; } return n; } }
TOCADOR(ProjetinhoRodagemPlayback, som::ComumR, som::Rodagem);
TOCADOR(ProjetinhoEcoPlayback, som::ComumE, som::Eco);
class ProjetinhoRodagem : public AudioStream {
	GDCLASS(ProjetinhoRodagem, AudioStream)
	std::shared_ptr<som::ComumR> q = std::make_shared<som::ComumR>(); std::unique_ptr<som::Rodagem> fora; mutable uint32_t sem = 1;
protected:
	static void _bind_methods() { ClassDB::bind_method(D_METHOD("parametros", "valores"), &ProjetinhoRodagem::parametros); ClassDB::bind_method(D_METHOD("set_tipo", "tipo"), &ProjetinhoRodagem::set_tipo); ClassDB::bind_method(D_METHOD("get_tipo"), &ProjetinhoRodagem::get_tipo); ClassDB::bind_method(D_METHOD("camada", "indice", "volume"), &ProjetinhoRodagem::camada); ClassDB::bind_method(D_METHOD("grava", "amostras"), &ProjetinhoRodagem::grava); ADD_PROPERTY(PropertyInfo(Variant::INT, "tipo"), "set_tipo", "get_tipo"); }
public:
	void parametros(const Dictionary &d) { static HashMap<StringName, int> m; static std::mutex tm; { std::lock_guard<std::mutex> l(tm); if (m.is_empty()) for (int i = 0; i < som::P_N; i++) m.insert(StringName(som::NOMES_R[i]), i); } Array k = d.keys(); for (int i = 0; i < k.size(); i++) { auto it = m.find(StringName(k[i])); if (it != m.end()) q->v[it->value].store(float(d[k[i]])); else ERR_PRINT_ONCE("Projetinho Som: parâmetro desconhecido na rodagem: " + String(k[i])); } }
	void set_tipo(int t) { q->tipo = t; } int get_tipo() const { return q->tipo; }
	void camada(int i, float v) { if (i >= 0 && i < 8) q->mudo[i].store(v); }
	PackedFloat32Array grava(int n) { if (!fora) fora = std::make_unique<som::Rodagem>(*q, 91u); PackedFloat32Array a; a.resize(n); fora->gera(a.ptrw(), n); return a; }
	Ref<AudioStreamPlayback> _instantiate_playback() const override { Ref<ProjetinhoRodagemPlayback> p; p.instantiate(); p->q = q; p->f = std::make_unique<som::Rodagem>(*q, 31u + 7u * sem++ + uint32_t(size_t(this) >> 5)); return p; }
	double _get_length() const override { return 0; } bool _is_monophonic() const override { return false; } String _get_stream_name() const override { return "Projetinho Rodagem"; }
};
class ProjetinhoEco : public AudioStream {
	GDCLASS(ProjetinhoEco, AudioStream)
	std::shared_ptr<som::ComumE> q = std::make_shared<som::ComumE>();
protected:
	static void _bind_methods() { ClassDB::bind_method(D_METHOD("ouve", "escape", "cofre"), &ProjetinhoEco::ouve); ClassDB::bind_method(D_METHOD("parede", "atraso_s", "ganho", "brilho_hz"), &ProjetinhoEco::parede); }
public:
	void ouve(const Ref<ProjetinhoSom> &a, const Ref<ProjetinhoSom> &b) { std::lock_guard<std::mutex> l(q->tranca); q->a = a.is_valid() ? a->comum() : nullptr; q->b = b.is_valid() ? b->comum() : nullptr; }
	void parede(float t, float g, float b) { q->atraso = t; q->ganho = g; q->brilho = b; }
	Ref<AudioStreamPlayback> _instantiate_playback() const override { Ref<ProjetinhoEcoPlayback> p; p.instantiate(); p->q = q; p->f = std::make_unique<som::Eco>(*q); return p; }
	double _get_length() const override { return 0; } bool _is_monophonic() const override { return false; } String _get_stream_name() const override { return "Projetinho Eco"; }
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

static void init_mod(ModuleInitializationLevel l) { if (l == MODULE_INITIALIZATION_LEVEL_SCENE) { GDREGISTER_CLASS(ProjetinhoSomPlayback); GDREGISTER_CLASS(ProjetinhoSom); GDREGISTER_CLASS(ProjetinhoRodagemPlayback); GDREGISTER_CLASS(ProjetinhoRodagem); GDREGISTER_CLASS(ProjetinhoEcoPlayback); GDREGISTER_CLASS(ProjetinhoEco); GDREGISTER_CLASS(ProjetinhoMidia); } }
static void end_mod(ModuleInitializationLevel l) { if (l == MODULE_INITIALIZATION_LEVEL_SCENE) midia::desliga(); }
extern "C" GDExtensionBool GDE_EXPORT projetinho_init(GDExtensionInterfaceGetProcAddress g, const GDExtensionClassLibraryPtr l, GDExtensionInitialization *r) {
	GDExtensionBinding::InitObject o(g, l, r); o.register_initializer(init_mod); o.register_terminator(end_mod); o.set_minimum_library_initialization_level(MODULE_INITIALIZATION_LEVEL_SCENE); return o.init();
}
