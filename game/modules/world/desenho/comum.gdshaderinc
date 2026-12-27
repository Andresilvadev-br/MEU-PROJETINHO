global uniform float mundo_molhado;
global uniform float mundo_noite;
global uniform vec3 mundo_origem;
global uniform sampler2D mundo_luzes : filter_linear, repeat_disable, hint_default_black;

// Luz dos postes num ponto do mundo: r = quanto clareia, g = altura das luminárias dali. Um mapa só para a região inteira.
vec3 postes(vec3 p, float cima) {
	vec2 k = textureLod(mundo_luzes, vec2(p.x + mundo_origem.x, -(p.z + mundo_origem.z)) / 10240.0, 0.0).rg;
	return vec3(1.0, 0.70, 0.40) * k.r * k.r * 2.0 * smoothstep(4.0, -3.0, p.y - k.g * 510.0) * (0.35 + 0.65 * cima) * mundo_noite * 2.6;
}

float acaso(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }

float ruido(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(acaso(i), acaso(i + vec2(1.0, 0.0)), f.x), mix(acaso(i + vec2(0.0, 1.0)), acaso(i + vec2(1.0, 1.0)), f.x), f.y);
}
