shader_type spatial;
// Borracha: lateral acetinada com frisos finos, banda fosca com fundo de sulco escuro, inscrições em relevo.
// UV.y: 0..1 lateral, 1..2 banda (UV.x = 1 no fundo do sulco), 3 letras.
render_mode specular_schlick_ggx;
varying vec3 pos;
varying flat float zona;
instance uniform float roda : instance_index(1) = 0.0;          // barro nesta roda
instance uniform float eh_roda : instance_index(2) = 0.0;
instance uniform float amassa : instance_index(3) = 0.0;          // quanto o peso esmaga o pneu embaixo, m
instance uniform float alto : instance_index(4) = 0.0;            // raio do pneu, m
global uniform vec3 carro_cima;
uniform vec3 barro_cor = vec3(0.16, 0.08, 0.045);
uniform float umido = 0.0;
uniform sampler2D casca : filter_linear_mipmap, repeat_enable, hint_default_white;
uniform float poeira : hint_range(0, 1) = 0.25;
float h(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float ru(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void vertex() {
	pos = VERTEX; zona = UV.y;
	if (amassa > 0.0005) {          // a borracha não atravessa o chão: achata no contato e a lateral estufa logo acima dele
		mat3 M = mat3(MODEL_MATRIX); vec3 eixo = normalize(M[2]); vec3 cima = normalize(carro_cima - eixo * dot(carro_cima, eixo));
		vec3 q = M * VERTEX; float h = dot(q, cima); float chao = amassa - alto; float falta = max(chao - h, 0.0);
		float perto = smoothstep(alto * 0.55, 0.0, h - chao) * smoothstep(alto * 0.75, 0.0, abs(length(q - eixo * dot(q, eixo) - cima * h)));
		float lado = dot(q, eixo) - 0.0; float faixa = smoothstep(0.60, 0.80, length(VERTEX.xy) / alto) * smoothstep(1.02, 0.90, length(VERTEX.xy) / alto);
		q += cima * falta + eixo * sign(lado) * perto * amassa * (0.55 * faixa);
		VERTEX = inverse(M) * q;
	}
}
void fragment() {
	float n = ru(pos * 55.0) * .6 + ru(pos * 160.0) * .4;
	vec3 c = vec3(.0225, .0225, .0232) * (.85 + .35 * n);
	float r = .66 + .14 * n;
	if (UV.y > 2.5) { c *= 2.3; r = .50; }
	else if (zona > 1.0) {                              // banda
		float g = UV.x;
		c = mix(vec3(.0300, .0292, .0284) * (.8 + .4 * n), vec3(.0060), g);
		c = mix(c, vec3(.052, .046, .040), poeira * .35 * n * (1.0 - g));
		r = .90;
		AO = 1.0 - .55 * g;
	} else {                                            // lateral: frisos radiais perto do ombro e anéis perto do aro
		float k = 6.2831853 * UV.x * 130.0, w = fwidth(UV.x * 130.0);
		float faixa = smoothstep(.755, .765, UV.y) * (1.0 - smoothstep(.845, .855, UV.y)) * (1.0 - smoothstep(.25, .6, w));
		float ang = UV.x * 6.2831853;
		vec3 tg = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(-sin(ang), cos(ang), 0.0, 0.0)).xyz);
		NORMAL = normalize(NORMAL + tg * cos(k) * .26 * faixa);
		c *= 1.0 - .12 * faixa;
		c = mix(c, vec3(.040, .036, .032), poeira * .25 * smoothstep(.55, 1.0, UV.y) * n);
	}
	if (roda > .01) {          // barro enche o sulco primeiro e depois cobre a lateral
		vec4 k = texture(casca, zona > 1.0 ? vec2(atan(pos.y, pos.x) * .8, pos.z * 2.6) : pos.xy * 2.6); float t = k.a * .7 + n * .3; float cheio = zona > 1.0 ? roda * (.75 + .5 * UV.x) : roda * (.35 + .55 * smoothstep(.2, 1.0, UV.y));
		float a = smoothstep(1.0 - cheio, 1.22 - cheio, t + .12);
		c = mix(c, barro_cor * mix(1.15, .40, umido) * (.45 + 1.1 * k.r), a); r = mix(r, mix(.95, .34, umido), a);
	}
	ALBEDO = c;
	ROUGHNESS = r;
	SPECULAR = .42;
}
