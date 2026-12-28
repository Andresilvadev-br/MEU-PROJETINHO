shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, ambient_light_disabled;
// Túnel por dentro: parede e pista. O sol não entra; a luz das luminárias é calculada aqui, igual de dia e de noite, e o farol soma por cima.
// Parede: UV = (contorno, metros ao longo), COLOR.r = altura / 8, COLOR.g = 0 na boca e 1 a 60 m dela. Pista: UV2 = 999 e UV como em via.gdshader.
#include "comum.gdshaderinc"
uniform sampler2DArray cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray relevo : repeat_enable, filter_linear_mipmap_anisotropic;
varying flat float pista;
varying flat float meia;

void vertex() { pista = step(500.0, UV2.x); meia = COLOR.r * 32.0; }

float risca(float d, float l) { float w = max(fwidth(d), 0.004); return clamp((l * 0.5 + w * 0.5 - abs(d)) / w, 0.0, 1.0) * min(l / w, 1.0); }

void fragment() {
	float s = UV.y;
	float lamp = 0.5 + 0.5 * cos((s - 6.0) / 12.0 * 6.28318);
	vec3 quente = vec3(1.0, 0.80, 0.52);
	vec3 a; vec3 e;
	if (pista > 0.5) {
		vec4 c = texture(cor, vec3(UV / 2.56, 22.0));
		float al = abs(UV.x);
		a = c.rgb * 0.95;
		a = mix(a, vec3(0.72, 0.72, 0.69), risca(al - meia + 1.45, 0.14) * 0.9);
		a = mix(a, vec3(0.74, 0.46, 0.05), risca(al - 0.13, 0.12) * 0.9);
		ROUGHNESS = texture(relevo, vec3(UV / 2.56, 22.0)).b;
		e = a * quente * (0.34 + 0.30 * lamp) * smoothstep(9.0, 0.0, al) * contato((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz);
	} else {
		float h = COLOR.r * 8.0;
		a = texture(cor, vec3(UV * 0.25, 6.0)).rgb * vec3(0.84, 0.83, 0.79);
		a = mix(a, vec3(0.80, 0.82, 0.80), smoothstep(0.35, 0.4, h) * smoothstep(3.02, 2.98, h) * 0.75);       // azulejo claro até 3 m
		a *= 1.0 - 0.35 * smoothstep(1.4, 0.2, h) - 0.25 * ruido(vec2(s * 0.08, h * 0.5));
		a = mix(a, vec3(0.9, 0.62, 0.08), risca(h - 1.05, 0.14) * step(0.5, h));
		float junta = risca(fract(s / 6.0) * 6.0 - 3.0, 0.05); a *= 1.0 - 0.5 * junta;
		ROUGHNESS = 0.55;
		e = a * quente * (0.22 + 0.40 * lamp * smoothstep(0.0, 6.0, h));
		float lumi = smoothstep(6.45, 6.52, h) * smoothstep(1.1, 0.8, abs(fract((s - 6.0) / 12.0 + 0.5) - 0.5) * 12.0);
		e += quente * 7.0 * lumi;
	}
	ALBEDO = a; SPECULAR = 0.4; EMISSION = e * 0.9;
}

void light() {
	if (!LIGHT_IS_DIRECTIONAL) { DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR / PI; }
}
