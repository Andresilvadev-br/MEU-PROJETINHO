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
	P_STONES, P_GRIT, P_WET, P_BRAKE, P_SHIFT, P_REVERSE,
	P_CYL_L, P_UNEVEN, P_SPREAD, P_TURBINE, P_RASP, P_CH1, P_CH2, P_HISS, P_HONK, P_HONK_Q, P_SHAKE1, P_SHAKE2, P_INJ, P_BLOCK, P_BOOM, P_SLIP_SIDE, P_ABS, P_COUNT
};

inline const char *const PARAM_NAMES[P_COUNT] = {
	"rpm", "load", "throttle", "map", "boost", "turbo_w", "blowoff", "misfire", "knock", "firing", "starter", "wear", "cold",
	"cylinders", "pipe_len", "runner_len", "muffler_cut", "muffler_dry", "bore", "pops", "intake", "whine", "flutter",
	"cabin", "speed", "slip", "roller", "wind", "gear_whine", "fan", "level",
	"stones", "grit", "wet", "brake", "shift", "reverse",
	"cyl_l", "uneven", "spread", "turbine", "rasp", "ch1", "ch2", "hiss", "honk", "honk_q", "shake1", "shake2", "inj", "block", "boom", "slip_side", "abs"
};

struct Shared {
	std::atomic<float> v[P_COUNT];
	std::atomic<float> offs[8]; // fração do ciclo de 720 graus em que cada cilindro acende
	std::atomic<int> kind{ 0 }; // 0 escape, 1 cofre do motor, 2 rodagem e rolos
	Shared() {
		for (auto &x : v) x.store(0.f);
		for (int i = 0; i < 8; i++) offs[i].store(float(i) / 3.f);
		v[P_CYLINDERS] = 3; v[P_PIPE_LEN] = 3.4f; v[P_RUNNER_LEN] = .38f; v[P_MUFFLER_CUT] = 420; v[P_MUFFLER_DRY] = .1f; v[P_BORE] = 1; v[P_INTAKE] = .4f; v[P_WHINE] = .5f; v[P_LEVEL] = 1; v[P_MAP] = 1;
		v[P_CYL_L] = .4f; v[P_UNEVEN] = .1f; v[P_SPREAD] = .1f; v[P_CH1] = 240; v[P_CH2] = 560; v[P_HISS] = .4f; v[P_HONK] = 260; v[P_HONK_Q] = 2; v[P_INJ] = .5f; v[P_BLOCK] = 1; v[P_BOOM] = 74;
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

// Borracha arrastando: os blocos da banda grudam e soltam centenas de vezes por segundo, cada vez de um jeito. Nunca é uma nota só.
struct Tyre {
	float ph = 0, amp = 1, rj = 0, gate = 0, gt = 0, fo = 0, ft = 0; Svf m1, m2, m3, m4, rub;
	float run(Rng &r, float frear, float lado, float v, float det, float seco, float sr) {
		float a = std::fmin(frear + lado, 1.2f); if (a < .01f) return 0;
		if (r.uni() < 17.f / sr) { gt = r.uni(); ft = r.bi(); }
		gate += (gt - gate) * 70.f / sr; fo += (ft - fo) * 38.f / sr;
		float canta = std::fmin(.10f + .85f * lado, .9f) * (.25f + .95f * gate) * seco;
		float f = det * (540.f + 170.f * std::fmin(lado, 1.f) + 4.f * std::fmin(v, 40.f)) * (1.f + .075f * fo);
		ph += f * (1.f + .22f * rj) / sr; if (ph >= 1.f) { ph -= 1.f; amp = .45f + .9f * r.uni(); rj = r.bi(); }
		float serra = ((ph < .8f ? ph / .8f : (1.f - ph) / .2f) * 2.f - 1.f) * amp, n = r.bi(), x = serra * canta + n * (.42f + .30f * std::fmin(frear, 1.f));
		m1.run(x, 690.f * det, 3.2f, sr); m2.run(x, 1130.f * det, 4.f, sr); m3.run(x, 1790.f * det, 3.4f, sr); m4.run(x, 3100.f * det, 1.6f, sr); rub.run(n, 300.f + 3.f * v, .8f, sr);
		float y = m1.bp * .30f + m2.bp * .19f * (.4f + .6f * seco) + m3.bp * .11f * seco + m4.bp * .10f + rub.bp * .34f * std::fmin(frear, 1.f);
		return y * std::pow(a, .8f) * (1.f + .6f * std::fmin(frear * 2.f, 1.f)) * std::fmin(v / 5.f, 1.f);
	}
};

class Synth {
	float sr = 48000; float s[P_COUNT] = {}; bool first = true; Rng rng;
	double cyc = 0; float t_ev[8], a_ev[8], k_ev[8]; bool fired[8] = {}; float jit[8];
	Delay runner[8], pipe, cabin_d; OnePole turb1, turb2, refl, muf1, muf2, dc, cab1, cab2, cabdc, wl; Svf turbw, bov, knk, plen, tick, boom, rol1, rol2, windf, st1, st2, gr1, wet1, brk1, brk2, clk, ch1, ch2, ch3, hs, in1, in2, bk1, bk2, bk3, boom2; Tyre ty1, ty2; OnePole fls, sh1, sh2; float ycb = 0, ph_abs = 0, gate_abs = 1;
	float ph_t = 0, ph_a = 0, ph_s = 0, ph_g = 0, ph_f = 0, ph_r = 0, pop_t = 1, pop_a = 0, bov_env = 0, flut = 0, tick_t = 1, tick_a = 0, wob = 0, bear_t = 1, ph_c = 0, ph_b = 0, ph_h = 0, shf = 0, shf_old = 0; int turn = 0;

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
		static const float U[8] = { .25f, -.70f, .55f, -.15f, .4f, -.5f, .1f, -.3f }, V[8] = { -1.f, .30f, 1.f, -.45f, .6f, -.8f, .1f, .8f }; // nenhum cilindro é igual ao vizinho
		int n = int(s[P_CYLINDERS] + .5f); n = n < 1 ? 1 : n > 8 ? 8 : n; float dt = 1.f / sr, rpm = std::fmax(s[P_RPM], 30.f), bore = s[P_BORE], load = s[P_LOAD]; crank(q);
		float tau = .00036f + .00075f * s[P_CYL_L] + .12f / rpm, len180 = 30.f / rpm, sum = 0, flow = 0; // cilindro maior, golpe mais longo e mais grave
		for (int i = 0; i < n; i++) {
			float t = t_ev[i]; t_ev[i] += dt; float x = t / tau; float p = x < 14.f ? x * std::exp(1.f - x) : 0.f; // descarga
			if (t < len180) p += (.10f + .12f * load) * std::sin(3.14159f * t / len180); // pistão expulsando o gás
			p *= a_ev[i] * (1.f + s[P_UNEVEN] * U[i]); flow += p; runner[i].push(p); sum += runner[i].at(s[P_RUNNER_LEN] * (1.f + s[P_SPREAD] * V[i]) / 560.f * sr);
		}
		// turbina: come o agudo e alisa os pulsos. Aspirado não tem, e o coletor conversa direto com o tubo
		float tc = 7500.f * std::pow(.105f, s[P_TURBINE] * (1.f - .45f * bore)); float x = turb2.lp(turb1.lp(sum, coef(tc, sr)), coef(tc * 1.6f, sr));
		// estalos: mistura não queimada acende no tubo quando o pedal é solto em giro alto
		float over = std::fmax(0.f, (rpm - 2600.f) / 3000.f) * std::fmax(0.f, .25f - load) * 4.f * (1.f - s[P_THROTTLE]) * s[P_POPS];
		if (over > .02f && rng.uni() < over * 8.f * dt) { pop_t = 0; pop_a = .35f + .8f * rng.uni(); }
		if (pop_t < .05f) { float e = std::exp(-pop_t * 190.f); x += pop_a * e * (1.4f * std::sin(6.2831853f * 95.f * pop_t) + 1.6f * rng.bi()); pop_t += dt; }
		// tubo: onda vai, reflete na saída aberta com sinal trocado e volta. Pulso forte anda mais depressa e empina: é daí que vem o rasgado
		float D = s[P_PIPE_LEN] / 490.f * sr; float back = refl.lp(pipe.at(2.f * D), coef(700.f + 1200.f * bore, sr)); pipe.push(x - (.50f + .16f * bore) * back);
		float y = pipe.at(D - s[P_RASP] * .00042f * sr * std::tanh(1.4f * ycb)); ycb = y;
		// gás passando: chiado que pulsa junto com a combustão
		float fl = fls.lp(std::fmax(flow, 0.f), coef(55.f, sr)); hs.run(rng.bi(), 620.f + 1500.f * std::fmin(load, 1.f) * (.5f + .5f * bore) + .10f * rpm, .75f, sr);
		float sopro = hs.bp * s[P_HISS] * (.55f * fl + .45f * std::fmax(flow, 0.f)) * (.25f + .75f * load);
		// abafador: duas câmaras de tamanho próprio de cada carro, mais o que passa direto
		float cut = s[P_MUFFLER_CUT], dry = s[P_MUFFLER_DRY]; float w = muf2.lp(muf1.lp(y, coef(cut, sr)), coef(cut * 1.7f, sr));
		ch1.run(y, s[P_CH1], 3.2f, sr); ch2.run(y, s[P_CH2], 4.2f, sr); ch3.run(y, s[P_CH1] * 2.63f + s[P_CH2] * .9f, 3.f, sr);
		float z = .80f * w + (.24f * ch1.bp + .125f * ch2.bp + .07f * ch3.bp) * (1.f - .45f * bore) + (dry + .05f) * 1.35f * y + sopro * (.35f + .9f * bore + dry);
		z -= dc.lp(z, coef(22.f, sr)); float ar = z - sh1.lp(z, coef(330.f, sr)); ar = sh2.lp(ar, coef(3200.f, sr)); z = .62f * z + 1.55f * ar; // a boca do tubo joga no ar a variação da vazão: o agudo sai mais fácil que o grave
		return std::tanh(z * 1.35f / (1.f + 1.5f * dry)) * .78f;
	}

	float bay(const Shared &q) {
		float dt = 1.f / sr, rpm = s[P_RPM], out = 0; int hit = crank(q); int n = int(s[P_CYLINDERS] + .5f); n = n < 1 ? 1 : n > 8 ? 8 : n; float r01 = std::fmin(rpm / 6500.f, 1.2f), sum = 0;
		float len = 32.f / std::fmax(rpm, 60.f), comb = 0;
		for (int i = 0; i < n; i++) { float t = t_ev[i]; t_ev[i] += dt; if (t < len) sum += std::sin(3.14159f * t / len) * (.25f + .75f * s[P_THROTTLE]) * s[P_MAP]; float x = t / .0011f; if (x < 12.f) comb += k_ev[i] * a_ev[i] * x * std::exp(1.f - x); }
		// admissão: a caixa de ar de cada carro ronca numa nota própria. No aspirado, com o pé embaixo, é o som mais forte do motor
		float hq = s[P_HONK_Q]; in1.run(sum, s[P_HONK], hq, sr); in2.run(sum + .5f * rng.bi() * std::fmax(sum, 0.f), s[P_HONK] * 2.35f, hq * 1.2f, sr); plen.run(rng.bi() * std::fmax(sum, 0.f), 1150.f + 900.f * r01, .8f, sr);
		out += (in1.bp / hq * 1.5f + in2.bp / hq * 2.1f * r01 + plen.bp * .62f * r01) * s[P_INTAKE] * (.06f + .94f * s[P_THROTTLE]) * (.45f + .75f * r01);
		// o motor balança nos coxins: o de três cilindros gangorra uma vez por volta; o de quatro treme duas vezes, e cresce com o giro
		out += .16f * s[P_SHAKE1] * std::sin(12.566371f * float(cyc)) * (.35f + .65f * s[P_LOAD]) * (.55f + .45f * r01) + .15f * s[P_SHAKE2] * std::sin(25.132741f * float(cyc) + .6f) * r01 * r01;
		{ float B = s[P_BLOCK], ex = comb + .085f * rng.bi() * r01 * (.5f + r01); bk1.run(ex, 560.f * B, 1.8f, sr); bk2.run(ex, 1240.f * B, 3.f, sr); bk3.run(ex, 2350.f * B, 3.5f, sr); // bloco vibrando nos modos dele
			out += (.13f * comb + .17f * bk1.bp + .085f * bk2.bp + .05f * bk3.bp) * (.8f + .5f * s[P_COLD]); }
		if (hit >= 0) { tick_t = 0; tick_a = (.5f + .5f * rng.uni()) * (.5f + .5f * s[P_FIRING]); } // injetor direto e válvulas
		float cl = 0; if (tick_t < .006f) { cl = tick_a * std::exp(-tick_t * 1500.f) * rng.bi(); tick_t += dt; } tick.run(cl, 3700.f * s[P_BLOCK], 2.2f, sr); out += tick.bp * (.05f + .34f * s[P_INJ] + .25f * s[P_COLD]);
		if (hit == 0 && s[P_WEAR] > .02f) bear_t = 0; if (bear_t < .05f) { out += s[P_WEAR] * .8f * std::exp(-bear_t * 120.f) * std::sin(6.2831853f * 170.f * bear_t); bear_t += dt; } // batida de biela
		if (hit >= 0 && s[P_KNOCK] > .01f) k_ev[hit] = 1.f; knk.run(hit >= 0 ? s[P_KNOCK] * 9.f * (.4f + .6f * rng.uni()) : 0.f, 6400.f, 26.f, sr); out += knk.bp * .9f; // detonação metálica
		float a1 = wrap(ph_a, rpm / 60.f * 21.f, sr); out += a1 * .010f * std::fmin(r01 * 2.f, 1.f); // alternador e correia
		// turbina: assobio do eixo e sopro de ar
		float sh = s[P_TURBO_W] / 6.2831853f, tn = std::fmin(s[P_TURBO_W] / 21000.f, 1.2f); float wh = wrap(ph_t, std::fmin(sh * 1.0f, 9000.f), sr); wob += (rng.bi() - wob) * .002f; out += wh * (1.f + 3.f * wob) * .11f * tn * tn * s[P_WHINE] * (.5f + 1.6f * s[P_WHINE]);
		turbw.run(rng.bi(), 900.f + 5200.f * tn, 1.6f, sr); out += turbw.bp * .24f * tn * tn * (.25f + .75f * s[P_THROTTLE]) * (.15f + 1.05f * s[P_WHINE]);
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
		rol1.run(n, 90.f + 5.f * v, .9f, sr); rol2.run(n, 620.f + 9.f * v, .8f, sr); out += (rol1.lp * .5f + rol2.bp * .20f) * g * 2.4f; // pneu rolando
		if (s[P_ROLLER] > .01f) { float h = wrap(ph_r, v / (6.2831853f * .17f) * 36.f, sr); out += s[P_ROLLER] * g * (.05f * h + .35f * rol1.bp); } // estrias do rolo
		windf.run(rng.bi(), 380.f + 14.f * v, .6f, sr); out += windf.bp * s[P_WIND] * g * g * .35f;
		// pneu arrastando: dois eixos, cada um com a sua borracha. Freando raspa; de lado canta. Molhado só chia
		{ float seco = 1.f - .85f * std::fmin(s[P_WET], 1.f), pulso = 1.f; if (s[P_ABS] > .02f) { ph_abs += 13.f / sr; if (ph_abs >= 1.f) ph_abs -= 1.f; pulso = 1.f - s[P_ABS] * .75f * (ph_abs < .45f ? 1.f : 0.f); clk.run((ph_abs < .06f ? 1.f : 0.f) * (.6f + .8f * rng.uni()), 130.f, 1.5f, sr); out += clk.bp * .10f * s[P_ABS]; }
			gate_abs += (pulso - gate_abs) * 160.f / sr; float b = s[P_SLIP] * gate_abs, l = s[P_SLIP_SIDE];
			out += .62f * ty1.run(rng, b, l, v, 1.f, seco, sr) + .42f * ty2.run(rng, b * .7f, l * .8f, v, .83f, seco, sr); }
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
			float c = s[P_CABIN]; if (c > .002f) { float hz = (kind == 0 ? 300.f : kind == 1 ? 620.f : 360.f) * std::pow(28.f, 1.f - c); float m = cab2.lp(cab1.lp(y, coef(hz, sr)), coef(hz * 2.2f, sr)); float bf = s[P_BOOM]; boom.run(y, bf, 1.6f, sr); boom2.run(y, bf * 1.83f, 2.2f, sr);
				y = m * (1.f - .25f * c) + (kind == 0 ? .10f : kind == 1 ? .15f : .07f) * c * y + (boom.bp * .24f + boom2.bp * .10f) * c * (kind == 0 ? 1.f : .4f); }
			y *= s[P_LEVEL]; if (!std::isfinite(y)) { y = 0; first = true; } out[j] = y;
		}
	}
};
} // namespace projetinho
