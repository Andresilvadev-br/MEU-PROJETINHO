// Projetinho Sound — síntese física simplificada de motor, sem amostras gravadas.
// Cada combustão gera um pulso de pressão que percorre dutos, turbina, tubo e abafador.
#pragma once
#include <atomic>
#include <cmath>
#include <cstdint>
#include <vector>

namespace projetinho {

enum Param {
	P_RPM, P_LOAD, P_THROTTLE, P_MAP, P_BOOST, P_TURBO_W, P_BLOWOFF, P_MISFIRE, P_KNOCK, P_FIRING, P_STARTER, P_WEAR, P_COLD,
	P_CYLINDERS, P_PIPE_LEN, P_RUNNER_LEN, P_MUFFLER_CUT, P_MUFFLER_DRY, P_BORE, P_POPS, P_INTAKE, P_WHINE, P_FLUTTER,
	P_CABIN, P_SPEED, P_SLIP, P_ROLLER, P_WIND, P_GEAR_WHINE, P_FAN, P_LEVEL,
	P_STONES, P_GRIT, P_WET, P_BRAKE, P_SHIFT, P_REVERSE, P_COUNT
};

inline const char *const PARAM_NAMES[P_COUNT] = {
	"rpm", "load", "throttle", "map", "boost", "turbo_w", "blowoff", "misfire", "knock", "firing", "starter", "wear", "cold",
	"cylinders", "pipe_len", "runner_len", "muffler_cut", "muffler_dry", "bore", "pops", "intake", "whine", "flutter",
	"cabin", "speed", "slip", "roller", "wind", "gear_whine", "fan", "level",
	"stones", "grit", "wet", "brake", "shift", "reverse"
};

struct Shared {
	std::atomic<float> v[P_COUNT];
	std::atomic<float> offs[8]; // fração do ciclo de 720 graus em que cada cilindro acende
	std::atomic<int> kind{ 0 }; // 0 escape, 1 cofre do motor, 2 rodagem e rolos
	Shared() {
		for (auto &x : v) x.store(0.f);
		for (int i = 0; i < 8; i++) offs[i].store(float(i) / 3.f);
		v[P_CYLINDERS] = 3; v[P_PIPE_LEN] = 3.4f; v[P_RUNNER_LEN] = .38f; v[P_MUFFLER_CUT] = 420; v[P_MUFFLER_DRY] = .1f; v[P_BORE] = 1; v[P_INTAKE] = .4f; v[P_WHINE] = .5f; v[P_LEVEL] = 1; v[P_MAP] = 1;
	}
};

struct Rng { uint32_t s = 0x9E3779B9u; float uni() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return float(s) * 2.3283064e-10f; } float bi() { return uni() * 2.f - 1.f; } };
struct OnePole { float z = 0; float lp(float x, float a) { z += a * (x - z); return z; } };
inline float coef(float hz, float sr) { return 1.f - std::exp(-6.2831853f * std::fmin(hz, sr * .45f) / sr); }

struct Svf { // filtro de estado variável, estável com modulação
	float a = 0, b = 0;
	float bp = 0, lp = 0, hp = 0;
	void run(float x, float hz, float q, float sr) {
		float g = std::tan(3.14159265f * std::fmin(hz, sr * .45f) / sr), k = 1.f / q, d = 1.f / (1.f + g * (g + k));
		hp = (x - (k + g) * a - b) * d; bp = a + g * hp; a = bp + g * hp; lp = b + g * bp; b = lp + g * bp;
	}
};

struct Delay {
	std::vector<float> m; int w = 0;
	void size(int n) { m.assign(n, 0.f); w = 0; }
	void push(float x) { m[w] = x; if (++w >= int(m.size())) w = 0; }
	float at(float d) const {
		int n = int(m.size()); d = std::fmin(std::fmax(d, 1.f), float(n - 2)); int i = int(d); float f = d - i;
		int p = w - i; if (p < 0) p += n; int q = p - 1; if (q < 0) q += n; return m[p] * (1.f - f) + m[q] * f;
	}
};

class Synth {
	float sr = 48000; float s[P_COUNT] = {}; bool first = true; Rng rng;
	double cyc = 0; float t_ev[8], a_ev[8], k_ev[8]; bool fired[8] = {}; float jit[8];
	Delay runner[8], pipe, cabin_d; OnePole turb1, turb2, refl, muf1, muf2, dc, cab1, cab2, cabdc, nlp, rlp, nz1, wl; Svf body1, body2, tail, turbw, bov, knk, plen, tick, boom, rol1, rol2, sq1, sq2, windf, mech, st1, st2, gr1, wet1, brk1, brk2, clk;
	float ph_t = 0, ph_a = 0, ph_s = 0, ph_g = 0, ph_f = 0, ph_r = 0, ph_sq = 0, pop_t = 1, pop_a = 0, bov_env = 0, flut = 0, tick_t = 1, tick_a = 0, wob = 0, bear_t = 1, ph_c = 0, ph_b = 0, ph_h = 0, shf = 0, shf_old = 0; int turn = 0;

	static float wrap(float &p, float hz, float sr) { p += hz / sr; if (p >= 1.f) p -= std::floor(p); return std::sin(6.2831853f * p); }

	// avança o virabrequim; devolve o índice do cilindro que acendeu neste instante, ou -1
	int crank(const Shared &q) {
		int n = int(s[P_CYLINDERS] + .5f); n = n < 1 ? 1 : n > 8 ? 8 : n; int hit = -1; double old = cyc; cyc += double(s[P_RPM]) / 120.0 / sr;
		if (cyc >= 1.0) { cyc -= 1.0; turn++; }
		for (int i = 0; i < n; i++) {
			double o = q.offs[i].load(std::memory_order_relaxed) + jit[i]; if (o >= 1.0) o -= 1.0;
			bool hitn = old <= cyc ? (old < o && cyc >= o) : (o > old || o <= cyc);
			if (hitn) {
				hit = i; float burn = s[P_FIRING] * (rng.uni() < s[P_MISFIRE] ? .08f : 1.f); float charge = s[P_MAP] * (.22f + .78f * s[P_LOAD]);
				a_ev[i] = (.10f * s[P_MAP] + burn * charge) * (1.f + (.05f + .10f * (1.f - s[P_LOAD]) * s[P_FIRING]) * rng.bi()); t_ev[i] = 0; k_ev[i] = burn; jit[i] = .0012f * rng.bi() * (1.f - .7f * s[P_LOAD]);
			}
		}
		return hit;
	}

	float exhaust(const Shared &q) {
		int n = int(s[P_CYLINDERS] + .5f); n = n < 1 ? 1 : n > 8 ? 8 : n; float dt = 1.f / sr, rpm = std::fmax(s[P_RPM], 30.f); crank(q);
		float tau = .00055f + .9f / rpm * .25f, len180 = 30.f / rpm, sum = 0, flow = 0;
		for (int i = 0; i < n; i++) {
			float t = t_ev[i]; t_ev[i] += dt; float x = t / tau; float p = x < 14.f ? x * std::exp(1.f - x) : 0.f; // descarga
			if (t < len180) p += .16f * std::sin(3.14159f * t / len180); // pistão expulsando o gás
			p *= a_ev[i]; flow += p; runner[i].push(p); sum += runner[i].at((s[P_RUNNER_LEN] * (1.f + .13f * i)) / 560.f * sr);
		}
		// turbina: alisa os pulsos; tubo mais livre deixa passar mais agudo
		float tc = 900.f + 1700.f * s[P_BORE]; float x = turb2.lp(turb1.lp(sum, coef(tc, sr)), coef(tc * 1.8f, sr));
		// estalos: mistura não queimada acende no tubo quando o pedal é solto em giro alto
		float over = std::fmax(0.f, (rpm - 2600.f) / 3000.f) * std::fmax(0.f, .25f - s[P_LOAD]) * 4.f * (1.f - s[P_THROTTLE]) * s[P_POPS];
		if (over > .02f && rng.uni() < over * 8.f * dt) { pop_t = 0; pop_a = .35f + .8f * rng.uni(); }
		if (pop_t < .05f) { float e = std::exp(-pop_t * 190.f); x += pop_a * e * (1.4f * std::sin(6.2831853f * 95.f * pop_t) + 1.6f * rng.bi()); pop_t += dt; }
		x += .22f * rng.bi() * std::pow(std::fmax(flow, 0.f), 1.4f) * (.35f + .65f * s[P_BORE]);
		// tubo: onda vai, reflete na saída aberta com sinal trocado e volta
		float D = s[P_PIPE_LEN] / 470.f * sr; float back = refl.lp(pipe.at(2.f * D), coef(620.f + 900.f * s[P_BORE], sr)); float in = x - (.52f + .16f * s[P_BORE]) * back; pipe.push(in); float y = pipe.at(D);
		float cut = s[P_MUFFLER_CUT]; float w = muf2.lp(muf1.lp(y, coef(cut, sr)), coef(cut * 1.5f, sr)); w += s[P_MUFFLER_DRY] * y;
		body1.run(w, 92.f + 14.f * s[P_BORE], 1.6f, sr); body2.run(w, 285.f, 1.3f, sr); float z = w + .55f * body1.bp + .38f * body2.bp;
		tail.run(z, 1500.f, .8f, sr); z += .25f * tail.bp; z -= dc.lp(z, coef(24.f, sr)); return std::tanh(z * 1.15f) * .8f;
	}

	float bay(const Shared &q) {
		float dt = 1.f / sr, rpm = s[P_RPM], out = 0; int hit = crank(q); int n = int(s[P_CYLINDERS] + .5f); n = n < 1 ? 1 : n > 8 ? 8 : n; float r01 = std::fmin(rpm / 6500.f, 1.2f), sum = 0;
		float len = 32.f / std::fmax(rpm, 60.f), comb = 0;
		for (int i = 0; i < n; i++) { float t = t_ev[i]; t_ev[i] += dt; if (t < len) sum += std::sin(3.14159f * t / len) * (.25f + .75f * s[P_THROTTLE]) * s[P_MAP]; float x = t / .0011f; if (x < 12.f) comb += k_ev[i] * a_ev[i] * x * std::exp(1.f - x); }
		plen.run(sum, 210.f + 60.f * s[P_INTAKE], 2.4f, sr); float suck = (plen.bp * 1.0f + .22f * rng.bi() * std::fmax(sum, 0.f)); out += suck * s[P_INTAKE] * (.10f + .90f * s[P_THROTTLE]) * .55f; // admissão
		mech.run(comb + .06f * rng.bi() * r01, 640.f, 1.1f, sr); out += (.20f * comb + .30f * mech.bp) * (.8f + .5f * s[P_COLD]); // bloco vibrando
		if (hit >= 0) { tick_t = 0; tick_a = (.5f + .5f * rng.uni()) * (.5f + .5f * s[P_FIRING]); } // injetor direto e válvulas
		float cl = 0; if (tick_t < .006f) { cl = tick_a * std::exp(-tick_t * 1500.f) * rng.bi(); tick_t += dt; } tick.run(cl, 3900.f, 2.2f, sr); out += tick.bp * (.16f + .25f * s[P_COLD]);
		if (hit == 0 && s[P_WEAR] > .02f) bear_t = 0; if (bear_t < .05f) { out += s[P_WEAR] * .8f * std::exp(-bear_t * 120.f) * std::sin(6.2831853f * 170.f * bear_t); bear_t += dt; } // batida de biela
		if (hit >= 0 && s[P_KNOCK] > .01f) k_ev[hit] = 1.f; knk.run(hit >= 0 ? s[P_KNOCK] * 9.f * (.4f + .6f * rng.uni()) : 0.f, 6400.f, 26.f, sr); out += knk.bp * .9f; // detonação metálica
		float a1 = wrap(ph_a, rpm / 60.f * 21.f, sr); out += a1 * .010f * std::fmin(r01 * 2.f, 1.f); // alternador e correia
		// turbina: assobio do eixo e sopro de ar
		float sh = s[P_TURBO_W] / 6.2831853f, tn = std::fmin(s[P_TURBO_W] / 21000.f, 1.2f); float wh = wrap(ph_t, std::fmin(sh * 1.0f, 9000.f), sr); wob += (rng.bi() - wob) * .002f; out += wh * (1.f + 3.f * wob) * .085f * tn * tn * s[P_WHINE];
		turbw.run(rng.bi(), 900.f + 5200.f * tn, 1.6f, sr); out += turbw.bp * .13f * tn * tn * (.25f + .75f * s[P_THROTTLE]) * (.35f + .65f * s[P_WHINE]);
		// alívio de pressão e retorno pelo compressor
		bov_env += (s[P_BLOWOFF] - bov_env) * (s[P_BLOWOFF] > bov_env ? .004f : .00022f); if (bov_env > .001f) {
			bov.run(rng.bi(), 1300.f + 2600.f * bov_env, 1.1f, sr); float fl = 1.f; if (s[P_FLUTTER] > .01f) { flut += (24.f + 16.f * bov_env) * dt; flut -= std::floor(flut); fl = 1.f - s[P_FLUTTER] * (flut < .5f ? 0.f : .95f); } out += bov.bp * bov_env * .62f * fl * (.35f + .65f * s[P_INTAKE]); }
		// motor de partida: engrenamento que cede a cada compressão
		if (s[P_STARTER] > .01f) { float comp = .75f + .25f * std::cos(6.2831853f * float(cyc) * n); float hz = rpm / 60.f * 118.f * comp + 60.f; float g = wrap(ph_s, hz, sr); out += s[P_STARTER] * (.10f * g + .07f * (g > 0 ? 1.f : -1.f) * comp + .05f * rng.bi() * comp); }
		{ float v = std::fabs(s[P_SPEED]), pull = .45f + .55f * s[P_LOAD]; // engrenagens: o tom sobe com a velocidade e engrossa com a carga; a ré tem dente reto e canta mais
			float w1 = wrap(ph_g, v * 33.f, sr); out += w1 * (.022f * pull * s[P_GEAR_WHINE] * std::fmin(v / 15.f, 1.f) + .10f * s[P_REVERSE] * std::fmin(v / 3.f, 1.f));
			if (s[P_REVERSE] > .01f) out += wrap(ph_h, v * 66.f, sr) * .05f * s[P_REVERSE] * std::fmin(v / 3.f, 1.f); }
		// troca de marcha: baque surdo do conjunto nos coxins
		if (s[P_SHIFT] > .35f && shf_old <= .35f) shf = 1.f; shf_old = s[P_SHIFT]; clk.run(shf * (1.f + .3f * rng.bi()), 78.f, 2.6f, sr); shf *= 1.f - 260.f / sr; out += clk.bp * .30f;
		if (s[P_FAN] > .01f) { out += s[P_FAN] * (.022f * wrap(ph_f, 172.f * (.4f + .6f * s[P_FAN]), sr) + .035f * wl.lp(rng.bi(), .10f)); } // eletroventilador
		out -= dc.lp(out, coef(30.f, sr)); return std::tanh(out * 1.5f) * .75f;
	}

	float road() {
		float v = std::fabs(s[P_SPEED]), out = 0, n = rng.bi(); float g = std::fmin(v / 40.f, 1.3f);
		rol1.run(n, 90.f + 5.f * v, .9f, sr); rol2.run(n, 620.f + 9.f * v, .8f, sr); out += (rol1.lp * .5f + rol2.bp * .20f) * g * 1.7f; // pneu rolando
		if (s[P_ROLLER] > .01f) { float h = wrap(ph_r, v / (6.2831853f * .17f) * 36.f, sr); out += s[P_ROLLER] * g * (.05f * h + .35f * rol1.bp); } // estrias do rolo
		windf.run(rng.bi(), 380.f + 14.f * v, .6f, sr); out += windf.bp * s[P_WIND] * g * g * .35f;
		if (s[P_SLIP] > .02f) { float f = 640.f + 240.f * s[P_SLIP] + 60.f * nz1.lp(rng.bi(), .002f) * 20.f; float q1 = wrap(ph_sq, f, sr); sq1.run(q1 + .5f * rng.bi(), f * 1.5f, 5.f, sr); out += std::fmin(s[P_SLIP], 1.f) * (.16f * q1 + .12f * sq1.bp); } // pneu cantando
		// paralelepípedo: uma pancada por pedra, cada uma de um jeito
		if (s[P_STONES] > .02f && v > .3f) { ph_c += v / .30f / sr; float hitc = 0; if (ph_c >= 1.f) { ph_c -= std::floor(ph_c); hitc = (.45f + .75f * rng.uni()) * std::fmin(.35f + v / 9.f, 1.5f); }
			st1.run(hitc * 26.f, 88.f, 2.4f, sr); st2.run(hitc * 14.f + n * .10f * g, 270.f, 1.6f, sr); out += s[P_STONES] * (st1.bp * .42f + st2.bp * .26f); }
		// terra, areia e mato: grãos soltos batendo embaixo
		if (s[P_GRIT] > .02f && v > .3f) { float hitg = rng.uni() < (30.f + 95.f * v) / sr ? rng.bi() * (.4f + rng.uni()) : 0.f;
			gr1.run(hitg * 9.f + n * .12f, 1500.f + 28.f * v, 1.3f, sr); out += s[P_GRIT] * std::fmin(v / 9.f, 1.4f) * (gr1.bp * .15f + rol2.lp * .14f); }
		// água levantada pelos pneus
		if (s[P_WET] > .02f) { wet1.run(rng.bi(), 3300.f, .7f, sr); out += s[P_WET] * g * (wet1.hp * .10f + wet1.bp * .16f); }
		// pastilha raspando; no fim da parada, um fio de assobio
		if (s[P_BRAKE] > .02f && v > .15f) { brk1.run(rng.bi(), 980.f + 22.f * v, 1.8f, sr); out += s[P_BRAKE] * std::fmin(v / 3.f, 1.f) * brk1.bp * .045f;
			float fim = std::fmax(0.f, 1.f - std::fabs(v - 1.6f) / 1.5f) * std::fmax(0.f, s[P_BRAKE] - .15f); out += wrap(ph_b, 1870.f + 60.f * v, sr) * fim * .012f; }
		return std::tanh(out) * .8f;
	}

public:
	void prepare(float rate) { sr = rate; for (int i = 0; i < 8; i++) { runner[i].size(4096); t_ev[i] = 9; a_ev[i] = k_ev[i] = jit[i] = 0; } pipe.size(16384); }
	// gera um trecho mono
	void render(const Shared &q, float *out, int frames) {
		float tgt[P_COUNT]; for (int i = 0; i < P_COUNT; i++) { float x = q.v[i].load(std::memory_order_relaxed); tgt[i] = std::isfinite(x) ? x : 0.f; if (first) s[i] = tgt[i]; } first = false;
		int kind = q.kind.load(std::memory_order_relaxed); float k = coef(18.f, sr);
		for (int j = 0; j < frames; j++) {
			for (int i = 0; i < P_COUNT; i++) s[i] += (tgt[i] - s[i]) * k;
			float y = kind == 0 ? exhaust(q) : kind == 1 ? bay(q) : road();
			// cabine: isolamento acústico corta agudos e a carroceria ressoa nos graves
			float c = s[P_CABIN]; if (c > .002f) { float hz = (kind == 0 ? 210.f : kind == 1 ? 430.f : 340.f) * std::pow(38.f, 1.f - c); float m = cab2.lp(cab1.lp(y, coef(hz, sr)), coef(hz * 1.7f, sr)); boom.run(y, 74.f, 1.5f, sr); y = m * (1.f - .30f * c) + boom.bp * .28f * c * (kind == 0 ? 1.f : .4f); }
			y *= s[P_LEVEL]; if (!std::isfinite(y)) { y = 0; first = true; } out[j] = y;
		}
	}
};
} // namespace projetinho
