// Transformada rápida, convolução em partes (custo baixo e constante) e filtro de fase mínima.
#pragma once
#include <algorithm>
#include <cmath>
#include <complex>
#include <vector>
namespace som {
using Cx = std::complex<float>;
struct Fft {
	int n; std::vector<Cx> w; std::vector<int> rv;
	explicit Fft(int N) : n(N), w(N / 2), rv(N) { for (int i = 0; i < N / 2; i++) { double a = -6.283185307179586 * i / N; w[i] = Cx(float(std::cos(a)), float(std::sin(a))); } int b = 0; while ((1 << b) < N) b++; for (int i = 0; i < N; i++) { int r = 0; for (int k = 0; k < b; k++) if (i >> k & 1) r |= 1 << (b - 1 - k); rv[i] = r; } }
	void faz(Cx *x, bool inv = false) const {
		for (int i = 0; i < n; i++) if (rv[i] > i) std::swap(x[i], x[rv[i]]);
		for (int m = 2; m <= n; m <<= 1) { int h = m >> 1, s = n / m; for (int i = 0; i < n; i += m) for (int k = 0; k < h; k++) { float c = w[k * s].real(), d = inv ? -w[k * s].imag() : w[k * s].imag(); Cx &a = x[i + k], &b = x[i + k + h]; float br = b.real() * c - b.imag() * d, bi = b.real() * d + b.imag() * c, ar = a.real(), ai = a.imag(); a = Cx(ar + br, ai + bi); b = Cx(ar - br, ai - bi); } }
		if (inv) { float g = 1.f / n; for (int i = 0; i < n; i++) x[i] *= g; }
	}
};
constexpr int BL = 256;                                       // 5 ms: atraso que não se percebe
struct Resposta { std::vector<std::vector<Cx>> H; float ganho = 1; };
inline Resposta parte(const std::vector<float> &h) {
	static const Fft F(BL * 2); Resposta r; int np = std::max(1, int((h.size() + BL - 1) / BL)); r.H.resize(np); for (int p = 0; p < np; p++) { std::vector<Cx> x(BL * 2); for (int i = 0; i < BL; i++) { size_t k = size_t(p) * BL + i; x[i] = k < h.size() ? h[k] : 0.f; } F.faz(x.data()); x.resize(BL + 1); r.H[p] = x; } return r;
}
class Convolve {                                              // troca de resposta sem estalo: as duas soam juntas por um bloco
	Fft F{ BL * 2 }; std::vector<std::vector<Cx>> X; int cab = 0, pos = 0; std::vector<float> ent = std::vector<float>(BL * 2), sai = std::vector<float>(BL); std::vector<Cx> t = std::vector<Cx>(BL * 2); const Resposta *at = nullptr;
	void soma(const Resposta &r, std::vector<float> &y) { std::fill(t.begin(), t.end(), Cx()); int np = int(std::min(r.H.size(), X.size())); for (int p = 0; p < np; p++) { const Cx *a = X[(cab + X.size() - p) % X.size()].data(), *b = r.H[p].data(); for (int i = 0; i <= BL; i++) { float ar = a[i].real(), ai = a[i].imag(), br = b[i].real(), bi = b[i].imag(); t[i] += Cx(ar * br - ai * bi, ar * bi + ai * br); } } for (int i = 1; i < BL; i++) t[BL * 2 - i] = std::conj(t[i]); F.faz(t.data(), true); for (int i = 0; i < BL; i++) y[i] = t[BL + i].real(); }
public:
	void prepara(int partes) { X.assign(partes, std::vector<Cx>(BL + 1)); cab = pos = 0; std::fill(ent.begin(), ent.end(), 0.f); std::fill(sai.begin(), sai.end(), 0.f); at = nullptr; }
	float passa(float x, const Resposta *r) {
		ent[BL + pos] = x; float y = sai[pos]; if (++pos == BL) { pos = 0; cab = (cab + 1) % int(X.size()); for (int i = 0; i < BL * 2; i++) t[i] = ent[i]; F.faz(t.data()); std::copy_n(t.begin(), BL + 1, X[cab].begin()); std::copy(ent.begin() + BL, ent.end(), ent.begin());
			if (r) { soma(*r, sai); if (at && at != r) { std::vector<float> v(BL); soma(*at, v); for (int i = 0; i < BL; i++) { float k = float(i) / BL; sai[i] = sai[i] * k + v[i] * (1.f - k); } } } else std::fill(sai.begin(), sai.end(), 0.f); at = r; } return y;
	}
};
// Resposta de fase mínima a partir de uma curva de ganho: isolamento da cabine, estrutura do bloco
template <class G> std::vector<float> fase_minima(G ganho, int n, int corta) {
	Fft F(n); std::vector<Cx> x(n); for (int i = 0; i < n; i++) { int k = i <= n / 2 ? i : n - i; x[i] = std::log(std::max(ganho(48000.f * k / n), 1e-6f)); } F.faz(x.data(), true); for (int i = 1; i < n / 2; i++) x[i] *= 2.f; for (int i = n / 2 + 1; i < n; i++) x[i] = 0; F.faz(x.data()); for (auto &v : x) v = std::exp(v); F.faz(x.data(), true);
	std::vector<float> h(corta); for (int i = 0; i < corta; i++) h[i] = x[i].real() * (i > corta * 3 / 4 ? .5f + .5f * std::cos(3.14159f * (i - corta * .75f) / (corta * .25f)) : 1.f); return h;
}
} // namespace som
