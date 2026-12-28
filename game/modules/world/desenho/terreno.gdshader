shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Chão do setor: a mesma grade para todos, com altura e cobertura lidas de dois mapas pequenos.
#include "comum.gdshaderinc"
uniform sampler2D altura : filter_nearest, repeat_disable;
uniform sampler2D cobertura : filter_linear, repeat_disable;
uniform sampler2D mole : filter_linear, repeat_disable, hint_default_black;          // onde o mapa diz que é lama o ano todo
uniform sampler2DArray solo_cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray solo_relevo : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 nm;                // normal no mundo, para a rocha não esticar no paredão
varying vec2 loc;
varying float furo;
varying float ha;
varying vec2 mu;                // lugar no mundo: o desenho não pode mudar de um quadrado do mapa para o outro

float hh(ivec2 p) { float h = texelFetch(altura, clamp(p, ivec2(0), ivec2(128)), 0).r; return h; }
float hn(ivec2 p) { float h = hh(p); return h < -400.0 ? h + 1000.0 : h; }

void vertex() {
	ivec2 p = ivec2(VERTEX.xz + 0.5);
	float h = hh(p);
	furo = step(h, -400.0); if (h < -400.0) { h += 1000.0; }
	float saia = VERTEX.y;
	ivec2 a = max(p - 1, ivec2(0)); ivec2 b = min(p + 1, ivec2(128));
	float gx = (hn(ivec2(b.x, p.y)) - hn(ivec2(a.x, p.y))) / (float(b.x - a.x) * 2.0);
	float gy = (hn(ivec2(p.x, b.y)) - hn(ivec2(p.x, a.y))) / (float(b.y - a.y) * 2.0);
	NORMAL = normalize(vec3(-gx, 1.0, gy)); nm = NORMAL;
	loc = vec2(p) * 2.0; ha = h;
	VERTEX = vec3(loc.x, h + saia * 3.5, -loc.y); mu = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz + mundo_origem.xz;
}

void fragment() {
	if (furo > 0.001) { discard; }          // boca de túnel
	vec4 k = texture(cobertura, (loc / 2.0 + 0.5) / 129.0);
	vec2 u = mu;
	float d = -VERTEX.z;
	float irr = ruido(u * 0.55) * 0.35 - 0.17; float grosso = ruido(u * 0.031); float medio = ruido(u * 0.13 + 7.0);
	// cada piso entra onde o mapa manda e onde a altura dele passa a do que está embaixo
	float seca = smoothstep(0.42, 0.75, grosso * 0.7 + medio * 0.45 + k.r * 0.5);
	vec4 a4 = texture(solo_cor, vec3(u / 2.6, 2.0)); vec3 r = texture(solo_relevo, vec3(u / 2.6, 2.0)).rgb;
	if (seca > 0.01) { vec4 b4 = texture(solo_cor, vec3(u / 2.9, 3.0)); float m = clamp((seca - 0.5) * 2.4 + 0.5 + (b4.a - a4.a) * 0.8, 0.0, 1.0); a4 = mix(a4, b4, m); r = mix(r, texture(solo_relevo, vec3(u / 2.9, 3.0)).rgb, m); }
	a4.rgb = mix(a4.rgb, texture(solo_cor, vec3(u / 19.0, 2.0)).rgb, 0.30);
	vec4 q = smoothstep(vec4(0.22), vec4(0.78), k + irr * step(0.02, k));
	if (q.r > 0.01) { vec4 b4 = texture(solo_cor, vec3(u / 2.7, 4.0)); vec3 rb = texture(solo_relevo, vec3(u / 2.7, 4.0)).rgb; b4.rgb = mix(b4.rgb, texture(solo_cor, vec3(u / 17.0, 4.0)).rgb, 0.35); float m = clamp((q.r - 0.5) * 2.2 + 0.5 + (b4.a - a4.a) * 0.7, 0.0, 1.0) * step(0.02, q.r); a4 = mix(a4, b4, m); r = mix(r, rb, m); }
	if (q.a > 0.01) { a4 = mix(a4, texture(solo_cor, vec3(u / 8.0, 11.0)), q.a); r = mix(r, texture(solo_relevo, vec3(u / 8.0, 11.0)).rgb, q.a); }
	if (q.g > 0.01) { vec4 b4 = texture(solo_cor, vec3(u / 5.0, 6.0)); b4.rgb = mix(b4.rgb, texture(solo_cor, vec3(u / 23.0, 6.0)).rgb, 0.4); a4 = mix(a4, b4, q.g); r = mix(r, texture(solo_relevo, vec3(u / 5.0, 6.0)).rgb, q.g); }
	if (q.b > 0.01) {
		vec3 n3 = abs(normalize(nm)); vec3 mp = vec3(u.x, ha, u.y); float topo = smoothstep(0.62, 0.80, n3.y);
		vec2 ul = (n3.x > n3.z ? mp.zy : mp.xy) / 5.5; ul.y = -ul.y;
		vec4 b4 = vec4(0.0); vec3 rb = vec3(0.0);
		bool casc = q.r > 0.35 + irr;          // na trilha da serra é cascalho miúdo, não laje de pedra
		if (topo > 0.01) { b4 += texture(solo_cor, vec3(u / (casc ? 3.1 : 5.5), casc ? 9.0 : 8.0)) * topo; rb += texture(solo_relevo, vec3(u / (casc ? 3.1 : 5.5), casc ? 9.0 : 8.0)).rgb * topo; }
		if (topo < 0.99) { b4 += texture(solo_cor, vec3(ul, 7.0)) * (1.0 - topo); rb += texture(solo_relevo, vec3(ul, 7.0)).rgb * (1.0 - topo); }
		float m = clamp((q.b - 0.5) * 2.2 + 0.5 + (b4.a - a4.a) * 0.9, 0.0, 1.0); a4 = mix(a4, b4, m); r = mix(r, rb, m);
	}
	// lama: a que é do lugar e a que a chuva faz nos trechos moles da terra
	float brejo = texture(mole, (loc / 2.0 + 0.5) / 129.0).r; float lama = 0.0; float agua = 0.0;
	if (brejo > 0.01 || (q.r > 0.02 && mundo_molhado > 0.15)) {
		float ff = ruido(u * 1.3) * 0.6 + ruido(u * 4.7) * 0.4;
		float feita = q.r * smoothstep(0.15, 0.7, mundo_molhado) * smoothstep(1.05, 1.75, mancha(vec2(u.x, -u.y), 0.9) + (ff - 0.5) * 0.5);
		lama = max(smoothstep(0.25, 0.70, brejo + (ff - 0.5) * 0.7), feita);
		vec4 b4 = texture(solo_cor, vec3(u / 2.3, 5.0)); vec3 rb = texture(solo_relevo, vec3(u / 2.3, 5.0)).rgb; vec4 b5 = texture(solo_cor, vec3(u.yx / 7.1, 5.0));
		b4.rgb = mix(b4.rgb, b5.rgb, 0.35) * mix(vec3(1.0), vec3(1.95, 1.22, 0.86), q.r);          // puxa para a cor da terra dali
		float m = clamp((lama - 0.5) * 2.0 + 0.5 + (0.5 - a4.a) * 0.8, 0.0, 1.0) * step(0.02, lama); a4 = mix(a4, b4 * vec4(vec3(0.95), 1.0), m); r = mix(r, vec3((rb.xy - 0.5) * 1.5 + 0.5, rb.b), m); lama = m;
		// a água fica onde a lama é mais baixa
		agua = smoothstep(0.06, -0.02, b4.a * 0.45 + b5.a * 0.35 + ff * 0.30 - 0.36 - 0.16 * mundo_molhado) * smoothstep(0.55, 0.95, m);
	}
	vec3 a = a4.rgb;
	a *= 0.80 + 0.40 * grosso;
	vec3 n = normalize(NORMAL);
	vec2 m = (r.xy * 2.0 - 1.0) * smoothstep(80.0, 15.0, d) * (1.0 - 0.95 * agua);
	vec3 ex = normalize((VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz); vec3 ez = normalize((VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
	NORMAL = normalize(n + ex * m.x - ez * m.y);
	float poca = smoothstep(0.62, 0.74, ruido(u * 0.17)) * q.r * smoothstep(0.5, 1.0, mundo_molhado) * (1.0 - lama);
	float mol = max(mundo_molhado, lama * 0.75);
	ALBEDO = a * (1.0 - 0.30 * mol) * mix(1.0, 0.55, agua); ROUGHNESS = mix(mix(mix(r.b, 0.6, mundo_molhado * 0.5), 0.42, lama), 0.05, max(poca, agua)); SPECULAR = mix(0.3, 0.5, max(lama * 0.6, agua));
	vec3 pm = (INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz; float ct = contato(pm); AO = ct; ALBEDO *= encosta(pm);
	EMISSION = ALBEDO * postes(pm, 1.0) * ct;
}
