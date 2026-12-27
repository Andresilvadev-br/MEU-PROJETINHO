#pragma once
// Fala com os controles de mídia do Windows (os mesmos das teclas de música). Só lê o que toca e manda pausar, passar ou voltar.
// Não acessa conta, senha, arquivo nem o áudio dos outros programas, e nada sai do computador.
#include <cstdint>
#include <string>
#include <vector>
namespace midia {
enum Ordem { ALTERNA, TOCA, PAUSA, PROXIMA, ANTERIOR, VAI_PARA };
struct Estado {
	bool disponivel = false, tem = false, tocando = false, pode_proxima = false, pode_anterior = false, pode_ir = false;
	std::wstring titulo, artista, app;
	double pos = 0, dur = 0;
	uint32_t capa = 0;          // muda quando a capa muda; 0 é sem capa
};
void liga();
void desliga();                 // espera a linha de execução terminar
bool ligada();
Estado estado();
std::vector<uint8_t> capa();
void manda(Ordem o, double v = 0);
}
