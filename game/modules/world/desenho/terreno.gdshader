shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Chão do setor: a mesma grade para todos, com altura e cobertura lidas de dois mapas pequenos.
#include "comum.gdshaderinc"
uniform sampler2D altura : filter_nearest, repeat_disable;
uniform sampler2D cobertura : filter_linear, repeat_disable;
uniform sampler2DArray cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray relevo : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 loc;

float hh(ivec2 p) { return texelFetch(altura, clamp(p, ivec2(0), ivec2(128)), 0).r; }

void vertex() {
	ivec2 p = ivec2(VERTEX.xz + 0.5);
	float h = hh(p);
	float saia = VERTEX.y;
	ivec2 a = max(p - 1, ivec2(0)); ivec2 b = min(p + 1, ivec2(128));
	float gx = (hh(ivec2(b.x, p.y)) - hh(ivec2(a.x, p.y))) / (float(b.x - a.x) * 2.0);
	float gy = (hh(ivec2(p.x, b.y)) - hh(ivec2(p.x, a.y))) / (float(b.y - a.y) * 2.0);
	NORMAL = normalize(vec3(-gx, 1.0, gy));
	loc = vec2(p) * 2.0;
	VERTEX = vec3(loc.x, h + saia * 3.5, -loc.y);
}

void fragment() {
	vec4 k = texture(cobertura, (loc / 2.0 + 0.5) / 129.0);
	vec2 w = loc / 256.0;
	vec4 peso = vec4(k);
	float grama = 1.0;
	vec2 u = vec2(loc.x, -loc.y);
	float d = -VERTEX.z;
	vec3 a = texture(cor, vec3(u / 4.0, 23.0)).rgb;
	a = mix(a, texture(cor, vec3(u / 16.0, 23.0)).rgb, 0.45);
	vec4 r = texture(relevo, vec3(u / 4.0, 23.0));
	float irr = ruido(u * 0.55) * 0.35 - 0.17;
	vec4 q = smoothstep(vec4(0.22), vec4(0.78), k + irr * step(0.02, k));
	if (q.r > 0.01) { a = mix(a, texture(cor, vec3(u / 4.0, 24.0)).rgb, q.r); r = mix(r, texture(relevo, vec3(u / 4.0, 24.0)), q.r); }
	if (q.a > 0.01) { a = mix(a, texture(cor, vec3(u / 8.0, 27.0)).rgb, q.a); r = mix(r, texture(relevo, vec3(u / 8.0, 27.0)), q.a); }
	if (q.g > 0.01) { a = mix(a, texture(cor, vec3(u / 4.0, 25.0)).rgb, q.g); r = mix(r, texture(relevo, vec3(u / 4.0, 25.0)), q.g); }
	if (q.b > 0.01) { a = mix(a, texture(cor, vec3(u / 8.0, 26.0)).rgb, q.b); r = mix(r, texture(relevo, vec3(u / 8.0, 26.0)), q.b); }
	a *= 0.80 + 0.40 * ruido(u * 0.031);
	vec3 n = normalize(NORMAL);
	vec2 m = (r.xy * 2.0 - 1.0) * smoothstep(80.0, 15.0, d);
	vec3 ex = normalize((VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz); vec3 ez = normalize((VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
	NORMAL = normalize(n + ex * m.x - ez * m.y);
	float poca = smoothstep(0.62, 0.74, ruido(u * 0.17)) * q.r * smoothstep(0.5, 1.0, mundo_molhado);
	ALBEDO = a * (1.0 - 0.30 * mundo_molhado); ROUGHNESS = mix(mix(r.b, 0.6, mundo_molhado * 0.5), 0.05, poca); SPECULAR = 0.3;
	EMISSION = ALBEDO * postes((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, 1.0);
}
