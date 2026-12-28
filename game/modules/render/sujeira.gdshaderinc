// Sujeira do carro, igual para todos os modelos: poeira geral e barro que cada roda jogou.
// p é o ponto no carro (x para trás, y para cima, z para a esquerda), em metros. As texturas saem de tools/barro.py.
uniform float dirt : hint_range(0, 1) = 0.0;
uniform vec4 barro = vec4(0.0);                 // dianteira esq., dianteira dir., traseira esq., traseira dir.
uniform vec3 barro_cor = vec3(0.16, 0.08, 0.045);
uniform float umido : hint_range(0, 1) = 0.0;
uniform vec4 eixos = vec4(0.86, 3.42, 0.33, 0.77);     // x do eixo da frente, x do de trás, altura do cubo, meia bitola
uniform float sorte = 0.0;                      // muda a cada vez que o carro se suja depois de limpo: nenhum barro sai igual ao outro
uniform sampler2D jato : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;       // r quando cobre, g espessura, b poeira manchada
uniform sampler2D casca : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;      // r claro e escuro, gb relevo, a altura
struct Suja { float barro; float poeira; float grosso; float tom; vec2 relevo; };
// a face manda por onde a textura entra: lateral, frente e traseira, ou de cima
vec2 sj_uv(vec3 p, vec3 n) { vec3 a = abs(n); return a.z > max(a.x, a.y) * .8 ? p.xy : a.x > a.y ? p.zy : p.xz; }
// Face virada para dentro da cabine: forro, moldura do retrovisor, beira interna do vidro. Ali não entra poeira nem barro.
bool de_dentro(vec3 p, vec3 n) {
	float meio = (eixos.x + eixos.y) * 0.5; float cabe = step(abs(p.x - meio), abs(eixos.x - eixos.y) * 0.5 + 0.35);
	bool lado = n.z * sign(p.z) < -0.25 && p.y > 0.45;
	bool beira = n.y > 0.4 && p.y > 0.6 && p.y < 1.15 && abs(p.z) < eixos.w + 0.02 && abs(p.x - meio) < abs(eixos.x - eixos.y) * 0.5 - 0.45;
	return cabe > 0.5 && (lado || beira);
}

Suja sujeira(vec3 p, vec3 n) {
	Suja s = Suja(0.0, 0.0, 0.0, .5, vec2(0.0)); if (de_dentro(p, n)) { s.poeira = 0.0; s.barro = 0.0; s.grosso = 0.0; s.tom = 0.5; s.relevo = vec2(0.0); return s; }
	if (dirt + barro.x + barro.y + barro.z + barro.w < 0.01) return s;
	vec2 uv = sj_uv(p, n); vec4 c = texture(casca, uv * 2.6); vec4 c2 = texture(casca, uv.yx * .7 + .37);
	s.tom = c.r * .6 + c2.r * .4; s.relevo = c.gb * 2.0 - 1.0; float irreg = c2.a * .5 + c.a * .5;
	float R = eixos.z; float lado = smoothstep(eixos.w - .42, eixos.w - .12, abs(p.z)); float esq = step(0.0, p.z);
	for (int k = 0; k < 2; k++) {
		float b = k == 0 ? mix(barro.y, barro.x, esq) : mix(barro.w, barro.z, esq);
		vec2 q = vec2(p.x - (k == 0 ? eixos.x : eixos.y), p.y); 
		// cada roda gira, estica e enche o desenho do seu jeito
		float id = sorte + float(k) * 3.7 + esq * 7.3; float gira = sin(id * 12.9) * .20; float est = 1.0 + .16 * sin(id * 7.1); vec2 h = vec2(q.x, q.y - R) * (.33 / R);
		h = vec2(h.x * cos(gira) - h.y * sin(gira), h.x * sin(gira) + h.y * cos(gira)); float rh = length(h); h *= mix(1.0, est, smoothstep(.38, .60, rh));
		vec2 t = vec2((h.x + .8) / 2.4, 1.0 - (h.y + .33) / 1.2);
		float monte = texture(jato, uv * vec2(.55, 1.1) + vec2(id * .37, id * .61)).b - .5;
		if (t.x > 0.0 && t.x < 1.0 && t.y > 0.0) {
			vec2 j = textureLod(jato, t, max(textureQueryLod(jato, p.xy / vec2(2.4, 1.2)).y, 0.0)).rg; float quer = clamp(b * (.92 + monte * .75 + (irreg - .5) * .16), 0.0, .93);
			float a = smoothstep(j.r - .015, j.r + .035, quer) * lado * step(.01, b) * smoothstep(1.0, .85, t.x);
			float g = a * (.25 + .75 * j.g) * smoothstep(j.r, j.r + .5, quer + .25);
			s.barro = max(s.barro, a * (.72 + .28 * smoothstep(0.0, .35, g))); s.grosso = max(s.grosso, g);
		}
		// forro da caixa: massa contínua, com falhas onde ainda não encheu
		vec2 m = vec2(q.x, q.y - R); float r = length(m);
		if (abs(p.z) < eixos.w + .03 && abs(p.z) > .2 && (r < R + .14 || (r < R + .30 && dot(n.xy, m) < 0.0))) {
			float a = smoothstep(1.0 - b * 1.25, 1.25 - b * 1.25, irreg + .12); s.barro = max(s.barro, a); s.grosso = max(s.grosso, a * irreg); }
	}
	// barriga e frente: pingos soltos, mais fechados embaixo
	float tudo = max(max(barro.x, barro.y), max(barro.z, barro.w)); float baixo = smoothstep(.62, .12, p.y) * tudo;
	vec2 z = texture(jato, vec2(.70 + abs(p.z + sin(sorte) * .3) * .11 + p.x * .01, 1.0 - p.y / 1.35)).rg; float d = smoothstep(z.r - .015, z.r + .04, min(baixo * 1.1, .93)) * step(.01, tudo) * (1.0 - lado);
	s.barro = max(s.barro, d * .85); s.grosso = max(s.grosso, d * z.g);
	// poeira: véu que acumula em manchas, mais fechado embaixo, atrás e no que olha para cima
	float man = texture(jato, uv * vec2(.42, .84)).b; float man2 = texture(jato, uv.yx * vec2(1.9, 3.1)).b;
	float onde = .16 + .50 * smoothstep(1.05, .22, p.y) + .38 * smoothstep(eixos.y + .28, eixos.y + .75, p.x) + .16 * max(n.y, 0.0);
	s.poeira = clamp(dirt * onde * (.35 + .95 * man + .35 * (man2 - .5)) * (1.0 - .55 * umido) * (.86 + .28 * s.tom), 0.0, .80);
	return s;
}
vec3 cor_barro(Suja s) {
	// seco na ponta fina clareia; massa grossa guarda água e escurece
	float agua = clamp(umido * .85 + s.grosso * .30, 0.0, 1.0);
	return barro_cor * mix(1.25, .40, agua) * (.45 + 1.10 * s.tom);
}
vec3 cor_poeira(Suja s) { return mix(barro_cor * 1.75, vec3(.36, .31, .25), .42) * mix(1.0, .55, umido) * (.75 + .5 * s.tom); }
float aspero_barro(Suja s) { return mix(.96, mix(.62, .24, s.grosso), umido); }
