// Projetinho Som — dinâmica dos gases em uma dimensão, para gerar os sons antes do jogo.
// Dutos: equações de Euler em volumes finitos (MUSCL-Hancock com fluxo HLL). Cilindros, coletor e pleno: volumes de estado uniforme.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <random>
#include <vector>

namespace som {
constexpr float R = 287.f, PI = 3.14159265f, ATM = 101325.f;

struct Fluxo { float m = 0, q = 0, e = 0; };              // massa, quantidade de movimento e energia, por área

// Vazão de um orifício entre dois estados (positiva de a para b), com bloqueio sônico
inline float orificio(float A, float pa, float Ta, float pb, float Tb, float g) {
	bool vai = pa >= pb; float p0 = vai ? pa : pb, T0 = vai ? Ta : Tb, p1 = vai ? pb : pa; float x = std::max(p1 / p0, .001f), crit = std::pow(2.f / (g + 1.f), g / (g - 1.f)); x = std::max(x, crit);
	float y = std::pow(x, 1.f / g) * std::sqrt(std::max(0.f, 2.f * g / (g - 1.f) * (1.f - std::pow(x, (g - 1.f) / g)))); float m = A * p0 / std::sqrt(R * T0) * y; return vai ? m : -m;
}

struct Volume {                                               // coletor, pleno, carcaça da turbina
	float V = 1e-3f, m = 0, E = 0, g = 1.33f, dm = 0, dE = 0;
	void poe(float v, float p, float T, float gg) { V = v; g = gg; m = p * V / (R * T); E = p * V / (g - 1.f); }
	float p() const { return E * (g - 1.f) / V; }
	float T() const { return p() * V / (m * R); }
	void passo(float dt, float Tw, float hA) { E += dt * (dE - hA * (T() - Tw)); m += dt * dm; m = std::max(m, 1e-8f); E = std::max(E, 1e-3f); dm = dE = 0; }
};

struct Duto {
	int n = 0; float dx = .008f, A = 1e-3f, D = .035f, g = 1.33f, Tw = 700, f = .028f, h = 90;
	std::vector<float> r, q, e, u, p, sr, su, sp, fr, fq, fe;
	void poe(float L, float diam, float passo, float p0, float T0, float gg, float Tparede) {
		n = std::max(4, int(L / passo + .5f)); dx = L / n; D = diam; A = PI * D * D * .25f; g = gg; Tw = Tparede;
		for (auto *v : { &r, &q, &e, &u, &p, &sr, &su, &sp }) v->assign(n + 2, 0.f); for (auto *v : { &fr, &fq, &fe }) v->assign(n + 1, 0.f);
		for (int i = 0; i < n; i++) { r[i] = p0 / (R * T0); e[i] = p0 / (g - 1.f); p[i] = p0; }
	}
	float c(int i) const { return std::sqrt(g * p[i] / r[i]); }
	float T(int i) const { return p[i] / (r[i] * R); }
	// boca ligada a um volume parado: resolve o encontro dos dois estados. lado 0 = começo, 1 = fim
	Fluxo boca(Volume &v, int lado, float perda = 1.f) {
		int i = lado ? n - 1 : 0; float s = lado ? 1.f : -1.f, pv = v.p(), Tv = v.T(), rv = pv / (R * Tv); float ci = c(i), cv = std::sqrt(g * pv / rv), ui = u[i] * s;
		float zi = r[i] * ci, zv = rv * cv, us = (zi * ui + (p[i] - pv)) / (zi + zv), ps = (zi * pv + zv * p[i] + zi * zv * ui) / (zi + zv); us *= perda; // velocidade para fora do duto
		float rs = us > 0 ? r[i] : rv, ho = us > 0 ? g / (g - 1.f) * p[i] / r[i] + .5f * u[i] * u[i] : g / (g - 1.f) * pv / rv; Fluxo F; F.m = rs * us; F.q = ps + rs * us * us; F.e = F.m * ho;
		v.dm += F.m * A; v.dE += F.e * A; F.m *= s; F.e *= s; return F;
	}
	// extremidade com vazão imposta (válvula, turbina). m > 0 entra no duto
	Fluxo vazao(float m, float T0, int lado) {
		int i = lado ? n - 1 : 0; float s = lado ? -1.f : 1.f, ub = 0, rb = r[i], pb = p[i], ci = c(i), h0 = g / (g - 1.f) * R * T0; // s: sentido de entrada
		for (int k = 0; k < 3; k++) { ub = m / (rb * A); ub = std::clamp(ub, -.95f * ci, .95f * ci * 1.6f); pb = std::max(p[i] + r[i] * ci * (ub - u[i] * s), 2000.f); if (m > 0) { float Tb = std::max(T0 - ub * ub * (g - 1.f) / (2.f * g * R), 150.f); rb = pb / (R * Tb); } }
		if (m <= 0) h0 = g / (g - 1.f) * p[i] / r[i] + .5f * u[i] * u[i];
		Fluxo F; F.m = m / A * s; F.q = pb + rb * ub * ub; F.e = F.m * h0; return F;
	}
	// saída sem reflexão, contra uma pressão média
	Fluxo livre(float pref) {
		int i = n - 1; float ci = c(i), z = r[i] * ci, us = u[i] + (p[i] - pref) / z; us = .5f * (us + u[i]); float ps = p[i] - z * (us - u[i]); ps = std::max(ps, 5000.f); float rs = us > 0 ? r[i] : pref / (R * T(i));
		Fluxo F; F.m = rs * us; F.q = ps + rs * us * us; F.e = F.m * (g / (g - 1.f) * ps / rs + .5f * us * us); return F;
	}
	static float lim(float a, float b) { return a * b <= 0.f ? 0.f : 2.f * a * b / (a + b); }      // van Leer: não cria ondulação falsa
	void passo(float dt, const Fluxo &ini, const Fluxo &fim) {
		const float k = dt / dx, gm = g - 1.f; float *__restrict R_ = r.data(), *__restrict U = u.data(), *__restrict P = p.data();
		sr[0] = su[0] = sp[0] = sr[n - 1] = su[n - 1] = sp[n - 1] = 0;
		for (int i = 1; i < n - 1; i++) { float a, b; a = R_[i] - R_[i - 1]; b = R_[i + 1] - R_[i]; float x = a * b; sr[i] = x > 0.f ? 2.f * x / (a + b) : 0.f; a = U[i] - U[i - 1]; b = U[i + 1] - U[i]; x = a * b; su[i] = x > 0.f ? 2.f * x / (a + b) : 0.f; a = P[i] - P[i - 1]; b = P[i + 1] - P[i]; x = a * b; sp[i] = x > 0.f ? 2.f * x / (a + b) : 0.f; }
		float *__restrict SR = sr.data(), *__restrict SU = su.data(), *__restrict SP = sp.data(), *__restrict FR = fr.data(), *__restrict FQ = fq.data(), *__restrict FE = fe.data();
		for (int i = 0; i < n - 1; i++) {
			float dl = -.5f * k; auto pre = [&](int j, float lado, float &rr, float &uu, float &pp) { float dr = dl * (U[j] * SR[j] + R_[j] * SU[j]), du = dl * (U[j] * SU[j] + SP[j] / R_[j]), dp = dl * (U[j] * SP[j] + g * P[j] * SU[j]); rr = std::max(R_[j] + lado * SR[j] + dr, .01f); uu = U[j] + lado * SU[j] + du; pp = std::max(P[j] + lado * SP[j] + dp, 1000.f); };
			float ra, ua, pa, rb, ub, pb; pre(i, .5f, ra, ua, pa); pre(i + 1, -.5f, rb, ub, pb);
			float ca = std::sqrt(g * pa / ra), cb = std::sqrt(g * pb / rb), sl = std::min(std::min(ua - ca, ub - cb), 0.f), sg = std::max(std::max(ua + ca, ub + cb), 0.f), w = 1.f / (sg - sl);
			float ea = pa / gm + .5f * ra * ua * ua, eb = pb / gm + .5f * rb * ub * ub;
			FR[i + 1] = (sg * ra * ua - sl * rb * ub + sl * sg * (rb - ra)) * w; FQ[i + 1] = (sg * (ra * ua * ua + pa) - sl * (rb * ub * ub + pb) + sl * sg * (rb * ub - ra * ua)) * w; FE[i + 1] = (sg * ua * (ea + pa) - sl * ub * (eb + pb) + sl * sg * (eb - ea)) * w;
		}
		fr[0] = ini.m; fq[0] = ini.q; fe[0] = ini.e; fr[n] = fim.m; fq[n] = fim.q; fe[n] = fim.e; float *__restrict Q = q.data(), *__restrict E = e.data(); float at = f * .5f / D * dt, tr = 4.f * h / D * dt;
		for (int i = 0; i < n; i++) {
			float rr = R_[i] - k * (FR[i + 1] - FR[i]), qq = Q[i] - k * (FQ[i + 1] - FQ[i]), ee = E[i] - k * (FE[i + 1] - FE[i]); rr = std::max(rr, .01f); float uu = qq / rr; uu /= 1.f + at * std::fabs(uu); uu = std::clamp(uu, -950.f, 950.f); qq = rr * uu;
			ee -= tr * (P[i] / (rr * R) - Tw); float pp = std::clamp(gm * (ee - .5f * qq * uu), 2000.f, 2700.f * R * rr); /* gás de escape não passa de 2700 K */ ee = pp / gm + .5f * qq * uu; R_[i] = rr; Q[i] = qq; E[i] = ee; U[i] = uu; P[i] = pp;
		}
	}
};

struct Motor {                                                // ficha do motor: só geometria e regulagem
	int cil = 4; float diam = .086f, curso = .086f, biela = .144f, taxa = 10.5f; std::vector<float> fase; // fração do ciclo em que cada cilindro acende
	float ivo = -8, ivc = 220, evo = -220, evc = 8, lev_a = .0095f, lev_e = .0088f, dv_a = .033f, dv_e = .028f; int nv = 2; // graus depois do ponto morto da troca de gases
	std::vector<float> prim; float d_prim = .034f, v_col = .0006f, l_mid = .5f, d_mid = .05f; bool turbo = false; float a_turb = 4e-4f;
	std::vector<float> run; float d_run = .038f, v_pleno = .0035f, a_borb = 2e-3f; float avanco = 18, inercia = .15f; float desigual = .03f; float t_col = 900;/*DIESEL*/ bool diesel = false;/*FIM*/
};

struct Saida { std::vector<float> escape, admissao, comb; std::vector<int> marca; float imep = 0, pmax = 0, map = 0, pcol = 0, tesc = 0, wg = 0; };      // 48 kHz; marca = começo de cada ciclo

class Banco {                                                 // bancada: um motor preso numa rotação e numa pressão de coletor
	static constexpr int SOB = 4; static constexpr float FS = 48000.f * SOB; const Motor &M; std::mt19937 rg; std::normal_distribution<float> nd{ 0, 1 };
	struct Cil { float m, E, V, ang, q, ca50, dur, fase, ganho; float gas = 0; bool aceso = false; float pant = 0; float n1 = 0, n2 = 0; };
	std::vector<Cil> C; std::vector<Duto> P, A; Duto mid; Volume col, ple;
	float vol(float a) const { float r = M.curso * .5f, s = r * std::cos(a) + std::sqrt(M.biela * M.biela - r * r * std::sin(a) * std::sin(a)); float vd = PI * .25f * M.diam * M.diam; return vd * M.curso / (M.taxa - 1.f) + vd * (r + M.biela - s); }
	static float came(float g, float a, float b) { if (g <= a || g >= b) return 0; float x = std::sin(PI * (g - a) / (b - a)); return std::pow(x, 1.35f); }
public:
	Banco(const Motor &m, uint32_t semente) : M(m), rg(semente) {}
	Saida roda(float rpm, float map, bool fogo, int assenta, int grava) {
		const float dt = 1.f / FS, gq = 1.32f, ga = 1.39f; int N = M.cil; float w0 = rpm / 60.f * 2.f * PI, carga = std::min(map, 2.6f); std::uniform_real_distribution<float> un(-1, 1);/*DIESEL*/ const float carga_d = map; if (M.diesel) map = std::max(map, 1.f); /* sem borboleta: no diesel a coluna da grade é quanto combustível entra; o ar só passa de 1 com a turbina cheia *//*FIM*/
		float Tg = fogo ? 780.f + 130.f * std::min(carga, 1.5f) + .035f * rpm : 420.f; C.assign(N, {}); P.assign(N, {}); A.assign(N, {}); float vd = PI * .25f * M.diam * M.diam * M.curso;
		float pc = ATM * (M.turbo ? 1.05f + (fogo ? .55f : .1f) * map * std::min(rpm / 4000.f, 1.3f) : 1.03f + .08f * map * rpm / 6000.f);
		for (int i = 0; i < N; i++) { P[i].poe(M.prim[i], M.d_prim, .0098f, pc, Tg, gq, .72f * Tg); P[i].h = 140; A[i].poe(M.run[i], M.d_run, .0068f, map * ATM, 315, ga, 325); A[i].h = 25; auto &c = C[i]; c.fase = M.fase[i]; c.V = vol(PI); c.m = map * ATM * c.V / (R * 340.f); c.E = map * ATM * c.V / (ga - 1.f); c.ganho = 1.f + M.desigual * un(rg); }
		col.poe(M.v_col, pc, Tg, gq); ple.poe(M.v_pleno, map * ATM, 312, ga); float pmid = ATM * (1.01f + .16f * std::pow(rpm / 6000.f * std::min(carga, 2.f) * .8f, 2.f)); mid.poe(M.l_mid, M.d_mid, .0098f, pmid, Tg * .92f, gq, .62f * Tg);
		float ab = M.turbo ? M.a_borb : M.a_borb * std::clamp(map * map * rpm / 6000.f * 1.1f, .01f, 1.f), awg = 0, pinj = std::max(ATM, map * ATM * 1.04f); if (M.turbo && map < 1.f) ab = M.a_borb * std::clamp(map * map * rpm / 6000.f, .01f, 1.f);
		double cic = 0; int ciclo = 0; Saida S; std::vector<float> be, bi, bc; std::vector<int> marcas; float smap = 0, spc = 0, stc = 0; int nm = 0; float W = 0, pmax = 0; float tur = 0, tn = 0, varr = 0; float dw = 0;
		float sig_ca = fogo ? 2.f + 5.5f * std::exp(-map * 2.6f) : 0, sig_q = fogo ? .014f + .085f * std::exp(-map * 3.f) : 0; float mdot_ant = 0; size_t passos = size_t((assenta + grava) * 120.0 / rpm * FS * 1.1) + 1000;
		for (size_t t = 0; t < passos && ciclo < assenta + grava; t++) {
			float torque = 0; double ant = cic; cic += double(rpm) / 120.0 * dt * (1.0 + dw + varr);
			if (cic >= 1.0) { cic -= 1.0; ciclo++; varr = .0011f * nd(rg); float mm = smap / nm, pcm = spc / nm; if (ciclo < assenta) { float r = map * ATM / mm; ab = std::clamp(ab * std::pow(r, 1.6f), 2e-7f, M.a_borb * 1.4f); if (map >= .98f && M.turbo) pinj *= std::pow(r, .7f); float lim = ATM * (1.12f + .92f * std::max(map - 1.f, 0.f) + .16f); if (M.turbo) awg = std::clamp(awg + M.a_turb * .35f * (pcm / lim - 1.f), 0.f, M.a_turb * 1.6f); }
				S.map = mm / ATM; S.pcol = pcm / ATM; S.tesc = stc / nm; S.wg = awg / M.a_turb; smap = spc = stc = 0; nm = 0; if (ciclo >= assenta) marcas.push_back(int(be.size())); }
			bool vale = ciclo >= assenta; float scomb = 0;
			for (int i = 0; i < N; i++) {
				auto &c = C[i]; double f = cic - c.fase; f -= std::floor(f); float gr = float(f) * 720.f; // 0 = ponto morto da combustão
				float a = gr / 360.f * 2.f * PI, V = vol(a), dV = V - c.V, pcil = c.E * (gq - 1.f) / c.V, Tc = pcil * c.V / (c.m * R); if (t == 0) dV = 0;
				float gc = Tc > 900 ? 1.29f : 1.36f; (void)gc;
				double fa = ant - c.fase; fa -= std::floor(fa); if (float(fa) * 720.f < 560.f && gr >= 560.f) { // válvula de admissão já fechou: mede o ar e sorteia a queima
					float ar = c.m * (1.f - c.gas); c.ca50 = 368.f + 5.f * std::exp(-map) + 11.f * std::max(map - 1.f, 0.f) + sig_ca * nd(rg); /* pressão alta: a central atrasa a faísca, senão bate pino */ c.dur = 26.f + 16.f * std::exp(-map * 1.6f) + rpm * .0014f; float qd = fogo ? 1.f + sig_q * nd(rg) : 0; c.q = ar / 14.2f * 43.5e6f * .80f * std::max(qd, .1f) * c.ganho; (void)ar;/*DIESEL*/ if (M.diesel) { float rica = carga_d / map; c.ca50 = 367.f + 6.f * rica + .0011f * rpm + .5f * nd(rg); c.dur = 24.f + 26.f * rica + rpm * .0020f; c.q = fogo ? ar / 14.5f * 42.8e6f * .72f * std::clamp(rica, .06f, 1.f) * (1.f + .012f * nd(rg)) * c.ganho : 0.f; }/*FIM*/ }
				float dQ = 0; if (fogo) { float g2 = gr < 200 ? gr + 720.f - 360.f : gr - 360.f; g2 = gr > 360 ? gr - 720.f : gr; float ini = (c.ca50 - 360.f) - c.dur * .55f, x = (g2 - ini) / (c.dur * 1.35f); if (x > 0 && x < 1.25f) { float w = 6.9f * 3.f * x * x * std::exp(-6.9f * x * x * x); dQ = c.q * w / (c.dur * 1.35f) * 720.f * rpm / 120.f * (1.f + .10f * nd(rg) * std::min(1.f, 4.f * x)); }/*DIESEL*/ if (M.diesel) { float w0d = 0, rica = std::clamp(carga_d / map, .06f, 1.f), pre = std::clamp(.30f - .22f * rica, .07f, .30f), y = (g2 - ini - 1.f) / 5.f; if (y > 0 && y < 1) w0d = pre * PI * .5f * std::sin(PI * y) / 5.f; /* batida do diesel: a parte que se mistura antes acende de uma vez */ dQ = dQ * (1.f - pre) + c.q * w0d * 720.f * rpm / 120.f; }/*FIM*/ }
				float Aw = PI * .5f * M.diam * M.diam + 4.f * V / M.diam, hw = 130.f * std::pow(std::max(pcil / 1e5f, .3f), .8f) * std::pow(std::max(Tc, 250.f) / 1000.f, -.4f) * std::pow(rpm / 3000.f, .5f);
				// comando: ponto morto da troca em 360
				float ge = gr - 360.f; float le = came(ge, M.evo, M.evc) * M.lev_e, li = came(ge, M.ivo, M.ivc) * M.lev_a; float Ae = .70f * M.nv * std::min(PI * M.dv_e * le, .82f * PI * .25f * M.dv_e * M.dv_e), Ai = .68f * M.nv * std::min(PI * M.dv_a * li, .82f * PI * .25f * M.dv_a * M.dv_a);
				float me = 0, mi = 0; auto &pe = P[i]; auto &pa = A[i];
				if (Ae > 1e-8f) { me = orificio(Ae, pcil, Tc, pe.p[0], pe.T(0), gq); c.n1 += (nd(rg) - c.n1) * .35f; c.n2 += (c.n1 - c.n2) * .02f; me *= 1.f + .085f * (c.n1 - c.n2) * std::min(1.f, std::fabs(pcil / pe.p[0] - 1.f) * 3.f); } // jato da válvula: turbulência
				if (Ai > 1e-8f) { mi = orificio(Ai, pa.p[pa.n - 1], pa.T(pa.n - 1), pcil, Tc, ga); mi *= 1.f + .05f * nd(rg) * std::min(1.f, std::fabs(pcil / pa.p[pa.n - 1] - 1.f) * 5.f); }
				float hs = gq / (gq - 1.f) * R, Te = me > 0 ? Tc : pe.T(0), Ti = mi > 0 ? pa.T(pa.n - 1) : Tc; float gasin = mi > 0 ? 0.f : 1.f; (void)gasin;
				float mv = c.m; c.E += dt * (dQ - hw * Aw * (Tc - 430.f) - me * hs * Te + mi * hs * Ti) - pcil * dV; c.m = std::max(c.m + dt * (mi - me), 1e-7f); if (mi > 0) c.gas *= mv / (mv + dt * mi); if (gr > 60 && gr < 120) c.gas = 1.f; if (me < 0) c.gas = std::min(1.f, c.gas + dt * -me / c.m);
				c.E = std::max(c.E, .5f); c.V = V; Fluxo fe = pe.vazao(me, Tc, 0), fs = pe.boca(col, 1), fi0 = pa.boca(ple, 0), fi1 = pa.vazao(-mi, Tc, 1); pe.passo(dt, fe, fs); pa.passo(dt, fi0, fi1);
				torque += (pcil - ATM) * dV; if (vale) { pmax = std::max(pmax, pcil); scomb += (pcil - c.pant) * c.ganho; } c.pant = pcil;
			}
			W += vale ? torque : 0; { float Tq = torque / (w0 * dt); dw += dt * (Tq / (M.inercia * w0) - dw * 9.f - tur * 0); static thread_local float med = 0; med += (Tq / (M.inercia * w0) - med) * dt * 9.f; dw -= dt * med; dw = std::clamp(dw, -.05f, .05f); }
			// turbina: bocal que segura os pulsos; a válvula de escape do turbo abre um caminho paralelo
			float ps = 0; { float At = M.turbo ? M.a_turb + awg : mid.A * .78f; tn += (nd(rg) - tn) * .3f; float mt = orificio(At, col.p(), col.T(), mid.p[0], mid.T(0), gq) * (1.f + (M.turbo ? .05f : .03f) * tn); float T0 = mt > 0 ? col.T() * (M.turbo ? .93f : 1.f) : mid.T(0); col.dm -= mt; col.dE -= mt * gq / (gq - 1.f) * R * (mt > 0 ? col.T() : mid.T(0)); mid.passo(dt, mid.vazao(mt, T0, 0), mid.livre(pmid)); col.passo(dt, M.t_col * .8f, 1.2f);
				int k = mid.n / 2; ps = .5f * ((mid.p[k] - pmid) + mid.r[k] * mid.c(k) * mid.u[k]); }
			{ float mb = orificio(ab, pinj, 305, ple.p(), ple.T(), ga); mb *= 1.f + .002f * nd(rg); ple.dm += mb; ple.dE += mb * ga / (ga - 1.f) * R * (mb > 0 ? 305.f : ple.T()); ple.passo(dt, 320, .4f); smap += ple.p(); spc += col.p(); stc += col.T(); nm++; mdot_ant = mb; }
			if (vale) { be.push_back(ps); bi.push_back(mdot_ant); bc.push_back(scomb); }
		}
		marcas.push_back(int(be.size())); S.imep = W / grava / (vd * N) / 1e5f; S.pmax = pmax / 1e5f;
		// 192 kHz para 48 kHz: filtro de fase linear, sem dobrar agudos
		const int H = 48; float hc[2 * H + 1], sm = 0; for (int i = -H; i <= H; i++) { float x = i * .235f; hc[i + H] = (i ? std::sin(PI * x) / (PI * x) : 1.f) * (.54f + .46f * std::cos(PI * i / H)); sm += hc[i + H]; } for (float &x : hc) x /= sm;
		auto dez = [&](std::vector<float> &x) { std::vector<float> y(x.size() / SOB); int n = int(x.size()); double md = 0; for (float v : x) md += v; md /= n; for (size_t j = 0; j < y.size(); j++) { float s = 0; int c = int(j) * SOB; for (int i = -H; i <= H; i++) { int k = c + i; k = k < 0 ? k + n : k >= n ? k - n : k; s += hc[i + H] * (x[k] - float(md)); } y[j] = s; } return y; };
		S.escape = dez(be); S.admissao = dez(bi); S.comb = dez(bc); for (int m : marcas) S.marca.push_back(m / SOB); return S;
	}
};
} // namespace som
