shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Pista desenhada por conta: nada de textura de faixa. UV = (metros a partir do eixo, metros ao longo).
// UV2 = metros até o cruzamento de trás e o da frente. COLOR = meia largura / 32, tipo / 16, uso.
#include "comum.gdshaderinc"
uniform sampler2DArray cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray solo_cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray solo_relevo : repeat_enable, filter_linear_mipmap_anisotropic;
varying flat float meia;
varying flat float tipo;
varying flat float uso;
varying vec3 mundo;

void vertex() {
	meia = COLOR.r * 32.0; tipo = floor(COLOR.g * 16.0 + 0.5); uso = COLOR.b;
	mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

float faixa(float d, float l, float px) {     // linha de largura l com borda suave; longe ela esmaece em vez de cintilar
	float w = max(px, 0.004);
	return clamp((l * 0.5 + w * 0.5 - abs(d)) / w, 0.0, 1.0) * min(l / w, 1.0);
}

float traco(float s, float cheio, float total, float px) {
	float f = fract(s / total) * total;
	return mix(clamp(min(f, cheio - f) / max(px, 0.01) + 0.5, 0.0, 1.0), cheio / total, smoothstep(total * 0.25, total, px));
}

void fragment() {
	bool asfalto = tipo != 4.0 && tipo != 5.0;
	float cam = tipo == 4.0 ? 10.0 : tipo == 5.0 ? 4.0 : 0.0;
	vec2 p = (tipo == 6.0 ? mundo.xz : UV) / (tipo == 4.0 ? 2.0 : tipo == 5.0 ? 2.7 : 2.2);
	vec4 c = texture(solo_cor, vec3(p, cam));
	vec4 r = texture(solo_relevo, vec3(p, cam));
	vec2 w = mundo.xz + mundo_origem.xz;
	float g = ruido(w * 0.045); float g2 = ruido(w * 0.6);
	vec3 a = c.rgb * (0.86 + 0.30 * g);
	float asp = r.b;
	float lat = UV.x; float s = UV.y; float al = abs(lat);
	float px = fwidth(lat) + 1e-5; float ps = fwidth(s) + 1e-5;
	if (asfalto) {
		float ve = smoothstep(0.35, 0.8, uso * 0.8 + (g - 0.5) * 0.9); vec2 pv = p * 0.73;      // asfalto velho, trincado, onde a pista é mais usada
		if (ve > 0.01) { a = mix(a, texture(solo_cor, vec3(pv, 1.0)).rgb * (0.86 + 0.30 * g), ve); r = mix(r, texture(solo_relevo, vec3(pv, 1.0)), ve); asp = r.b; }
		a = mix(a, a * 1.35 + 0.02, 0.5 * uso);                                             // o uso clareia
		float rem = smoothstep(0.70, 0.72, ruido(floor(w / vec2(3.4, 5.2)) * 7.7)) * uso;     // remendos
		a = mix(a, a * 0.66, rem * 0.6);
		a = mix(a, vec3(0.30, 0.20, 0.13), smoothstep(meia - 0.7, meia, al) * 0.35 * (0.4 + g2) * step(tipo, 5.5));   // barro junto à guia
	}
	float br = 0.0; float am = 0.0; float pr = 0.0;
	if (tipo == 0.0 && meia > 5.0) {
		am = faixa(lat, 0.12, px) * traco(s, 2.0, 6.0, ps);
	} else if (tipo == 1.0) {
		br = faixa(al - 6.35, 0.12, px) * traco(s, 2.0, 6.0, ps) + faixa(al - meia + 0.45, 0.14, px);
		am = faixa(al - 1.9, 0.14, px);
	} else if (tipo == 2.0) {
		br = faixa(lat + 0.75, 0.15, px) * traco(s, 4.0, 12.0, ps) + faixa(lat - 2.75, 0.18, px) + faixa(lat + 4.25, 0.18, px);
		float tr = min(abs(abs(lat + 2.5) - 0.82), abs(abs(lat - 1.0) - 0.82));
		a *= 1.0 - 0.13 * smoothstep(0.45, 0.0, tr);                                          // trilho escuro dos pneus
		a = mix(a, a * 1.22, smoothstep(2.85, 3.0, lat) + smoothstep(-4.35, -4.5, lat));
	} else if (tipo == 3.0) {
		float cont = step(0.45, acaso(vec2(floor(s / 190.0), 3.0)));
		float b = meia > 6.0 ? meia - 0.45 : meia - 1.45;
		br = faixa(al - b, 0.14, px);
		am = mix(faixa(lat, 0.13, px) * traco(s, 4.0, 12.0, ps), faixa(al - 0.13, 0.12, px), cont);
	} else if (tipo == 9.0) {          // autódromo
		br = faixa(al - meia + 0.3, 0.16, px);
		a *= 0.80 - 0.16 * smoothstep(3.6, 1.0, al) * ruido(vec2(s * 0.02, 3.0));
	} else if (tipo == 7.0) {
		br = faixa(lat, 0.12, px) * traco(s, 2.0, 5.0, ps) + faixa(al - meia + 0.35, 0.14, px);
	} else if (tipo == 8.0) {
		float d = fract((lat + s) / 1.4);
		am = smoothstep(0.0, 0.03, d) - smoothstep(0.5, 0.53, d);
		pr = 1.0 - am;
	}
	if (asfalto && (tipo == 1.0 || tipo == 3.0 || (tipo == 0.0 && meia > 5.0)) && min(UV2.x, UV2.y) < 14.0) {
		float d = min(UV2.x, UV2.y);
		float lado = UV2.y < UV2.x ? step(0.15, lat) : step(lat, -0.15);
		float livre = step(tipo == 1.0 ? 2.0 : 0.0, al) * step(al, meia - 0.35);
		float ze = smoothstep(0.9, 0.9 + ps, d) * smoothstep(3.9 + ps, 3.9, d);
		float z = fract(lat / 0.9); float barra = clamp(min(z, 0.5 - z) / max(px / 0.9, 0.01) + 0.5, 0.0, 1.0);
		float ret = smoothstep(5.0 - ps, 5.0, d) * smoothstep(5.4 + ps, 5.4, d) * lado;
		br = br * step(5.0, d) * 1.0; am *= step(5.0, d);
		br = max(br, max(ze * barra, ret) * livre);
	}
	float gasto = 0.62 + 0.38 * smoothstep(0.25, 0.6, texture(cor, vec3(w * 0.21, 1.0)).r * 0.6 + g2 * 0.5);
	a = mix(a, vec3(0.72, 0.72, 0.69), clamp(br, 0.0, 1.0) * gasto * 0.92);
	a = mix(a, vec3(0.74, 0.46, 0.05), clamp(am, 0.0, 1.0) * gasto * 0.92);
	a = mix(a, vec3(0.03), clamp(pr, 0.0, 1.0));
	asp = mix(asp, 0.55, clamp(br + am, 0.0, 1.0) * gasto);
	// chuva: escurece, brilha e junta poça onde a rua é baixa
	float poca = smoothstep(0.58, 0.72, ruido(w * 0.23) * 0.7 + ruido(w * 0.071) * 0.3 + 0.10 * smoothstep(meia - 1.5, meia, al)) * smoothstep(0.45, 1.0, mundo_molhado) * (tipo == 5.0 ? 1.3 : 1.0);
	poca = clamp(poca, 0.0, 1.0);
	a *= 1.0 - 0.42 * mundo_molhado - 0.12 * poca;
	asp = mix(asp, 0.30, mundo_molhado * 0.8);
	asp = mix(asp, 0.04, poca);
	vec2 m = (r.xy * 2.0 - 1.0) * smoothstep(60.0, 12.0, -VERTEX.z) * (1.0 - poca) * (asfalto ? 0.55 : 1.0);
	vec3 n = normalize(NORMAL);
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec2 ux = dFdx(p); vec2 uy = dFdy(p);
	vec3 qx = cross(dy, n); vec3 qy = cross(n, dx); vec3 t = qx * ux.x + qy * uy.x; vec3 b = qx * ux.y + qy * uy.y;
	NORMAL = normalize(n + (t * m.x - b * m.y) * inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12)));
	ALBEDO = a; ROUGHNESS = asp; SPECULAR = mix(0.4, 0.6, mundo_molhado);
	float ct = contato(mundo); AO = ct; ALBEDO *= encosta(mundo);
	EMISSION = a * postes(mundo, 1.0) * ct;
	if (mundo_molhado > 0.05 && mundo_noite > 0.02) {          // no molhado a luz dos postes escorre pelo asfalto na direção de quem olha
		vec3 rf = (INV_VIEW_MATRIX * vec4(reflect(-VIEW, normalize(mix(n, NORMAL, 0.5))), 0.0)).xyz;
		vec3 l = postes(mundo + vec3(rf.x, 0.0, rf.z) * min(7.6 / max(rf.y, 0.04), 90.0), 1.0);
		float fr = 0.04 + 0.6 * pow(1.0 - clamp(dot(VIEW, n), 0.0, 1.0), 4.0);
		EMISSION += l * l * fr * mundo_molhado * mix(0.35, 1.0, poca) * ct;
	}
}
