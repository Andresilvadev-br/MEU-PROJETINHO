shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
// Folhagem: normal macia vinda do Studio, luz que atravessa e vento no vértice. UV2.x = quanto balança.
#include "comum.gdshaderinc"
global uniform float mundo_vento;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
varying vec3 nor;
varying vec3 tom;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz + mundo_origem;
	float f = acaso(floor(o.xz * 4.0));
	vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float t = TIME * (1.1 + f * 0.5) + o.x * 0.05 + o.z * 0.04;
	float q = UV2.x * mundo_vento;
	vec3 v = vec3(sin(t) + 0.4 * sin(t * 2.7 + VERTEX.y), 0.3 * sin(t * 3.1 + p.x), 0.5 * cos(t * 0.8 + p.z)) * 0.07 * q * smoothstep(0.0, 2.0, VERTEX.y);
	VERTEX += (vec4(v, 0.0) * MODEL_MATRIX).xyz;
	vec3 c0 = COLOR.rgb * (0.70 + 0.34 * f); tom = mix(vec3(dot(c0, vec3(0.30, 0.59, 0.11))), c0, 0.80) * mix(vec3(1.05, 0.98, 0.80), vec3(0.92, 1.0, 0.92), fract(f * 7.0));      // cada pé com o seu verde, mais oliva que limão
	nor = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	vec4 c = texture(atlas, UV);
	ALBEDO = c.rgb * tom * (1.0 - 0.2 * mundo_molhado);
	// na distância o mipmap come o recorte: o limiar acompanha
	ALPHA = c.a; ALPHA_SCISSOR_THRESHOLD = mix(0.45, 0.22, smoothstep(20.0, 160.0, -VERTEX.z));
	NORMAL = normalize(nor);
	BACKLIGHT = ALBEDO * vec3(0.75, 0.85, 0.35);
	EMISSION = ALBEDO * postes((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, 0.6);
	ROUGHNESS = mix(0.72, 0.35, mundo_molhado); SPECULAR = 0.25;
}
