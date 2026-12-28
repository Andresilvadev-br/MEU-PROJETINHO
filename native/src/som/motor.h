// Projetinho Som — o carro soando no jogo. Quatro fontes: escape na ponteira, cofre do motor, rodagem e transmissão.
// Escape, admissão e combustão vêm dos bancos da bancada; o resto é excitação mecânica no instante certo do virabrequim, filtrada pela estrutura do carro.
#pragma once
#include "acustica.h"
#include "granular.h"
#include <atomic>
#include <mutex>
namespace som {
enum Par {
	A_RPM, A_MAP, A_FOGO, A_PEDAL, A_CARGA, A_FALHA, A_PINO, A_ESTALO, A_TURBO_W, A_ALIVIO, A_RECIRC, A_WG, A_PARTIDA, A_FRIO, A_BIELA, A_PISTAO, A_VEL, A_CAMBIO, A_RE, A_VENT, A_AR, A_CABINE, A_JANELA, A_NIVEL, A_CORTE,
	A_CAPO, A_ENG_HZ, A_DIF_HZ, A_ENG_CARGA, A_CVT_HZ, // transmissão, já em hertz de dentes engrenando
	A_INJ, A_VALV, A_CORRENTE, A_BOMBA, A_ASSOBIO, A_SOPRO, A_ACESS, A_ADM, A_BLOCO, A_JATO, A_PALHETAS, A_FURO, // caráter do motor
	A_N
};
inline const char *const NOMES[A_N] = { "rpm", "map", "fogo", "pedal", "carga", "falha", "pino", "estalo", "turbo_w", "alivio", "recirc", "wastegate", "partida", "frio", "biela", "pistao", "vel", "cambio", "re", "ventoinha", "ar", "cabine", "janela", "nivel", "corte", "capo",
	"eng_hz", "dif_hz", "eng_carga", "cvt_hz", "inj", "valv", "corrente", "bomba", "assobio", "sopro", "acess", "adm", "bloco", "jato", "palhetas", "furo" };
struct Comum {                                                // escrito pelo jogo, lido pela placa de som
	std::atomic<float> v[A_N]; std::atomic<float> mudo[8]; std::atomic<int> tipo{ 0 }; std::mutex tranca; std::shared_ptr<BancoMotor> banco; std::shared_ptr<Resposta> esc, adm, blo, cab; std::vector<float> fase{ 0, .75f, .25f, .5f }; std::atomic<int> versao{ 1 };
	std::vector<float> eco = std::vector<float>(65536); std::atomic<uint32_t> eco_w{ 0 };       // o que saiu por último, para o ambiente refletir
	Comum() { for (auto &x : v) x.store(0.f); for (auto &x : mudo) x.store(1.f); v[A_NIVEL] = 1; v[A_MAP] = 1; v[A_INJ] = .5f; v[A_VALV] = .5f; v[A_ADM] = 1; v[A_BLOCO] = 1; v[A_JATO] = 1; v[A_PALHETAS] = 12; v[A_FURO] = 80; v[A_ACESS] = .5f; v[A_ASSOBIO] = .5f; v[A_SOPRO] = .5f; }
};
inline float cf(float hz) { return 1.f - std::exp(-6.2831853f * std::fmin(hz, 21000.f) / 48000.f); }
struct Pb { float z = 0; float p(float x, float a) { z += a * (x - z); return z; } };
struct Sv { float a = 0, b = 0, bp = 0, lp = 0, hp = 0; void r(float x, float hz, float q) { float g = std::tan(3.14159265f * std::fmin(hz, 21000.f) / 48000.f), k = 1.f / q, d = 1.f / (1.f + g * (g + k)); hp = (x - (k + g) * a - b) * d; bp = a + g * hp; a = bp + g * hp; lp = b + g * bp; b = lp + g * bp; } };
struct Osc { float f = 0; float s(float hz) { f += hz / 48000.f; f -= std::floor(f); return std::sin(6.2831853f * f); } };

class Fonte {
	Comum &q; float s[A_N] = {}; bool pri = true; Sorte r; double cic = 0; int ver = 0, tipo = 0; std::shared_ptr<BancoMotor> B; std::shared_ptr<Resposta> R1, R2, Rc, V1, V2, Vc; std::vector<float> fase; Granular g1, g2; Convolve c1, c2, cc; bool on = false; float vol = 0;
	float gate = 1, gatealvo = 1, env = 0; Pb p1, p2, p3, p4, p5, dc, jan, cap; float gan = 1; Pb eg, em, ea, es;
	// Mesa de som: o microfone de medição ouve quase só o grave do pulso; o ouvido, não. Segura o grave, levanta médio e agudo, como numa gravação feita para se ouvir.
	float mesa(float y) { float g = eg.p(y, cf(135.f)), m = em.p(y, cf(620.f)), a = ea.p(y, cf(2600.f)); return g * .30f + (m - g) * 1.05f + (a - m) * 3.1f + (y - a) * 4.2f; } Sv f1, f2, f3, f4, f5, f6, f7, f8, f9; Osc o1, o2, o3, o4, o5, o6, o7, o8; float raja = 0, pop = 0, popn = 0, popf = 0; float ti = 0, tv = 0, bov = 0, chuf = 0, wob = 0, surto = 0, imp[24] = {}; int ip = 0; float batida = 0, bat_ant = 0, ar = 0, partn = 0, jit = 0, rr = 0;
	bool cruzou(double a, double b, double f) const { f -= std::floor(f); return a <= b ? (a < f && b >= f) : (f > a || f <= b); }
	float K(int c) { return q.mudo[c].load(std::memory_order_relaxed); }

	double gira() { double a = cic; float w = s[A_RPM] / 120.f / 48000.f; cic += w; if (cic >= 1.0) { cic -= 1.0; } return a; }
	void ignicao(double a, float atraso) { // falha de vela, corte de giro: aquele cilindro não queima
		int n = int(fase.size()); for (int i = 0; i < n; i++) if (cruzou(a, cic, fase[i] + atraso)) { float cor = s[A_CORTE] > .5f ? .72f : 0.f; gatealvo = (r.uni() < s[A_FALHA] || r.uni() < cor) ? 0.f : 1.f; } gate += (gatealvo - gate) * .012f; }

	float escape() {
		double a = gira(); ignicao(a, .22f); float rpm = s[A_RPM], x = 0; if (B && rpm > 20) x = g1.passa(*B, F_ESCAPE, cic, rpm, s[A_MAP], s[A_FOGO] * gate); x *= .30f + .70f * std::fmin(rpm / 500.f, 1.f);
		{ float m = std::fmin(1.f, s[A_FOGO] * gate + .0f); x *= .30f + .70f * m; } // motor só empurrando ar: válvulas quase fechadas, pulso mais brando
		// combustível que sobra acende dentro do tubo quente
		if (r.uni() < 3.2f / 48000.f) raja = r.uni() < .45f ? .35f + .65f * r.uni() : .03f; // vem em rajadas, não em metralhadora
		float quer = std::fmax(0.f, (rpm - 2300.f) / 2600.f) * std::fmax(0.f, .30f - s[A_CARGA]) * 3.3f * (1.f - std::fmin(s[A_PEDAL] * 3.f, 1.f)) * s[A_ESTALO]; int n = int(fase.size());
		for (int i = 0; i < n; i++) if (cruzou(a, cic, fase[i] + .27 + .02 * r.bi()) && r.uni() < quer * raja * .30f) { pop = (3800.f + 15000.f * r.uni() * r.uni()) * (.6f + .5f * s[A_ESTALO]); popn = r.bi(); popf = 0; }
		if (s[A_CORTE] > .5f && s[A_ESTALO] > .2f) for (int i = 0; i < n; i++) if (cruzou(a, cic, fase[i] + .30) && r.uni() < .3f * s[A_ESTALO]) { pop = 4000.f + 12000.f * r.uni(); popf = 0; }
		if (pop > 30.f) { popf += 1.f / 48000.f; float e = pop * std::exp(-popf / .0035f) * std::fmin(popf / .00018f, 1.f); float tur = p4.p(r.bi(), .45f); x += (e * (1.f - 1.8f * popf / .0035f) + e * 1.6f * tur); if (popf > .045f) pop = 0; }
		float y = c1.passa(x, R1.get()) * K(0);
		// jato na ponteira: chiado de gás que cresce com a vazão
		float vaz = std::fmin(s[A_MAP] * rpm / 6000.f, 2.4f) * (.25f + .75f * s[A_FOGO]); f1.r(r.bi(), 520.f + 620.f * vaz, .5f); y += f1.bp * vaz * vaz * .030f * s[A_JATO] * (1.f + .55f * std::fmin(std::fabs(y) * 1.5f, 1.4f)) * K(0); return y;
	}
	void bate(float amp) { imp[ip] = amp; ip = (ip + 1) % 24; }
	float cofre() {
		double a = gira(); ignicao(a, 0); int n = int(fase.size()); float rpm = s[A_RPM], r01 = std::fmin(rpm / 6500.f, 1.3f), fogo = s[A_FOGO] * gate, y = 0;
		// admissão
		float ad = 0; if (B && rpm > 20) ad = g1.passa(*B, F_ADMISSAO, cic, rpm, s[A_MAP], s[A_FOGO]); y += c1.passa(ad, R1.get()) * s[A_ADM] * K(1);
		{ float vz = std::fmin(s[A_MAP] * r01, 2.2f); f1.r(r.bi(), 700.f + 900.f * vz, .7f); y += f1.bp * vz * vz * .018f * s[A_ADM] * K(1); }
		// estrutura: a pressão de cada cilindro sacode o bloco
		float e = 0; if (B && rpm > 20) e = g2.passa(*B, F_COMB, cic, rpm, s[A_MAP], fogo) * K(2); float ec = K(3), dur = r01 * std::sqrt(r01 + .02f);
		for (int i = 0; i < n; i++) {
			double f = fase[i]; float j = .0025f * r.bi();
			if (s[A_INJ] > .02f && s[A_FOGO] > .5f && (cruzou(a, cic, f + .62 + j) || (s[A_CARGA] < .5f && cruzou(a, cic, f + .70 + j)))) ti = (.7f + .6f * r.uni()) * s[A_INJ];         // injetor direto: estala na admissão
			if (cruzou(a, cic, f + .80 + j) || cruzou(a, cic, f + .515 + j)) tv = (.55f + .7f * r.uni()) * s[A_VALV] * (.10f + 1.1f * dur);                                             // válvula assentando
			if (s[A_PISTAO] > .01f && cruzou(a, cic, f + .012 + j)) e += 36000.f * s[A_PISTAO] * (.5f + r.uni()) * (.4f + r01); // folga do pistão
			if (i == 0 && s[A_BIELA] > .01f && cruzou(a, cic, f + .03 + j)) batida = s[A_BIELA];
			if (s[A_PINO] > .01f && cruzou(a, cic, f + .035 + j) && r.uni() < .3f + s[A_PINO]) f9.a += s[A_PINO] * (.5f + r.uni()) * .5f;
			if (s[A_BOMBA] > .01f && cruzou(a, cic, f * .75 + .11 + j)) ti += .55f * s[A_BOMBA];
		}
		float est = 0; if (ti > .001f) { est += ti * r.bi(); ti *= .955f; } if (tv > .001f) { est += tv * r.bi(); tv *= .972f; } e += est * 5200.f * ec;
		y += c2.passa(e, R2.get()) * s[A_BLOCO]; f2.r(est * ec, 5200.f, 1.1f); y += f2.bp * .020f * (1.f + .8f * s[A_FRIO]);
		f9.r(0, 10900.f * 80.f / std::fmax(s[A_FURO], 50.f) * .62f, 34.f); y += f9.bp * .16f; // detonação: nota do diâmetro do cilindro
		if (batida > .002f) { f3.r(batida * (1.f + .5f * r.bi()), 165.f, 2.2f); batida *= .9965f; y += f3.bp * .55f; } else f3.r(0, 165.f, 2.2f);
		// corrente, correia, alternador
		{ float o = rpm / 60.f, k = K(3); y += o1.s(o * 21.f) * .0016f * s[A_CORRENTE] * std::fmin(r01 * 3.f, 1.f) * k; y += (o2.s(o * 2.6f * 6.f) * .0011f + o3.s(o * 2.6f * 18.f) * .0008f) * s[A_ACESS] * k; f4.r(r.bi(), 2600.f + 1800.f * r01, .8f); y += f4.bp * .0075f * dur * k; }
		// turbo: eixo, palhetas e ar
		if (s[A_TURBO_W] > 300.f) {
			float hz = s[A_TURBO_W] / 6.2831853f, t = std::fmin(s[A_TURBO_W] / 20000.f, 1.3f), k = K(4), pr = std::fmax(s[A_MAP] - .9f, 0.f); wob += (r.bi() - wob) * .0009f; float m = 1.f + 5.f * wob; float ass = s[A_ASSOBIO];
			y += (o4.s(hz * (1.f + .25f * wob)) * .0125f * t * t * t + o5.s(std::fmin(hz * 2.003f, 15000.f)) * .003f * t * t * t) * m * ass * k; float bpf = hz * s[A_PALHETAS] * .5f; if (bpf < 17000.f) y += o6.s(bpf) * .0045f * t * t * ass * k;
			f5.r(r.bi(), 2300.f + 5200.f * t, 1.3f); y += f5.bp * .030f * t * t * (.15f + pr) * s[A_SOPRO] * k;
			// válvula de escape do turbo aberta: gás passando por fora da turbina
			if (s[A_WG] > .02f) { f6.r(r.bi(), 1250.f, .9f); y += f6.bp * .020f * s[A_WG] * t * k * (1.f + .5f * std::sin(6.2831853f * float(cic) * n)); }
		}
		{ float al = s[A_ALIVIO]; bov += (al - bov) * (al > bov ? .006f : .00016f); if (bov > .002f) { // alívio: aberto para o ar assobia; recirculado só sopra; sem válvula o ar volta pelo compressor em golpes
				chuf += (17.f + 22.f * bov) / 48000.f; chuf -= std::floor(chuf); float gol = std::exp(-chuf * 5.f) * 1.7f; float rec = s[A_RECIRC], su = rec > 1.5f ? 1.f : 0.f; float env2 = su > .5f ? gol : 1.f; f7.r(r.bi(), (rec < .5f ? 2100.f : 1050.f) + 2700.f * bov, rec < .5f ? 1.0f : .7f); y += f7.bp * bov * env2 * (rec < .5f ? .17f : su > .5f ? .10f : .028f) * K(5); } }
		// motor de partida
		if (s[A_PARTIDA] > .01f) { float cp = .72f + .28f * std::cos(6.2831853f * float(cic) * n), hz = std::fmax(rpm, 40.f) / 60.f * 122.f * (.92f + .16f * cp); float g = o7.s(hz), g2 = o8.s(hz * 2.02f); f8.r(g * .7f + g2 * .35f + .5f * r.bi() * cp, 1450.f, .9f); y += s[A_PARTIDA] * (f8.bp * .085f + g * .018f) * cp * K(6); }
		if (s[A_VENT] > .01f) { float v = s[A_VENT]; partn += (v - partn) * .00003f; } else partn *= .99996f; if (partn > .004f) { float h = 38.f * partn * 7.f; rr += h / 48000.f; rr -= std::floor(rr); float n0 = p5.p(r.bi(), .16f); y += partn * partn * (.020f * n0 + .0045f * std::sin(6.2831853f * rr) + .0022f * std::sin(12.566f * rr + 1.f)) * K(7); }
		if (s[A_AR] > .3f) { ar += (1.f - ar) * .0004f; y += std::sin(6.2831853f * float(cic) * 2.f * 7.f * 1.25f) * .0016f * ar * K(7); } else ar *= .999f;
		if (s[A_CAMBIO] > .35f && bat_ant <= .35f) imp[0] = s[A_CAMBIO]; bat_ant = s[A_CAMBIO]; if (imp[0] > .002f) { Osc &o = o8; (void)o; y += imp[0] * std::sin(6.2831853f * 68.f * imp[1]) * .055f; imp[1] += 1.f / 48000.f; imp[0] *= .99955f; } else imp[1] = 0;
		return y;
	}
	float transmissao() { // engrenagens, diferencial e correia do CVT
		float c = .35f + .65f * std::fabs(s[A_ENG_CARGA]), y = 0, v = std::fabs(s[A_VEL]); wob += (r.bi() - wob) * .0006f; float m = 1.f + 6.f * wob; float gz = std::fabs(s[A_ENG_HZ]);
		if (gz > 25.f) { float k = std::fmin(gz / 500.f, 1.f) * std::fmin(1.f, 5200.f / gz); y += (o1.s(gz) + .42f * o2.s(gz * 2.f) + .16f * o3.s(gz * 3.f)) * .0021f * k * c * m * (1.f + 7.f * s[A_RE]); }
		float dz = std::fabs(s[A_DIF_HZ]); if (dz > 25.f) y += (o4.s(dz) + .3f * o5.s(dz * 2.f)) * .0024f * std::fmin(dz / 350.f, 1.f) * std::fmin(1.f, 3600.f / dz) * c * m;
		float bz = s[A_CVT_HZ]; if (bz > 60.f) { f1.r(r.bi() * .6f + o6.s(bz), std::fmin(bz, 9000.f), 5.f); y += f1.bp * .0050f * c * std::fmin(bz / 1500.f, 1.f); }
		f2.r(r.bi(), 420.f, .8f); y += f2.bp * .0032f * std::fmin(v / 25.f, 1.f); return y * K(0);
	}
public:
	explicit Fonte(Comum &c, uint32_t sem) : q(c) { r.s = sem * 2654435761u | 1u; g1.semeia(sem * 7 + 3); g2.semeia(sem * 13 + 5); tipo = q.tipo.load(); c1.prepara(44); c2.prepara(16); cc.prepara(8); }
	void gera(float *out, int n) { for (int d = 0; d < n; d += 256) pedaco(out + d, std::min(n - d, 256)); }
private:
	float troca = 1; /* peça trocada com o motor ligado: some em 12 ms, troca no silêncio e volta */
	void pedaco(float *out, int n) {
		const bool muda = ver != q.versao.load(std::memory_order_acquire);
		if (muda && (pri || troca < .01f) && q.tranca.try_lock()) { ver = q.versao.load(); V1 = R1; V2 = R2; Vc = Rc; B = q.banco; R1 = tipo == 0 ? q.esc : q.adm; R2 = q.blo; Rc = q.cab; fase = q.fase; q.tranca.unlock(); }
		float al[A_N]; for (int i = 0; i < A_N; i++) { float x = q.v[i].load(std::memory_order_relaxed); al[i] = std::isfinite(x) ? x : 0.f; if (pri) s[i] = al[i]; } pri = false; const float k = cf(22.f), kr = cf(9.f);
		uint32_t w = q.eco_w.load(std::memory_order_relaxed);
		for (int j = 0; j < n; j++) {
			for (int i = 0; i < A_N; i++) s[i] += (al[i] - s[i]) * k; (void)kr;
			float y = tipo == 0 ? escape() : tipo == 1 ? cofre() : transmissao();
			// de fora: pressão a 1 m. De dentro: passa pela carroceria, com o vidro aberto deixando entrar o agudo
			y = mesa(y); { float ab = std::fabs(y); env += (ab - env) * (ab > env ? .0012f : .00005f); gan += (std::fmin(std::pow((env + .0006f) / .16f, -.58f), 14.f) - gan) * .01f; }
			if (tipo == 1) { float fe = 1.f - s[A_CAPO]; if (fe > .01f) y = y * (1.f - fe) + fe * (cap.p(y, cf(1500.f)) * .62f + y * .16f); }
			{ float x = y * gan * s[A_NIVEL]; q.eco[w++ & 65535] = x > 1.f ? 1.f : x < -1.f ? -1.f : x; } float c = s[A_CABINE]; float dentro = c > .002f ? cc.passa(y, Rc.get()) : cc.passa(0, nullptr); if (c > .002f) { float ja = jan.p(y, cf(2600.f)); y = y * (1.f - c) + c * (dentro * 2.6f + ja * .32f * s[A_JANELA]); }
			// o ouvido e o alto-falante não têm a faixa de um carro real: aproxima o fraco do forte, devagar, sem mudar o timbre
			y = std::tanh(y * gan * 1.35f + .06f) * .741f - .0444f; y = (y - (dc.p(y, cf(18.f)))) * s[A_NIVEL]; if (!std::isfinite(y)) { y = 0; pri = true; env = 0; } troca += ((muda ? 0.f : 1.f) - troca) * (muda ? .008f : .0012f); out[j] = y * troca;
		}
		q.eco_w.store(w, std::memory_order_release);
	}
};
} // namespace som
