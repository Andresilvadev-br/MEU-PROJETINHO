// Projetinho Som — escapamento, admissão, bloco e cabine como sistemas acústicos.
// Escape e admissão: matrizes de transferência de quatro polos, o método usado para projetar abafadores. Cada peça da oficina muda a geometria, não o volume.
#pragma once
#include "fft.h"
#include <random>
namespace som {
struct Peca { char tipo; float a = 0, b = 0, c = 0, d = 0, e = 0; };
// T tubo(compr m, diam m)   C câmara de expansão(compr, diam, tubo entra, tubo sai, diam do tubo)   L absorvente de lã(compr, diam do tubo, eficiência)   K catalisador(compr, diam, células: 0 a 1)   H ressonador(frequência, volume l, amortecimento)
struct Mat { Cx a = 1, b = 0, c = 0, d = 1; Mat operator*(const Mat &o) const { return { a * o.a + b * o.c, a * o.b + b * o.d, c * o.a + d * o.c, c * o.b + d * o.d }; } };
inline Mat tubo(float f, float L, float S, float T, float extra, float mach) {      // extra: perda em Np/m além da parede
	float rho = 353.f / T, c = 20.05f * std::sqrt(T), r = std::sqrt(S / 3.14159f), al = 5.6e-5f * std::sqrt(f) / r * std::pow(T / 293.f, .35f) + .016f * mach / r + extra; Cx k(6.2831853f * f / c, -al), kl = k * L; float Z = rho * c / S; Cx s = std::sin(kl), co = std::cos(kl), j(0, 1); return { co, j * Z * s, j * s / Z, co };
}
inline Mat ramo(Cx Y) { return { 1, 0, Y, 1 }; }
inline Mat elemento(const Peca &p, float f, float T, float mach) {
	const float pi = 3.14159265f; auto ar = [&](float d) { return pi * .25f * d * d; }; float rho = 353.f / T, c = 20.05f * std::sqrt(T); Cx j(0, 1);
	switch (p.tipo) {
		case 'T': return tubo(f, p.a, ar(p.b), T, 0, mach);
		case 'C': { float S = ar(p.e) + (ar(p.b) - ar(p.e)) * .38f, sa = std::max(S - ar(p.e), 1e-5f); /* chicanas furadas: só parte da caixa trabalha como câmara */ auto y = [&](float l) -> Cx { if (l < .005f) return 0; Cx kl(6.2831853f * f / c * l, -.05f * l * 6 - .012f); return j * std::tan(kl) * sa / (rho * c); }; float meio = std::max(p.a - p.c - p.d, .01f); return ramo(y(p.c)) * tubo(f, meio, S, T, .12f + .00022f * std::sqrt(f) * 6, 0) * ramo(y(p.d)); }
		case 'L': { float cor = c / (1.7f * p.b), x = f / 520.f, abs = p.c * x * x / (1.f + x * x) / (1.f + std::pow(f / cor, 2.f)); return tubo(f, p.a, ar(p.b), T, abs * 1.5f * 4.f / p.b / 8.686f * .55f, mach); }
		case 'K': return tubo(f, p.a, ar(p.b), T, p.c * (3.f + .11f * std::sqrt(f) * 5.f), 0) * Mat{ 1, p.c * 160.f / ar(p.b), 0, 1 };
		case 'H': { float w = 6.2831853f * f, w0 = 6.2831853f * p.a, V = p.b / 1000.f, C = V / (rho * c * c), M = 1.f / (w0 * w0 * C), Rr = p.c * w0 * M; Cx Z = Rr + j * (w * M - 1.f / (std::max(w, 1.f) * C)); return ramo(1.f / Z); }
	} return {};
}
// Resposta entre a onda que sai da turbina (Pa) e a pressão a 1 m da ponteira (Pa)
inline std::vector<float> escape(const std::vector<Peca> &P, float d_ent, float d_sai, float T0, float T1, float mach, float ref, int n = 16384) {
	std::vector<Cx> H(n); float S0 = 3.14159f * .25f * d_ent * d_ent, a = d_sai * .5f, S = 3.14159f * a * a; int N = int(P.size());
	for (int i = 1; i < n / 2; i++) {
		float f = 48000.f * i / n; Mat M; for (int k = 0; k < N; k++) M = M * elemento(P[k], f, T0 + (T1 - T0) * (k + .5f) / N, mach);
		float rho = 353.f / T1, c = 20.05f * std::sqrt(T1), ka = 6.2831853f * f / c * a; Cx zr = rho * c / S * Cx(.25f * ka * ka / (1.f + .25f * ka * ka) + .5f * mach, .61f * ka / (1.f + .33f * ka * ka)); float r0 = 353.f / T0 * 20.05f * std::sqrt(T0) / S0; Cx zs = r0 * (1.f + ref) / (1.f - ref);
		Cx U = 2.f / (1.f - ref) / (M.a * zr + M.b + zs * (M.c * zr + M.d)); float dir = 1.f / std::sqrt(1.f + std::pow(6.2831853f * f / 343.f * a * .8f, 2.f)); { // chapa do silencioso e folgas: parte do som sai sem passar pelas câmaras; por isso nenhum abafador de rua tira mais que uns 35 dB
			Mat R; for (int k = 0; k < N; k++) { Peca q = P[k]; if (q.tipo == 'H') continue; if (q.tipo == 'C') q = { 'T', q.a, q.e }; if (q.tipo == 'L') q.c *= .5f; R = R * elemento(q, f, T0 + (T1 - T0) * (k + .5f) / N, mach); } U += .020f * 2.f / (1.f - ref) / (R.a * zr + R.b + zs * (R.c * zr + R.d)) * std::exp(Cx(0, -6.2831853f * f * .0021f)); }
		H[i] = Cx(0, 1) * 6.2831853f * f * 1.2f * U / 12.566f * dir; H[i] *= 1.f / (1.f + std::pow(f / 5500.f, 2.f)); H[n - i] = std::conj(H[i]);
	}
	Fft F(n); F.faz(H.data(), true); int L = 11264; std::vector<float> h(L); for (int i = 0; i < L; i++) h[i] = H[i].real() * (i > L - 3000 ? .5f + .5f * std::cos(3.14159f * (i - L + 3000) / 3000.f) : 1.f); return h;
}
// Resposta entre a vazão na borboleta (kg/s) e a pressão a 1 m da boca de admissão
inline std::vector<float> admissao(const std::vector<Peca> &P, float d_boca, float isola_db, int n = 8192) {
	std::vector<Cx> H(n); float a = d_boca * .5f, S = 3.14159f * a * a, g = std::pow(10.f, -isola_db / 20.f);
	for (int i = 1; i < n / 2; i++) { float f = 48000.f * i / n; Mat M; for (auto &p : P) M = M * (p.tipo == 'T' ? tubo(f, p.a, 3.14159f * .25f * p.b * p.b, 305, .05f + f / 2600.f, .05f) : elemento(p, f, 305, .05f)); /* mangueira de borracha e plástico: some com o agudo */ float ka = 6.2831853f * f / 350.f * a; Cx zr = 1.16f * 350.f / S * Cx(.25f * ka * ka / (1.f + .25f * ka * ka) + .02f, .61f * ka / (1.f + .33f * ka * ka)); Cx U = (1.f / 1.16f) / (M.c * zr + M.d + Cx(0.02f, 0)); H[i] = Cx(0, 1) * 6.2831853f * f * 1.2f * U / 12.566f * g / (1.f + std::pow(f / 12000.f, 4.f)); H[n - i] = std::conj(H[i]); }
	Fft F(n); F.faz(H.data(), true); int L = 6144; std::vector<float> h(L); for (int i = 0; i < L; i++) h[i] = H[i].real() * (i > L - 1500 ? .5f + .5f * std::cos(3.14159f * (i - L + 1500) / 1500.f) : 1.f); return h;
}
// Bloco: pressão no cilindro vira vibração, que vira som. Modos próprios de cada bloco, por tamanho e material
inline std::vector<float> bloco(uint32_t sem, float comprimento, float aluminio, float ganho) {
	std::mt19937 r(sem); std::uniform_real_distribution<float> u(0, 1); int L = 4096; std::vector<float> h(L); float f = 300.f * std::pow(.45f / comprimento, .7f) * (1.f + .12f * aluminio); int k = 0;
	while (f < 11000) { float am = std::pow(std::min(f / 1500.f, 1.f), 2.1f) * std::pow(std::min(1.f, 2100.f / f), 1.5f) * (.45f + .9f * u(r)), q = (6.f + 9.f * u(r)) * (1.f - .22f * aluminio), ph = 6.28f * u(r), dec = 3.14159f * f / q; for (int i = 0; i < L; i++) { float t = i / 48000.f; h[i] += am * std::exp(-dec * t) * std::sin(6.2831853f * f * t + ph * .3f); } f *= 1.05f + .10f * u(r); k++; }
	for (float &x : h) x *= ganho / std::sqrt(float(k)); for (int i = 0; i < 12; i++) h[i] *= i / 12.f; return h;
}
} // namespace som
