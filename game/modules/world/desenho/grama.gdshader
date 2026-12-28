shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled, shadows_disabled;
// Capim em volta do carro. A mesma moita serve ao mundo todo: altura do chão, tipo de terreno e pavimento saem dos mapas do setor, aqui no vértice.
#include "comum.gdshaderinc"
global uniform float mundo_vento;
uniform sampler2D altura : filter_nearest, repeat_disable;
uniform sampler2D cobertura : filter_linear, repeat_disable;
uniform sampler2D piso : filter_nearest, repeat_disable;
uniform sampler2DArray solo_cor : source_color, repeat_enable, filter_linear_mipmap;
global uniform float grama_alcance;
instance uniform vec2 bloco;
varying vec3 tom;

float hh(ivec2 p) { return texelFetch(altura, clamp(p, ivec2(0), ivec2(128)), 0).r; }

void vertex() {
	vec2 q = bloco + UV2;                                   // lugar da moita no setor, em metros: x leste, y norte
	vec4 k = textureLod(cobertura, (q / 2.0 + 0.5) / 129.0, 0.0);
	float g = 1.0 - max(max(k.r * 1.25, k.g * 1.1), max(k.b * 1.4, k.a * 1.2));
	vec2 u = vec2(q.x, -q.y); vec2 w = u + vec2(MODEL_MATRIX[3].x - bloco.x + mundo_origem.x, MODEL_MATRIX[3].z + bloco.y + mundo_origem.z);
	float mancha = ruido(w * 0.045); float fino = ruido(w * 0.31);
	float vivo = smoothstep(0.10, 0.45, g + (fino - 0.5) * 0.5) * step(textureLod(piso, q / 256.0, 0.0).r, 0.002);
	vec2 f = q / 2.0; ivec2 i = ivec2(f); vec2 t = f - vec2(i);
	float h = mix(mix(hh(i), hh(i + ivec2(1, 0)), t.x), mix(hh(i + ivec2(0, 1)), hh(i + ivec2(1, 1)), t.x), t.y);
	vivo *= step(-400.0, h);
	vec3 pe = (MODEL_MATRIX * vec4(q.x - bloco.x, h, -(q.y - bloco.y), 1.0)).xyz;
	float d = distance(pe, CAMERA_POSITION_WORLD); vivo *= 1.0 - smoothstep(grama_alcance * 0.62, grama_alcance, d + fino * 6.0);
	float alt = mix(0.16, 0.62, smoothstep(0.42, 0.82, mancha)) * mix(0.7, 1.25, fino);
	float topo = UV.y; vec3 v = VERTEX; v.xz *= mix(1.0, 1.35, mancha); v.y *= alt;
	float vt = TIME * 1.6 + w.x * 0.09 + w.y * 0.07; float s = (sin(vt) + 0.45 * sin(vt * 2.3 + fino * 6.0)) * mundo_vento;
	v.xz += vec2(0.09, 0.05) * s * topo * topo * alt * 2.0;
	// a roda e o fundo do carro deitam o capim, que abre para os lados
	vec2 cd = pe.xz - carro_pos.xz; float amassa = 0.0;
	if (dot(cd, cd) < 16.0 && abs(pe.y - carro_pos.y) < 1.2) {
		vec2 cl = vec2(dot(cd, carro_eixo.xy), dot(cd, vec2(-carro_eixo.y, carro_eixo.x))); vec2 cq = abs(cl) - carro_eixo.zw;
		amassa = smoothstep(0.55, -0.15, length(max(cq, 0.0)) + min(max(cq.x, cq.y), 0.0)) * carro_pos.w;
		v.y *= 1.0 - 0.78 * amassa; v.xz += normalize(cd + 0.001) * amassa * topo * alt * 0.8;
	}
	VERTEX = vec3(q.x - bloco.x, h - 0.03, -(q.y - bloco.y)) + v * step(0.02, vivo) * mix(0.35, 1.0, vivo);
	NORMAL = normalize(vec3(v.x * 0.5, 1.0, v.z * 0.5));
	vec3 c = mix(textureLod(solo_cor, vec3(u / 2.6, 2.0), 6.0).rgb, textureLod(solo_cor, vec3(u / 19.0, 2.0), 4.0).rgb, 0.4) * (0.80 + 0.40 * ruido(u * 0.031));
	vec3 seco = vec3(0.30, 0.24, 0.10);
	tom = mix(c, seco, clamp(k.r * 0.9 + (mancha - 0.62) * 0.8, 0.0, 0.7)) * mix(0.62, 1.45, topo) * (0.86 + 0.28 * fract(fino * 7.0));
	tom += (tom * postes(pe, 1.0)) * 0.0;
}

void fragment() {
	if (!FRONT_FACING) { NORMAL = -NORMAL; }
	ALBEDO = tom * (1.0 - 0.22 * mundo_molhado); BACKLIGHT = ALBEDO * vec3(0.55, 0.65, 0.25);
	ROUGHNESS = mix(0.8, 0.45, mundo_molhado);
	EMISSION = ALBEDO * postes((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, 0.8);
}
