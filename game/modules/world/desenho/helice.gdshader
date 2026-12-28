shader_type spatial;
render_mode cull_disabled;
// Pás do aerogerador: giram no próprio eixo. O ponto vermelho da nacele acende à noite (UV2.y = 1).
#include "comum.gdshaderinc"
global uniform float mundo_vento;
varying float farol;
void vertex() {
	float f = acaso(floor((MODEL_MATRIX[3].xz + mundo_origem.xz) * 0.1)); farol = UV2.y;
	if (UV2.x > 0.5) { float a = TIME * (0.9 + 0.35 * f) + f * 6.28; float c = cos(a); float s = sin(a); VERTEX.xy = mat2(vec2(c, s), vec2(-s, c)) * VERTEX.xy; NORMAL.xy = mat2(vec2(c, s), vec2(-s, c)) * NORMAL.xy; }
}
void fragment() {
	ALBEDO = mix(vec3(0.82, 0.83, 0.84), vec3(0.6, 0.02, 0.01), farol); ROUGHNESS = 0.45;
	EMISSION = vec3(6.0, 0.10, 0.05) * farol * mundo_noite * step(0.72, fract(TIME * 0.5));
}
