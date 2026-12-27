#include "midia.h"
#include <winrt/Windows.Foundation.h>
#include <winrt/Windows.Foundation.Collections.h>
#include <winrt/Windows.Media.Control.h>
#include <winrt/Windows.Storage.Streams.h>
#include <algorithm>
#include <chrono>
#include <condition_variable>
#include <deque>
#include <mutex>
#include <thread>

namespace midia {
using namespace winrt;
using namespace winrt::Windows::Media::Control;
using namespace std::chrono_literals;
using Gerente = GlobalSystemMediaTransportControlsSessionManager;
using Sessao = GlobalSystemMediaTransportControlsSession;
using Tocando = GlobalSystemMediaTransportControlsSessionPlaybackStatus;
using relogio = std::chrono::steady_clock;

static std::mutex trava, vida;
static std::condition_variable acorda;
static std::thread fio;
static bool sair = false;
static Estado est;
static relogio::time_point lido;
static std::vector<uint8_t> img;
static std::deque<std::pair<Ordem, double>> ordens;

// Nenhum pedido a outro programa pode segurar esta linha para sempre.
template <class T> static auto espera(T op, std::chrono::milliseconds t = 1500ms) {
	if (op.wait_for(t) != Windows::Foundation::AsyncStatus::Completed) { op.Cancel(); throw hresult_canceled(); }
	return op.GetResults();
}

static bool toca(Sessao const &s) { auto i = s.GetPlaybackInfo(); return i && i.PlaybackStatus() == Tocando::Playing; }

// O que está tocando vence; senão, o último que comandamos; senão, o que o Windows considera atual.
static Sessao escolhe(Gerente const &g, hstring const &ultimo) {
	Sessao atual = g.GetCurrentSession(), mesmo{nullptr}, som{nullptr};
	for (auto const &s : g.GetSessions()) {
		if (s.SourceAppUserModelId() == ultimo) mesmo = s;
		if (!som && toca(s)) som = s;
	}
	if (mesmo && toca(mesmo)) return mesmo;
	if (som) return som;
	return mesmo ? mesmo : atual;
}

static std::vector<uint8_t> le_capa(Windows::Storage::Streams::IRandomAccessStreamReference const &r) {
	std::vector<uint8_t> v;
	if (!r) return v;
	auto f = espera(r.OpenReadAsync());
	uint64_t n = f.Size();
	if (n == 0 || n > 8u << 20) return v;
	Windows::Storage::Streams::DataReader d(f.GetInputStreamAt(0));
	uint32_t m = espera(d.LoadAsync(uint32_t(n)));
	v.resize(m); d.ReadBytes(v); return v;
}

static double seg(Windows::Foundation::TimeSpan t) { return std::chrono::duration<double>(t).count(); }

static void executa(Sessao const &s, Ordem o, double v) {
	switch (o) {
		case ALTERNA: espera(s.TryTogglePlayPauseAsync()); break;
		case TOCA: espera(s.TryPlayAsync()); break;
		case PAUSA: espera(s.TryPauseAsync()); break;
		case PROXIMA: espera(s.TrySkipNextAsync()); break;
		case ANTERIOR: espera(s.TrySkipPreviousAsync()); break;
		case VAI_PARA: espera(s.TryChangePlaybackPositionAsync(int64_t(v * 1e7))); break;
	}
}

static void laco() {
	init_apartment();
	{
		Gerente g{nullptr}; hstring ultimo; std::wstring chave; int sem_capa = 0; uint32_t n_capa = 0;
		for (;;) {
			std::deque<std::pair<Ordem, double>> q;
			{ std::lock_guard l(trava); if (sair) break; q.swap(ordens); }
			Estado e; std::vector<uint8_t> nova; bool troca = false;
			try {
				if (!g) g = espera(Gerente::RequestAsync(), 3000ms);
				e.disponivel = true;
				Sessao s = escolhe(g, ultimo);
				if (s) {
					for (auto &o : q) { try { executa(s, o.first, o.second); } catch (hresult_error const &) {} }
					if (!q.empty()) std::this_thread::sleep_for(120ms);
					ultimo = s.SourceAppUserModelId(); e.app = ultimo; e.tem = true;
					if (auto i = s.GetPlaybackInfo()) {
						e.tocando = i.PlaybackStatus() == Tocando::Playing;
						if (auto c = i.Controls()) { e.pode_proxima = c.IsNextEnabled(); e.pode_anterior = c.IsPreviousEnabled(); e.pode_ir = c.IsPlaybackPositionEnabled(); }
					}
					if (auto t = s.GetTimelineProperties()) {
						e.dur = std::max(0.0, seg(t.EndTime() - t.StartTime())); e.pos = seg(t.Position() - t.StartTime());
						double d = seg(clock::now() - t.LastUpdatedTime());      // o programa só avisa de vez em quando
						if (e.tocando && d > 0 && d < 43200) e.pos += d;
						e.pos = std::clamp(e.pos, 0.0, e.dur);
					}
					e.titulo = est.titulo; e.artista = est.artista;                 // só esta linha escreve em est; se o programa não responder, fica o último nome
					if (auto p = espera(s.TryGetMediaPropertiesAsync())) {
						e.titulo = p.Title(); e.artista = p.Artist(); if (e.artista.empty()) e.artista = p.AlbumArtist();
						std::wstring k = e.app + L"|" + e.titulo + L"|" + e.artista;
						if (k != chave) { chave = k; sem_capa = 6; troca = true; }     // a capa às vezes chega depois do nome
						if (sem_capa > 0) { sem_capa--; try { nova = le_capa(p.Thumbnail()); } catch (hresult_error const &) {} if (!nova.empty()) { sem_capa = 0; troca = true; } }
					}
				}
			} catch (hresult_error const &) { if (!e.disponivel) g = nullptr; }
			std::unique_lock l(trava);
			if (!e.tem && !chave.empty()) { chave.clear(); troca = true; }
			if (troca) { img = std::move(nova); est.capa = img.empty() ? 0 : ++n_capa; }
			e.capa = est.capa; est = e; lido = relogio::now();
			acorda.wait_for(l, e.disponivel ? 400ms : 3000ms, [] { return sair || !ordens.empty(); });
		}
	}
	uninit_apartment();
}

void liga() {
	std::lock_guard v(vida);
	if (fio.joinable()) return;
	{ std::lock_guard l(trava); sair = false; est = {}; img.clear(); ordens.clear(); }
	fio = std::thread([] { try { laco(); } catch (...) {} });
}

void desliga() {
	std::lock_guard v(vida);
	if (!fio.joinable()) return;
	{ std::lock_guard l(trava); sair = true; }
	acorda.notify_all(); fio.join(); std::lock_guard l(trava); est = {}; img.clear();
}

bool ligada() { std::lock_guard v(vida); return fio.joinable(); }

Estado estado() {
	std::lock_guard l(trava); Estado e = est;
	if (e.tocando) e.pos = std::min(e.dur, e.pos + std::chrono::duration<double>(relogio::now() - lido).count());
	return e;
}

std::vector<uint8_t> capa() { std::lock_guard l(trava); return img; }

void manda(Ordem o, double v) { { std::lock_guard l(trava); if (ordens.size() < 8) ordens.push_back({o, v}); } acorda.notify_all(); }
}
