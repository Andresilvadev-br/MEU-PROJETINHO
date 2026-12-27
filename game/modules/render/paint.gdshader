shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_disabled;
// Pintura automotiva: base, flocos metálicos ou perolizados e verniz.
uniform vec3 base : source_color = vec3(0.45, 0.03, 0.03);
uniform vec3 pearl : source_color = vec3(0.6, 0.2, 0.1);
uniform float metal : hint_range(0, 1) = 0.55;
uniform float rough : hint_range(0.02, 1) = 0.32;
uniform float coat : hint_range(0, 1) = 1.0;
uniform float flake : hint_range(0, 1) = 0.6;
uniform float pearl_amt : hint_range(0, 1) = 0.0;
uniform float wrap_tex : hint_range(0, 1) = 0.0;
uniform float stripe : hint_range(0, 1) = 0.0;
uniform vec3 stripe_col : source_color = vec3(0.02);
uniform float dirt : hint_range(0, 1) = 0.0;
uniform vec3 origin = vec3(0.0);
varying vec3 op;
float h31(vec3 p) { p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
// amassados: centro (x, y, z) no carro e fundo em metros; para onde a batida empurrou a chapa
uniform int amassos : hint_range(0, 6) = 0;
uniform vec4 amasso[6];
uniform vec3 empurra[6];
const float RAIO = 0.42;
void vertex() {
	op = VERTEX + origin;
	for (int i = 0; i < amassos; i++) {
		vec3 q = op - amasso[i].xyz; float r = length(q);
		if (r < RAIO) {
			float t = 1.0 - r / RAIO; float k = t * t * (3.0 - 2.0 * t) * (0.80 + 0.20 * sin(op.x * 31.0 + op.y * 23.0) * sin(op.z * 27.0 + 1.7));
			VERTEX += empurra[i] * amasso[i].w * k;
			// a chapa que afunda vira a normal: é isso que faz o reflexo entortar
			NORMAL = normalize(NORMAL + dot(NORMAL, empurra[i]) * amasso[i].w * 6.0 * t * (1.0 - t) / RAIO * q / max(r, 0.01));
		}
	}
}
void fragment() {
	vec3 c = base; vec3 n = NORMAL; float ndv = clamp(dot(n, VIEW), 0.0, 1.0);
	c = mix(c, pearl, pearl_amt * pow(1.0 - ndv, 1.6));
	if (stripe > 0.0) { float a = abs(op.z); float s = smoothstep(0.150, 0.152, a) * (1.0 - smoothstep(0.290, 0.292, a)); c = mix(c, stripe_col, s * stripe * step(0.8, op.y)); }
	float px = length(fwidth(op)); float vis = clamp(1.0 - px * 900.0, 0.0, 1.0);
	if (flake > 0.0 && vis > 0.0) {
		vec3 q = floor(op * 2600.0); float r = h31(q); vec3 d = vec3(h31(q + 7.0), h31(q + 13.0), h31(q + 19.0)) - 0.5;
		n = normalize(n + d * 0.07 * flake * vis); c *= 1.0 + (r - 0.5) * 0.35 * flake * vis;
	}
	float w = 0.0;
	if (wrap_tex > 0.0) { vec2 g = vec2(op.x + op.y, op.z + op.y) * 420.0; w = (step(0.5, fract(g.x * 0.5 + 0.25 * floor(mod(g.y, 4.0)))) - 0.5) * clamp(1.0 - px * 300.0, 0.0, 1.0); c *= 1.0 + 0.5 * w * wrap_tex; }
	float dd = dirt * smoothstep(1.0, 0.25, op.y); c = mix(c, vec3(0.16, 0.12, 0.08), dd * 0.6);
	float ris = 0.0;
	for (int i = 0; i < amassos; i++) {          // no miolo a tinta raspa e aparece o fundo
		float r = distance(op, amasso[i].xyz); float m = smoothstep(RAIO * 0.55, 0.0, r) * clamp(amasso[i].w * 22.0, 0.0, 1.0);
		float f = h31(vec3(floor(op.y * 190.0 + 7.0 * sin(op.x * 3.0 + op.z * 3.0)), float(i), floor((op.x + op.z) * 9.0)));
		ris = max(ris, step(1.0 - m * 0.55, f) * m);
	}
	c = mix(c, vec3(0.34, 0.34, 0.33), ris * 0.8); dd = max(dd, ris * 0.8);
	ALBEDO = c; METALLIC = metal * (1.0 - dd); ROUGHNESS = mix(rough, 0.9, dd); SPECULAR = 0.5; NORMAL = n; CLEARCOAT = coat * (1.0 - dd); CLEARCOAT_ROUGHNESS = 0.04;
	if (!FRONT_FACING) { ALBEDO = vec3(0.018); METALLIC = 0.0; ROUGHNESS = 0.9; SPECULAR = 0.2; CLEARCOAT = 0.0; }          // avesso da chapa: por uma fresta vê-se o fundo escuro, nunca a rua
}
