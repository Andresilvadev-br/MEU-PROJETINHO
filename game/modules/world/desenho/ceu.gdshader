shader_type sky;
render_mode use_quarter_res_pass;
// Céu com sol, lua, estrelas e nuvens. LIGHT0 é o sol ou a lua.
uniform vec3 sol = vec3(0.3, 0.8, 0.2);
uniform float nuvens = 0.35;
uniform float noite = 0.0;
uniform float cinza = 0.0;
uniform float tempo = 0.0;
uniform float raio = 0.0;

float ac(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float ru(vec2 p) { vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(ac(i), ac(i + vec2(1, 0)), f.x), mix(ac(i + vec2(0, 1)), ac(i + vec2(1, 1)), f.x), f.y); }
float fb(vec2 p) { float a = 0.0; float k = 0.5; for (int i = 0; i < 5; i++) { a += k * ru(p); p = p * 2.03 + 11.7; k *= 0.5; } return a; }

vec3 fundo(vec3 d) {
	float h = max(d.y, 0.0);
	float alt = clamp(sol.y, -0.2, 1.0);
	float dia = smoothstep(-0.10, 0.22, alt);
	float tarde = smoothstep(0.42, 0.02, alt) * smoothstep(-0.18, 0.0, alt);
	vec3 zen = mix(vec3(0.004, 0.007, 0.018), vec3(0.075, 0.23, 0.62), dia);
	vec3 hor = mix(vec3(0.014, 0.018, 0.034), vec3(0.50, 0.66, 0.85), dia);
	float a = max(dot(normalize(vec3(d.x, 0.0, d.z) + 1e-4), normalize(vec3(sol.x, 0.0, sol.z) + 1e-4)), 0.0);
	hor = mix(hor, mix(vec3(0.50, 0.32, 0.36), vec3(1.15, 0.50, 0.16), a * a), tarde * 0.85);
	vec3 c = mix(hor, zen, pow(h, 0.42));
	return mix(c, vec3(dot(c, vec3(0.3, 0.5, 0.2))) * vec3(0.95, 1.0, 1.06) * 0.80, cinza);
}

void sky() {
	vec3 d = EYEDIR;
	if (AT_QUARTER_RES_PASS) {
		float a = 0.0; vec3 c = vec3(0.0);
		if (d.y > 0.015) {
			vec2 p = d.xz / (d.y + 0.12) * 1.5 + vec2(tempo * 0.010, tempo * 0.004);
			float n = fb(p) ; float cob = mix(0.66, 0.30, nuvens);
			a = smoothstep(cob, cob + 0.24, n) * smoothstep(0.015, 0.16, d.y);
			float s = fb(p + normalize(sol.xz + 1e-4) * 0.14);
			float luz = clamp(0.62 + (n - s) * 2.6, 0.2, 1.2) * mix(1.0, 0.62, cinza);
			float dia = smoothstep(-0.12, 0.2, sol.y); float tarde = smoothstep(0.35, 0.02, sol.y) * smoothstep(-0.16, 0.0, sol.y);
			c = mix(vec3(0.010, 0.012, 0.020), mix(vec3(0.95, 0.96, 1.0), vec3(1.15, 0.62, 0.40), tarde), dia) * luz;
		}
		COLOR = c; ALPHA = a;
	} else {
		vec3 c = fundo(d);
		if (!AT_CUBEMAP_PASS) {
			float m = dot(d, normalize(sol));
			c += vec3(1.0, 0.86, 0.62) * (smoothstep(0.99993, 0.99997, m) * 14.0 + pow(max(m, 0.0), 420.0) * 0.7) * smoothstep(-0.06, 0.02, sol.y) * (1.0 - cinza);
			float l = dot(d, -normalize(sol)); c += vec3(0.75, 0.80, 0.90) * smoothstep(0.99990, 0.99993, l) * noite * 1.4 * (1.0 - cinza);
			vec2 q = vec2(atan(d.z, d.x) * 90.0, d.y * 150.0); float e = ac(floor(q)); vec2 f = fract(q) - 0.5;
			c += vec3(0.9, 0.95, 1.0) * step(0.985, e) * smoothstep(0.22, 0.0, length(f)) * noite * smoothstep(0.03, 0.3, d.y) * (1.0 - cinza) * fract(e * 913.0);
		}
		vec4 n = QUARTER_RES_COLOR;
		COLOR = mix(c, n.rgb, n.a * step(0.0, d.y));
		if (!AT_CUBEMAP_PASS) COLOR += vec3(0.55, 0.60, 0.75) * raio * (0.35 + 0.65 * smoothstep(0.0, 0.5, d.y));
	}
}
