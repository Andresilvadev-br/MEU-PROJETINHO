// Tocador de teste, mudo: aparece nos controles de mídia do Windows com duas faixas, para provar a central sem depender de outro programa.
// Uso: tocador <som.wav> <capa.png> <segundos>. Não vai no jogo. Compilar: cmake --build build --config Release --target tocador
#include <winrt/Windows.Foundation.h>
#include <winrt/Windows.Foundation.Collections.h>
#include <winrt/Windows.Media.h>
#include <winrt/Windows.Media.Core.h>
#include <winrt/Windows.Media.Playback.h>
#include <winrt/Windows.Storage.h>
#include <winrt/Windows.Storage.Streams.h>
#include <cstdio>
#include <cstdlib>
#include <thread>
using namespace winrt;
using namespace Windows::Media::Playback;
int wmain(int n, wchar_t **a) try {
	if (n < 4) return 2;
	init_apartment();
	auto arq = Windows::Storage::StorageFile::GetFileFromPathAsync(a[2]).get(), som = Windows::Storage::StorageFile::GetFileFromPathAsync(a[1]).get();
	MediaPlaybackList l; l.AutoRepeatEnabled(true);
	for (auto t : {L"Faixa de teste", L"Segunda faixa"}) {
		MediaPlaybackItem i(Windows::Media::Core::MediaSource::CreateFromStorageFile(som)); auto d = i.GetDisplayProperties();
		d.Type(Windows::Media::MediaPlaybackType::Music); d.MusicProperties().Title(t); d.MusicProperties().Artist(L"Projetinho Som");
		d.Thumbnail(Windows::Storage::Streams::RandomAccessStreamReference::CreateFromFile(arq)); i.ApplyDisplayProperties(d); l.Items().Append(i);
	}
	MediaPlayer p; p.IsMuted(true); p.Source(l); p.Play(); puts("tocando"); fflush(stdout);
	std::this_thread::sleep_for(std::chrono::seconds(_wtoi(a[3]))); p.Close(); return 0;
} catch (hresult_error const &e) { wprintf(L"%s\n", e.message().c_str()); return 1; }
