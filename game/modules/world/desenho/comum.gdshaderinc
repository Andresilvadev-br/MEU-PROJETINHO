global uniform float mundo_molhado;
global uniform float mundo_noite;
global uniform vec3 mundo_origem;
global uniform float mundo_sorte;
global uniform sampler2D mundo_luzes : filter_linear, repeat_disable, hint_default_black;

// Luz dos postes num ponto do mundo: r = quanto clareia, g = altura das luminárias dali. Um mapa só para a região inteira.
vec3 postes(vec3 p, float cima) {
	vec2 k = textureLod(mundo_luzes, vec2(p.x + mundo_origem.x, -(p.z + mundo_origem.z)) / 10240.0, 0.0).rg;
	return vec3(1.0, 0.70, 0.40) * k.r * k.r * 2.0 * smoothstep(4.0, -3.0, p.y - k.g * 510.0) * (0.35 + 0.65 * cima) * mundo_noite * 2.6;
}

float acaso(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

// Trechos moles do chão: a mesma conta de Solo.mancha (modules/physics/solo.gd). O que se vê é onde a roda afunda. p = leste, norte.
float mancha(vec2 p, float varia) {
	float s = mundo_sorte;
	float a = sin(p.x * .37 + s * 1.7 + 1.9 * sin(p.y * .21 + s)) + sin(p.y * .43 - s * 2.3 + 1.6 * sin(p.x * .17 - s)) + .6 * sin((p.x + p.y) * .93 + s * 5.1);
	return exp(a * .42 * varia);
}

float ruido(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(acaso(i), acaso(i + vec2(1.0, 0.0)), f.x), mix(acaso(i + vec2(0.0, 1.0)), acaso(i + vec2(1.0, 1.0)), f.x), f.y);
}

global uniform vec4 carro_pos;       // pé do carro no desenho; w = 1 no chão, 0 no ar
global uniform vec4 carro_eixo;      // frente (x, z), meio comprimento, meia largura
global uniform vec4 carro_rodas;     // eixo da frente, eixo de trás, meia bitola, meia largura do pneu

// Marca do pneu apoiado: onde a borracha encosta não entra luz nenhuma, nem a do sol.
float encosta(vec3 p) {
	vec2 d = p.xz - carro_pos.xz;
	if (dot(d, d) > 14.0 || abs(p.y - carro_pos.y) > 1.3) { return 1.0; }
	vec2 l = vec2(dot(d, carro_eixo.xy), dot(d, vec2(-carro_eixo.y, carro_eixo.x)));
	vec2 r = vec2(min(abs(l.x - carro_rodas.x), abs(l.x - carro_rodas.y)) / 0.24, max(abs(abs(l.y) - carro_rodas.z) - carro_rodas.w * 0.45, 0.0) / 0.10);
	return mix(1.0, mix(0.18, 1.0, smoothstep(0.30, 1.30, length(r))), carro_pos.w);
}

// Quanto do céu e das luzes ainda chega ao chão embaixo do carro: 1 livre, perto de 0 no miolo e onde o pneu encosta.
float contato(vec3 p) {
	vec2 d = p.xz - carro_pos.xz;
	if (dot(d, d) > 14.0 || abs(p.y - carro_pos.y) > 1.3) { return 1.0; }
	vec2 l = vec2(dot(d, carro_eixo.xy), dot(d, vec2(-carro_eixo.y, carro_eixo.x)));
	vec2 q = abs(l) - carro_eixo.zw + vec2(0.12, 0.05);
	float f = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0);
	float a = mix(0.10, 1.0, smoothstep(-0.50, 0.55, f));
	vec2 r = vec2(min(abs(l.x - carro_rodas.x), abs(l.x - carro_rodas.y)) / 0.20, max(abs(abs(l.y) - carro_rodas.z) - carro_rodas.w * 0.45, 0.0) / 0.11);
	a *= mix(0.12, 1.0, smoothstep(0.35, 1.7, length(r)));
	return mix(1.0, a, carro_pos.w);
}
