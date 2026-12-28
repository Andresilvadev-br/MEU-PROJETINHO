// Projetinho Som — síntese granular presa ao virabrequim: cada grão é um ciclo inteiro do motor (720 graus), sorteado entre os gravados na bancada.
// Rotação e pressão do coletor escolhem quatro pontos da grade; todos tocam na mesma fase, então a mistura não embola nem dá salto.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <vector>
namespace som {
enum { F_ESCAPE, F_ADMISSAO, F_COMB, FAIXAS };
struct Ponto { std::vector<int> marca[FAIXAS]; std::vector<int16_t> x[FAIXAS]; float g[FAIXAS] = {}; float imep = 0; };
struct BancoMotor {
	int nr = 0, nm = 0, cil = 4; std::vector<float> rpm, map; std::vector<Ponto> pt; float corte[FAIXAS] = {};              // map[0] é o motor girando sem queimar
	const Ponto &em(int r, int m) const { return pt[r * nm + m]; }
	// arquivo .som: cabeçalho, grade, marcas e amostras em 5:1 (LMS de 4 coeficientes, no estilo do formato aberto QOA)
	static std::shared_ptr<BancoMotor> abre(const uint8_t *b, size_t n) {
		if (n < 32 || std::memcmp(b, "PSOM", 4)) return nullptr; size_t o = 4; auto i32 = [&] { int32_t v = 0; if (o + 4 <= n) std::memcpy(&v, b + o, 4); o += 4; return v; }; auto f32 = [&] { float v = 0; if (o + 4 <= n) std::memcpy(&v, b + o, 4); o += 4; return v; };
		auto B = std::make_shared<BancoMotor>(); if (i32() != 1) return nullptr; B->nr = i32(); B->nm = i32(); B->cil = i32(); if (B->nr < 2 || B->nm < 2 || B->nr > 64 || B->nm > 16) return nullptr; for (int i = 0; i < FAIXAS; i++) B->corte[i] = f32(); for (int i = 0; i < B->nr; i++) B->rpm.push_back(f32()); for (int i = 0; i < B->nm; i++) B->map.push_back(f32());
		B->pt.resize(size_t(B->nr) * B->nm);
		for (auto &p : B->pt) { p.imep = f32(); for (int k = 0; k < FAIXAS; k++) { p.g[k] = f32(); int q = i32(), m = i32(); if (q < 3 || q > 64 || m < 16 || m > 2000000) return nullptr; for (int i = 0; i < q; i++) p.marca[k].push_back(i32()); if (p.marca[k].back() > m) return nullptr; p.x[k].resize(m); size_t c = (size_t(m) + 19) / 20 * 8 + 16; if (o + c > n) return nullptr; decodifica(b + o, p.x[k].data(), m); o += c; } }
		return B;
	}
	static int arred(int v, int e) { static const int T[16] = { 1, 7, 21, 45, 84, 138, 211, 304, 421, 562, 731, 928, 1157, 1419, 1715, 2048 }; static const float Q[8] = { .75f, -.75f, 2.5f, -2.5f, 4.5f, -4.5f, 7.f, -7.f }; float r = T[e] * Q[v]; return int(r < 0 ? std::ceil(r - .5f) : std::floor(r + .5f)); }
	static void decodifica(const uint8_t *b, int16_t *x, int n) {
		int h[4] = {}, w[4] = { 0, 0, -(1 << 13), 1 << 14 }; b += 16; for (int i = 0; i < n; i += 20, b += 8) { uint64_t s = 0; for (int k = 0; k < 8; k++) s = s << 8 | b[k]; int e = int(s >> 60); for (int k = 0; k < 20 && i + k < n; k++) { int q = int(s >> (57 - 3 * k)) & 7, p = 0; for (int z = 0; z < 4; z++) p += h[z] * w[z]; p >>= 13; int d = arred(q, e), y = p + d; y = y < -32768 ? -32768 : y > 32767 ? 32767 : y; x[i + k] = int16_t(y); int dl = d >> 4; for (int z = 0; z < 4; z++) w[z] += h[z] < 0 ? -dl : dl; h[0] = h[1]; h[1] = h[2]; h[2] = h[3]; h[3] = y; } }
	}
};
struct Sorte { uint32_t s = 0x9E3779B9u; float uni() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return float(s) * 2.3283064e-10f; } float bi() { return uni() * 2.f - 1.f; } };
class Granular {                                              // uma faixa de um banco
	struct Voz { int p = -1, k = 0, ant = -1, h1 = -1, h2 = -1; }; Voz v[6]; double fase_ant = 0; Sorte rg;
	static float le(const Ponto &p, int f, int k, double th) { const auto &m = p.marca[f]; double pos = m[k] + th * (m[k + 1] - m[k]); int i = int(pos), n = int(p.x[f].size()); float t = float(pos - i); const int16_t *x = p.x[f].data(); auto a = [&](int j) { return float(x[j < 0 ? 0 : j >= n ? n - 1 : j]); }; float a0 = a(i - 1), a1 = a(i), a2 = a(i + 1), a3 = a(i + 2); float c1 = .5f * (a2 - a0), c2 = a0 - 2.5f * a1 + 2.f * a2 - .5f * a3, c3 = .5f * (a3 - a0) + 1.5f * (a1 - a2); return (((c3 * t + c2) * t + c1) * t + a1) * p.g[f]; }
	float toca(const BancoMotor &B, int f, int r, int m, float peso, double th, bool virou) {
		int id = r * B.nm + m; Voz *z = nullptr; for (auto &q : v) if (q.p == id) z = &q; if (!z) { for (auto &q : v) if (!usado[&q - v]) { z = &q; break; } if (!z) return 0; z->p = id; z->ant = -1; z->k = novo(B.pt[id], f, *z); } int iz = int(z - v); usado[iz] = true;
		const Ponto &p = B.pt[id]; int ul = int(p.marca[f].size()) - 2; if (virou && !virado[iz]) { z->ant = z->k; z->k = novo(p, f, *z); virado[iz] = true; }
		float y = le(p, f, z->k, th); constexpr float FD = .07f; if (z->ant >= 0) { if (th < FD) { float w = float(th) / FD; w = w * w * (3.f - 2.f * w); int a = z->ant; y = y * w + (a < ul + 1 ? le(p, f, a + 1 <= ul ? a + 1 : a, a + 1 <= ul ? th : 1.0) : 0.f) * (1.f - w); } else z->ant = -1; } return y * peso;
	}
	int novo(const Ponto &p, int f, Voz &z) { int n = int(p.marca[f].size()) - 2, k = 0; n = n < 1 ? 1 : n; for (int t = 0; t < 6; t++) { k = int(rg.uni() * n); if (k >= n) k = n - 1; if (k != z.h1 && k != z.h2 && k != z.k) break; } z.h2 = z.h1; z.h1 = k; return k; }
	bool usado[6] = {}, virado[6] = {};
public:
	void semeia(uint32_t s) { rg.s = s | 1u; }
	// cic: fase do virabrequim 0..1; fogo: 0 sem queima, 1 queimando
	float passa(const BancoMotor &B, int f, double cic, float rpm, float map, float fogo) {
		double th = cic - B.corte[f]; th -= std::floor(th); bool virou = th < fase_ant; fase_ant = th; for (int i = 0; i < 6; i++) { usado[i] = false; if (virou) virado[i] = false; }
		int r = 0; while (r < B.nr - 2 && rpm > B.rpm[r + 1]) r++; float wr = std::log(std::fmax(rpm, 60.f) / B.rpm[r]) / std::log(B.rpm[r + 1] / B.rpm[r]); wr = wr < 0 ? 0 : wr > 1 ? 1 : wr; float y = 0;
		int m = 1; while (m < B.nm - 2 && map > B.map[m + 1]) m++; float wm = (map - B.map[m]) / (B.map[m + 1] - B.map[m]); float alem = wm > 1.f ? 1.f + .55f * (wm - 1.f) : wm < 0 ? std::fmax(.35f, 1.f + .8f * wm) : 1.f; wm = wm < 0 ? 0 : wm > 1 ? 1 : wm;
		for (int a = 0; a < 2; a++) { float p = a ? wr : 1.f - wr; if (p < .002f) continue; if (fogo < .998f) y += toca(B, f, r + a, 0, p * (1.f - fogo), th, virou); if (fogo > .002f) { if (wm < .998f) y += toca(B, f, r + a, m, p * fogo * (1.f - wm) * alem, th, virou); if (wm > .002f) y += toca(B, f, r + a, m + 1, p * fogo * wm * alem, th, virou); } }
		for (int i = 0; i < 6; i++) if (!usado[i]) v[i].p = -1; return y;
	}
};
} // namespace som
