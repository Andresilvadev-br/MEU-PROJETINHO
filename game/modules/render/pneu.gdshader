shader_type spatial;
// Borracha: lateral acetinada com frisos finos, banda fosca com fundo de sulco escuro, inscrições em relevo.
// UV.y: 0..1 lateral, 1..2 banda (UV.x = 1 no fundo do sulco), 3 letras.
render_mode specular_schlick_ggx;
varying vec3 pos;
varying flat float zona;
uniform float poeira : hint_range(0, 1) = 0.25;
float h(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float ru(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1, 1, 1)), f.x), f.y), f.z); }
void vertex() { pos = VERTEX; zona = UV.y; }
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
	ALBEDO = c;
	ROUGHNESS = r;
	SPECULAR = .42;
}
