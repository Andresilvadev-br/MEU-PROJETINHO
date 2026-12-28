// Projetinho Som — bancada: roda cada motor em várias rotações e cargas, com todos os núcleos, e grava os ciclos para a síntese granular.
// bancada <ficha.txt> <saida.pban> [ciclos]      ficha: "chave valor..." por linha
#include "gas.h"
#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include <string>
#include <thread>
int main(int argc, char **argv) {
	if (argc < 3) { std::puts("bancada <ficha.txt> <saida.pban> [ciclos]"); return 2; }
	std::map<std::string, std::vector<float>> K; { std::ifstream f(argv[1]); std::string l; while (std::getline(f, l)) { std::istringstream s(l); std::string k; float v; if (!(s >> k)) continue; while (s >> v) K[k].push_back(v); } }
	auto g = [&](const char *k, float d) { auto i = K.find(k); return i == K.end() || i->second.empty() ? d : i->second[0]; }; som::Motor m; m.cil = int(g("cil", 4)); m.diam = g("diam", 80) / 1000; m.curso = g("curso", 80) / 1000; m.biela = g("biela", 140) / 1000; m.taxa = g("taxa", 10.5f);
	for (float x : K["graus"]) m.fase.push_back(x / 720.f); m.ivo = g("ivo", -8); m.ivc = g("ivc", 220); m.evo = g("evo", -220); m.evc = g("evc", 8); m.lev_a = g("lev_a", 9.5f) / 1000; m.lev_e = g("lev_e", 8.8f) / 1000; m.dv_a = g("dv_a", 31) / 1000; m.dv_e = g("dv_e", 26) / 1000; m.nv = int(g("nv", 2));
	for (float x : K["prim"]) m.prim.push_back(x / 1000); for (float x : K["run"]) m.run.push_back(x / 1000); m.prim.resize(m.cil, m.prim.empty() ? .3f : m.prim.back()); m.run.resize(m.cil, m.run.empty() ? .3f : m.run.back());
	m.d_prim = g("d_prim", 34) / 1000; m.v_col = g("v_col", .6f) / 1000; m.l_mid = g("l_mid", 500) / 1000; m.d_mid = g("d_mid", 50) / 1000; m.turbo = g("turbo", 0) > 0; m.a_turb = g("a_turb", 4) / 1e4f; m.d_run = g("d_run", 38) / 1000; m.v_pleno = g("v_pleno", 3.5f) / 1000; m.a_borb = g("a_borb", 20) / 1e4f; m.inercia = g("inercia", .15f); m.desigual = g("desigual", .03f); m.diesel = g("diesel", 0) > 0;
	std::vector<float> rp = K["rpm"], mp = K["map"]; int cic = argc > 3 ? std::atoi(argv[3]) : 10; struct Tar { int r, c; som::Saida s; }; std::vector<Tar> T; for (int i = 0; i < int(rp.size()); i++) for (int j = 0; j < int(mp.size()); j++) T.push_back({ i, j, {} });
	std::atomic<int> prox{ 0 }; auto t0 = std::chrono::steady_clock::now(); std::vector<std::thread> th; int nt = int(g("linhas", float(std::max(1u, std::thread::hardware_concurrency()))));
	for (int k = 0; k < nt; k++) th.emplace_back([&] { for (;;) { int i = prox++; if (i >= int(T.size())) return; auto &t = T[i]; som::Banco b(m, 1000u + 77u * i); float mapa = std::fabs(mp[t.c]); if (m.turbo) mapa = std::min(mapa, 1.15f + std::max(0.f, rp[t.r] - 700.f) / 700.f); t.s = b.roda(rp[t.r], mapa, mp[t.c] > 0, 14, cic); } }); for (auto &x : th) x.join();
	// arquivo: cabeçalho, grade, e por ponto as marcas e as três faixas em ponto flutuante (o empacotador em Python comprime)
	FILE *f = std::fopen(argv[2], "wb"); int h[6] = { 0x4E414250, 1, int(rp.size()), int(mp.size()), cic, 48000 }; std::fwrite(h, 4, 6, f); std::fwrite(rp.data(), 4, rp.size(), f); std::fwrite(mp.data(), 4, mp.size(), f);
	for (auto &t : T) { auto &s = t.s; int n = int(s.escape.size()), q = int(s.marca.size()); float inf[6] = { s.imep, s.pmax, s.map, s.pcol, s.tesc, s.wg }; std::fwrite(&n, 4, 1, f); std::fwrite(&q, 4, 1, f); std::fwrite(inf, 4, 6, f); std::fwrite(s.marca.data(), 4, q, f); std::fwrite(s.escape.data(), 4, n, f); std::fwrite(s.admissao.data(), 4, n, f); std::fwrite(s.comb.data(), 4, n, f); } std::fclose(f);
	std::printf("%d pontos em %.1f s\n", int(T.size()), std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count()); return 0;
}
