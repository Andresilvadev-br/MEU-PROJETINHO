shader_type spatial;
render_mode cull_back, diffuse_burley, specular_disabled;
// Terreno distante: a região inteira numa cor só de mapa, recortada onde o setor de verdade já está na cena.
#include "comum.gdshaderinc"
uniform sampler2D altura : filter_nearest, repeat_disable;
uniform sampler2D cor_regiao : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D carregado : filter_nearest, repeat_disable;
uniform float tamanho = 10240.0;
instance uniform vec2 bloco = vec2(0.0);
varying vec2 pos;

float hh(vec2 p) { ivec2 n = textureSize(altura, 0) - 1; return texelFetch(altura, clamp(ivec2(floor(p / 16.0 + 0.5)), ivec2(0), n), 0).r; }

void vertex() {
	pos = bloco + VERTEX.xz * 16.0;
	float fora = max(max(-pos.x, -pos.y), max(pos.y - tamanho, 0.0));
	float h = hh(pos);
	NORMAL = normalize(vec3(hh(pos - vec2(16.0, 0.0)) - hh(pos + vec2(16.0, 0.0)), 32.0, hh(pos + vec2(0.0, 16.0)) - hh(pos - vec2(0.0, 16.0))));
	h += step(0.0, h) * smoothstep(0.0, 1500.0, fora) * 40.0 * sin(pos.x * 0.0021 + 1.0) * cos(pos.y * 0.0017);
	h = pos.x > tamanho ? -20.0 : h;
	VERTEX = vec3(VERTEX.x * 16.0, h - 0.35 + VERTEX.y * 40.0, -VERTEX.z * 16.0);
}

void fragment() {
	vec2 u = pos / tamanho;
	if (u.x > 0.0 && u.y > 0.0 && u.x < 1.0 && u.y < 1.0 && texture(carregado, u).r > 0.5) { discard; }
	vec3 c = texture(cor_regiao, vec2(u.x, 1.0 - u.y)).rgb;
	vec2 fo = max(max(-u, u - 1.0), 0.0);
	c = mix(c, vec3(0.055, 0.085, 0.022) * (0.8 + 0.5 * ruido(pos * 0.01)), smoothstep(0.0, 0.004, fo.x + fo.y));
	ALBEDO = c * (0.88 + 0.24 * ruido(pos * 0.07)) * (1.0 - 0.25 * mundo_molhado);
	ROUGHNESS = 0.95;
	EMISSION = ALBEDO * postes((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, 1.0);
}
