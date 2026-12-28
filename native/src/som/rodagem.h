// Projetinho Som — pneus, freios, suspensão, vento e cabine. Uma fonte por roda; vento e carroceria são outra.
// O pneu que escorrega é um atrito que prende e solta: os gomos entram em ressonância, e a nota cai quando o pneu carrega ou esquenta.
#pragma once
#include "motor.h"
namespace som {
enum ParR { P_VEL, P_DESLIZA, P_LADO, P_CARGA, P_LISO, P_BLOCO, P_TERRA, P_CASCALHO, P_AGUA, P_FREIO, P_TEMP, P_SUSP, P_BATE, P_ABS, P_DENTRO, P_JANELA, P_NIVEL, P_LARG, P_VENTO, P_CHUVA, P_CORPO, P_ROLO, P_DUREZA, P_GIRO, P_ASPERO, P_LAMA, P_AREIA, P_MATO, P_N };
inline const char *const NOMES_R[P_N] = { "vel", "desliza", "lado", "carga", "liso", "bloco", "terra", "cascalho", "agua", "freio", "temp", "susp", "bate", "abs", "dentro", "janela", "nivel", "largura", "vento", "chuva", "corpo", "rolo", "dureza", "giro", "aspero", "lama", "areia", "mato" };
struct ComumR { std::atomic<float> v[P_N]; std::atomic<int> tipo{ 0 }; std::atomic<float> mudo[8]; ComumR() { for (auto &x : v) x = 0.f; for (auto &x : mudo) x = 1.f; v[P_NIVEL] = 1; v[P_CARGA] = 1; v[P_LISO] = 1; v[P_LARG] = .205f; v[P_DUREZA] = .5f; v[P_CORPO] = 1; } };
struct Rosa { float a = 0, b = 0, c = 0; float p(float w) { a = .99765f * a + w * .0990460f; b = .96300f * b + w * .2965164f; c = .57000f * c + w * 1.0526913f; return (a + b + c + w * .1848f) * .22f; } };
class Rodagem {
	ComumR &q; Sorte r; float s[P_N] = {}; bool pri = true; Rosa ro; Sv b1, b2, b3, b4, b5, b6, b7, b8, l1, l2, m1, m2, m3; Pb p1, p2, p3, p4, p5, p6, p7; Sv z1, z2, z3, z4, z5, z6; float bf = 0, be = 0, ba = 0, bd = 0, bv = 0, fol = 0, onda = 0, ondv = 0; float fs = 0, fl = 0, jt = 0, jt2 = 0, jl = 0, raj = 0, raj2 = 0, rajv = 0, pas = 0, abt = 0, sq = 0, env = 0, gr = 0, ped = 0, gota = 0, gd = 0, sus = 0, susv = 0, juncao = 0, fq = 0, ch = 0, am = 0, volta = 0; float gom[8]; int ig = 0;
	static float sm(float x, float a, float b) { x = (x - a) / (b - a); x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
	float roda() {
		float v = std::fabs(s[P_VEL]), vn = std::fmin(v / 33.f, 2.f), n = ro.p(r.bi()), w = r.bi(), y = 0, cg = std::fmin(s[P_CARGA], 2.f), rc = std::sqrt(cg + .02f);
		// rolagem: rugosidade do piso batendo na carcaça (grave) e ar bombeado nos sulcos (médio)
		float asf = s[P_LISO], blo = s[P_BLOCO]; float rol = std::pow(vn + .0001f, 1.45f);
		volta += v / 48000.f / 1.98f; if (volta >= 1.f) { volta -= 1.f; ig = 0; } float gmod = 1.f + .10f * std::sin(6.2831853f * volta) + .05f * std::sin(12.566f * volta + 1.f); // cada volta do pneu tem a mesma pequena irregularidade
		b1.r(n, 95.f + 55.f * vn, .9f); b2.r(w, 760.f + 260.f * vn, .75f); b3.r(n, 260.f, 1.1f); float ar = b2.bp * (.75f + .5f * s[P_LARG] / .2f) * .10f; y += asf * rol * rc * gmod * (b1.lp * .55f + ar + b3.bp * .16f + p1.p(w, cf(2600.f)) * .035f) * (1.f + s[P_ASPERO] * 1.2f) * (1.f - .35f * s[P_ROLO]) * K(0);
		if (s[P_ROLO] > .5f) { float hz = v / .22f / 6.2831853f; fq += hz * 23.f / 48000.f; fq -= std::floor(fq); y += std::sin(6.2831853f * fq) * .012f * std::fmin(vn * 1.6f, 1.f) * K(0); y += b1.lp * .3f * rol * K(0); } // rolo de aço
		if (blo > .01f) { pas += v / .11f / 48000.f; if (pas >= 1.f) { pas -= 1.f; jt2 = (.7f + .6f * r.uni()); } jt2 *= .9945f; m3.r(jt2 * w * .8f + jt2 * .35f, 210.f + 90.f * vn, 1.2f); y += blo * m3.bp * 2.3f * std::fmin(vn * 3.f, 1.f) * rc * K(0); }
		// solto: grãos que rolam, batem uns nos outros e na caixa de roda
		float so = s[P_TERRA] + s[P_CASCALHO]; if (so > .01f && v > .3f) {
			float tx = (90.f + 900.f * vn) * (1.f + 2.5f * (s[P_DESLIZA] + s[P_LADO])); if (r.uni() < tx / 48000.f) { gr = (.25f + r.uni() * r.uni() * 1.4f); gd = .955f + .035f * r.uni(); am = 700.f + 2900.f * r.uni() * r.uni() + (r.uni() < .3f ? 2600.f : 0.f); } gr *= gd; b4.r(gr * w, am < 500 ? 2500.f : am, 1.4f); y += s[P_CASCALHO] * b4.bp * .85f * std::fmin(vn * 2.6f, 1.2f) * K(2);
			b5.r(n, 230.f + 330.f * vn, .7f); y += s[P_TERRA] * b5.bp * .95f * std::fmin(vn * 2.2f, 1.3f) * rc * K(2); y += so * p2.p(w, cf(3800.f)) * (.05f * s[P_TERRA] + .16f * s[P_CASCALHO]) / so * std::pow(std::fmin(vn * 2.f, 1.4f), 1.3f) * K(2);
			if (r.uni() < s[P_CASCALHO] * vn * 26.f / 48000.f) ped = .5f + r.uni(); ped *= .9972f; z6.r(ped * w, 620.f, 6.f); y += z6.bp * .35f * K(2); } // pedra na lata
		if (s[P_LAMA] + s[P_AREIA] + s[P_MATO] > .01f && v > .3f) {
			float gira = 1.f + 2.f * (s[P_DESLIZA] + s[P_LADO]); if (r.uni() < 9.f / 48000.f) ondv = r.uni(); onda += (ondv - onda) * .0006f; float anda = std::fmin(vn * 2.6f, 1.25f);
			// lama: o pneu afunda, a massa fecha atrás dele e puxa o ar: estalos moles que sobem de tom, por cima de um arrasto grave
			if (s[P_LAMA] > .01f) {
				if (r.uni() < (11.f + 60.f * vn) * gira / 48000.f) { ba = .35f + .9f * r.uni(); bf = 95.f + 190.f * r.uni(); bd = .99925f - .0007f * r.uni(); bv = 1.00006f + .00012f * r.uni(); }
				bf *= bv; if (bf > 900.f) bf = 900.f; ba *= bd; be += (ba - be) * .004f; z1.r(be * (n * 1.1f + w * .5f), bf, 4.5f); z2.r(w * be, 900.f + 500.f * onda, .8f); z3.r(n, 125.f + 70.f * onda, .9f);
				y += .36f * s[P_LAMA] * anda * rc * (z1.bp * 1.5f + z2.bp * .20f + z3.bp * (.35f + .75f * onda)) * K(2); }
			// areia: fofa, sem batida nenhuma; um sopro contínuo e o carro abafado
			if (s[P_AREIA] > .01f) { z4.r(w, 5200.f + 1800.f * onda, .5f); y += .62f * s[P_AREIA] * anda * (z4.bp * .11f * (.75f + .5f * onda) + p6.p(n, cf(95.f)) * .55f * rc) * K(2); }
			// mato: talos que dobram e raspam embaixo do carro, em rajadas curtas
			if (s[P_MATO] > .01f) { if (r.uni() < (16.f + 150.f * vn) / 48000.f) fol = std::fmin(fol + .3f + .8f * r.uni() * r.uni(), 1.6f); fol *= .99935f; z5.r(w * fol, 2700.f + 1500.f * onda, .7f); y += .62f * s[P_MATO] * anda * (z5.bp * .30f + p7.p(w * fol, cf(420.f)) * .8f) * K(2); }
		}
		// água: esguicho largo que cresce com a velocidade
		if (s[P_AGUA] > .01f) { float a = std::fmin(s[P_AGUA], 1.f); b6.r(w, 3100.f + 1500.f * vn, .55f); y += a * std::pow(std::fmin(vn * 1.5f, 1.8f), 1.5f) * (b6.bp * .30f + p3.p(w, cf(900.f)) * .12f) * K(2); }
		// deslize: só canta em piso duro e seco; molhado chia, solto arrasta
		float seco = (asf + .5f * blo) * (1.f - .85f * std::fmin(s[P_AGUA] * 1.5f, 1.f)), raspa = s[P_DESLIZA], lado = s[P_LADO], d = std::fmax(raspa, lado);
		sq += (d - sq) * (d > sq ? .0011f : .00045f);
		if (sq > .004f) {
			jt += (r.bi() - jt) * .006f; jl += (r.bi() - jl) * .0005f; float quente = std::fmin(s[P_TEMP], 1.f), lat = lado / (lado + raspa + .001f);
			// dois modos do gomo. Lateral: nota mais alta e limpa. Travado: grave, rouco e cheio de ruído
			float f0 = (lat * 830.f + (1.f - lat) * 560.f) * (1.f - .16f * cg + .10f) * (1.f - .13f * quente) * (1.f + .12f * s[P_DUREZA]) * (1.f + 1.9f * jt + 3.6f * jl); fs += f0 / 48000.f; fs -= std::floor(fs); fl += f0 * 1.497f / 48000.f; fl -= std::floor(fl);
			float dente = std::fmin(fs / .72f, 1.f) - (fs > .72f ? (fs - .72f) / .28f : 0.f) - .36f; float x = std::tanh((dente * 1.7f + w * (.95f + 1.0f * (1.f - lat))) * 1.6f); // prende devagar, solta de repente
			b7.r(x, f0 * 1.02f, 3.6f - 1.6f * (1.f - lat)); b8.r(x, f0 * 2.05f, 5.f - 2.6f * (1.f - lat)); l1.r(x, f0 * 3.3f, 3.f);
			float canta = sm(sq, .22f, .85f) * lat, arr = sm(sq, .05f, .75f); float am2 = .62f + 1.9f * std::fabs(jt) + .4f * std::fabs(jl) * 8.f; float vv = std::fmin(v / 6.f + (raspa > .5f ? .55f : 0.f), 1.f);
			y += seco * vv * rc * K(1) * (canta * am2 * (b7.bp * .085f + b8.bp * .062f + l1.bp * .034f) + arr * (1.f - lat) * am2 * (b7.bp * .17f + b8.bp * .10f)); l2.r(w, 1150.f + 700.f * lat, .55f); y += (seco * .19f + (1.f - asf) * .05f + s[P_AGUA] * .16f) * arr * vv * l2.bp * (1.f + jt) * K(1) * rc;
		}
		// freio: pastilha roçando o disco; quase parando, o atrito prende e geme
		float fr = s[P_FREIO]; if (fr > .02f && v > .15f) { float vz = std::fmin(v / 12.f, 1.f); m2.r(w, 1900.f + 1300.f * vz, .8f); y += fr * m2.bp * .028f * vz * (1.f + .35f * std::sin(6.2831853f * volta)) * K(3); float lento = sm(v, .15f, .6f) * (1.f - sm(v, 1.1f, 2.4f)); fl += 0; if (lento > .01f) { jl += 0; b8.r(std::tanh(3.f * std::sin(6.2831853f * (gota += (118.f + 60.f * v) / 48000.f)) + w), 236.f, 3.f); gota -= std::floor(gota); y += lento * fr * b8.bp * .045f * K(3); } }
		if (s[P_ABS] > .02f) { abt += 14.f / 48000.f; if (abt >= 1.f) { abt -= 1.f; ch = 1.f; } ch *= .9965f; m1.r(ch * (w * .5f + .8f), 340.f, 1.8f); y += m1.bp * .16f * s[P_ABS] * K(3); }
		// suspensão: batente e bucha no grave; mola e amortecedor chiando
		float bt = s[P_BATE]; if (bt > sus + .04f) susv = std::fmin(bt, 1.6f); sus += (bt - sus) * .002f; susv *= .99925f; if (susv > .002f) { b8.r(susv * (n * .7f + .35f * std::sin(6.2831853f * (juncao += 52.f / 48000.f))), 78.f, 1.3f); juncao -= std::floor(juncao); y += (b8.lp * .95f + susv * p4.p(w, cf(420.f)) * .30f) * K(4); }
		y += p5.p(w, cf(1500.f)) * std::fmin(std::fabs(s[P_SUSP]) * .35f, 1.f) * .035f * K(4);
		float c = s[P_DENTRO]; if (c > .002f) { float ab = m3.lp; (void)ab; am += 0; float in = pin.p(pin2.p(y, cf(520.f)), cf(900.f)) * .55f + y * .022f; y = y * (1.f - c) + c * (in + (y * .30f) * s[P_JANELA]); } return y;
	}
	Pb pin, pin2, pv1, pv2; Sv v1, v2, v3, v4, v5, v6;
	float carroceria() {
		float v = std::fabs(s[P_VEL]) * (1.f - s[P_ROLO]), vn = std::fmin(v / 33.f, 2.2f), n = ro.p(r.bi()), w = r.bi(), y = 0; if (r.uni() < 1.f / 26000.f) rajv = r.bi(); raj += (rajv - raj) * .000035f; float ve = std::fmax(vn * (1.f + .13f * raj) , 0.f), p = ve * ve * std::sqrt(ve + .01f); float c = s[P_DENTRO], jan = s[P_JANELA];
		v1.r(n, 160.f + 90.f * ve, .7f); v2.r(w, 850.f + 650.f * ve, .5f); v3.r(w, 2600.f + 900.f * ve, 1.1f); // corpo, colunas e retrovisor, frestas
		float fora = v1.lp * .20f + v2.bp * .16f + v3.bp * .05f, den = v1.lp * .30f + v2.bp * .050f * s[P_CORPO] + v3.bp * .017f * s[P_CORPO]; y += p * (fora * (1.f - c) * .55f + den * c) * K(5);
		// vidro aberto: a cabine vira uma garrafa soprada (batida grave) e o vento entra
		if (c > .01f && jan > .01f) { v4.r(n, 17.5f + 3.f * ve, 5.f); y += c * jan * (p * (v2.bp * .21f + v3.bp * .06f) + v4.bp * .8f * sm(ve, .3f, .75f) * (1.f - .7f * sm(jan, .4f, 1.f))) * K(5); }
		// grave que o carro inteiro devolve quando roda: painéis e ar da cabine
		if (c > .01f) { float x = n * std::pow(std::fmin(vn, 2.f) + .0001f, 1.2f) * (s[P_LISO] + 1.8f * s[P_BLOCO] + 1.5f * (s[P_TERRA] + s[P_CASCALHO])); v5.r(x, 43.f, 2.5f); v6.r(x, 88.f, 2.f); y += c * (v5.bp * .34f + v6.bp * .20f) * K(6); }
		// chuva no teto e no vidro: gotas separadas; muitas juntas viram um chiado
		float ch = s[P_CHUVA]; if (ch > .01f) { if (r.uni() < ch * 420.f / 48000.f) { float a = r.uni(); gom[ig & 7] = .25f + a * a * 1.3f; ig++; gd = 900.f + 2600.f * r.uni(); } float g = 0; for (float &x : gom) { g += x; x *= .984f; } b4.r(g * w, gd < 400 ? 1500.f : gd, 1.6f); b5.r(g * w, 330.f, 3.f); y += ch * K(7) * (b4.bp * (.20f - .06f * c) + b5.bp * .55f * c + pv1.p(w, cf(4200.f - 2400.f * c)) * (.030f + .035f * ve)); }
		return y;
	}
	float K(int i) { return q.mudo[i].load(std::memory_order_relaxed); }
public:
	Rodagem(ComumR &c, uint32_t sem) : q(c) { r.s = sem * 2654435761u | 1u; for (float &x : gom) x = 0; volta = r.uni(); jt = 0; }
	void gera(float *o, int n) {
		float al[P_N]; for (int i = 0; i < P_N; i++) { float x = q.v[i].load(std::memory_order_relaxed); al[i] = std::isfinite(x) ? x : 0.f; if (pri) s[i] = al[i]; } pri = false; const float k = cf(18.f); int tipo = q.tipo.load();
		for (int j = 0; j < n; j++) { for (int i = 0; i < P_N; i++) s[i] += (al[i] - s[i]) * k; float y = (tipo == 0 ? roda() : carroceria()) * s[P_NIVEL]; y = std::fabs(y) > .7f ? (y > 0 ? 1.f : -1.f) * (.7f + .3f * std::tanh((std::fabs(y) - .7f) / .3f)) : y; if (!std::isfinite(y)) { float nv = 0; *this = Rodagem(q, r.s); y = nv; } o[j] = y; }
	}
	Rodagem &operator=(const Rodagem &o) { if (this != &o) { this->~Rodagem(); new (this) Rodagem(o.q, o.r.s); } return *this; }
};
// Eco: ouve o que saiu do carro e devolve com o atraso, o filtro e a força da parede que o jogo achou. Mudar a distância muda o atraso aos poucos, e o Doppler sai sozinho.
struct ComumE { std::atomic<float> atraso{ .05f }, ganho{ 0 }, brilho{ 4000 }; std::shared_ptr<Comum> a, b; std::mutex tranca; };
class Eco {
	ComumE &q; std::shared_ptr<Comum> a, b; double at = -1; float g = 0; Pb p; uint32_t ra = 0, rb = 0; bool lig = false;
	static float le(Comum &c, uint32_t base, double at) { double pos = -at; int64_t i = int64_t(std::floor(pos)); float t = float(pos - double(i)); uint32_t k = base + uint32_t(int32_t(i)); return c.eco[k & 65535] * (1.f - t) + c.eco[(k + 1) & 65535] * t; }
public:
	explicit Eco(ComumE &c) : q(c) {}
	void gera(float *o, int n) {
		if (!lig && q.tranca.try_lock()) { a = q.a; b = q.b; q.tranca.unlock(); lig = bool(a); } if (!lig) { std::fill_n(o, n, 0.f); return; }
		uint32_t wa = a->eco_w.load(std::memory_order_acquire), wb = b ? b->eco_w.load(std::memory_order_acquire) : 0; float alvo = q.atraso.load() * 48000.f, gg = q.ganho.load(), br = cf(q.brilho.load()); alvo = std::fmin(std::fmax(alvo, 64.f), 40000.f); if (at < 0 || std::fabs(at - alvo) > 9000) { at = alvo; g = 0; }
		// segue o relógio da fonte com folga de um bloco
		if (uint32_t(wa - ra) > 8192u) ra = wa - 2048; if (b && uint32_t(wb - rb) > 8192u) rb = wb - 2048;
		for (int i = 0; i < n; i++) { double d = (alvo - at) * .00006; d = d > .12 ? .12 : d < -.12 ? -.12 : d; at += d; g += (gg - g) * .0004f; float x = le(*a, ra + i, at) + (b ? .7f * le(*b, rb + i, at) : 0.f); o[i] = p.p(x, br) * g; if (!std::isfinite(o[i])) { o[i] = 0; p.z = 0; } } ra += n; rb += n;
	}
};
} // namespace som
