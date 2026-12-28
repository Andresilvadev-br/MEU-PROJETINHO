shader_type spatial;
render_mode world_vertex_coords, blend_mix, depth_draw_never, cull_disabled, diffuse_burley, specular_schlick_ggx;
// Marca de pneu: x de -0.5 a 0.5 na largura; o desenho da banda anda com a distância rodada, então emenda de um pedaço para o outro.
// Tipos: 0 borracha, 1 trilho em solo mole, 2 água, 3 barro na pista.
#include "comum.gdshaderinc"
uniform float agora = 0.0;
uniform sampler2D casca : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
varying vec2 chao_uv;
varying float sobe;
varying flat vec4 q;
varying flat vec4 cor;
varying float longe;

void vertex() {
	q = INSTANCE_CUSTOM; cor = COLOR; sobe = 0.0; chao_uv = VERTEX.xz + mod(mundo_origem.xz, 64.0);
	if (int(q.x + 0.5) == 1) {          // a terra que saiu de baixo do pneu fica amontoada nos dois lados, irregular
		float al = abs(UV.x - 0.5) * 1.9; float monte = smoothstep(0.46, 0.60, al) * smoothstep(0.95, 0.66, al);
		float torto = 0.25 + 1.1 * ruido(chao_uv * 5.0) * (0.5 + ruido(chao_uv * 17.0));
		sobe = monte * torto * clamp(q.y * 0.55, 0.0, 0.11); VERTEX.y += sobe;
	}
	vec3 v = CAMERA_POSITION_WORLD - VERTEX; float d = length(v);
	longe = 1.0 - smoothstep(90.0, 150.0, d);
	// anda um pouco na direção de quem olha: cai no mesmo ponto da tela e nunca some dentro do relevo
	VERTEX += v / d * min((sobe > 0.0 ? 0.03 : 0.05) + d * 0.012, d * 0.25);
	if (longe <= 0.0) { VERTEX = vec3(0.0, -9999.0, 0.0); }
}

void fragment() {
	int t = int(q.x + 0.5); float x = UV.x - 0.5; float s = q.z + (1.0 - UV.y) * q.w; float al = abs(x);
	float px = max(fwidth(x), 0.0005); float ps = fwidth(s);
	float borda = smoothstep(0.5, 0.42, al);
	// banda: três sulcos ao longo e blocos nos ombros
	float sulco = smoothstep(0.030 + px, 0.018, abs(al - 0.17)) + smoothstep(0.026 + px, 0.014, al);
	float bloco = smoothstep(0.35, 0.5, abs(fract(s * 14.0 + sign(x) * al * 1.6) - 0.5) * 2.0) * step(0.2, al);
	float perto = clamp(1.0 - ps * 16.0, 0.0, 1.0); bloco = mix(0.75, bloco, perto); sulco = clamp(sulco, 0.0, 1.0) * clamp(1.0 - px * 14.0, 0.0, 1.0);
	float n = ruido(vec2(s * 3.1, x * 9.0 + q.y)); float a = cor.a * borda; vec3 c = cor.rgb; float r = 0.8;
	if (t == 0) {
		a *= (1.0 - 0.55 * sulco) * (0.72 + 0.4 * n) * mix(1.0, 1.25, smoothstep(0.22, 0.4, al)); r = 0.55;
	} else if (t == 1) {
		// fundo apertado pela banda, parede em sombra e, dos lados, terra solta amontoada
		x *= 1.9; al = abs(x); float fundura = clamp(q.y / 0.10, 0.0, 1.0); vec4 k = texture(casca, chao_uv * 1.7); vec4 k2 = texture(casca, chao_uv.yx * 0.43);
		float torto = 0.035 * (ruido(chao_uv * 9.0) - 0.5) * 2.0; float dentro = smoothstep(0.50, 0.44, al + torto); float monte = (1.0 - dentro) * fundura;
		float parede = smoothstep(0.36, 0.46, al + torto) * smoothstep(0.54, 0.47, al + torto);
		float fase = fract(s * 14.0 + sign(x) * al * 1.6) - 0.5; float gomo = perto * step(0.2, al) * smoothstep(0.5, 0.2, abs(fase)) * dentro * (1.0 - 0.6 * fundura * mundo_molhado);
		vec3 g = normalize(cross(dFdy(VERTEX), dFdx(VERTEX))); if (dot(g, VIEW) < 0.0) { g = -g; }
		NORMAL = normalize(mix(NORMAL, g, step(0.002, fundura)));
		vec3 lado = normalize((VIEW_MATRIX * vec4(1.0, 0.0, 0.0, 0.0)).xyz); vec3 frente = normalize((VIEW_MATRIX * vec4(0.0, 0.0, 1.0, 0.0)).xyz);
		vec2 rel = (k.gb * 2.0 - 1.0) * (0.35 + 0.65 * monte); NORMAL = normalize(NORMAL + lado * rel.x * 0.8 - frente * rel.y * 0.8);
		float tom = 0.40 + 1.0 * (k.r * 0.65 + k2.r * 0.35);
		// água junta no fundo do sulco quando chove; o resto só fica escuro
		float poca = dentro * smoothstep(0.35, 0.8, mundo_molhado) * smoothstep(0.52, 0.40, k2.a + 0.25 * k.a - 0.25 * fundura);
		c *= tom * mix(1.0, 0.70, gomo * 0.6) * mix(1.0, 0.55, parede * (0.4 + 0.6 * fundura)) * mix(1.0, 1.25, monte * (1.0 - mundo_molhado)) * (1.0 - 0.30 * mundo_molhado) * mix(1.0, 0.45, poca);
		a = clamp(cor.a * 1.05, 0.0, 0.95) * max(dentro, monte * smoothstep(0.95, 0.72, al + 0.22 * (k.a - 0.5)));
		r = mix(mix(0.96, 0.62, mundo_molhado), 0.06, poca); AO = mix(1.0, 0.55, max(parede, dentro * 0.5) * fundura);
	} else if (t == 2) {
		float vida = 1.0 - smoothstep(2.0, 11.0, agora - q.y); a *= vida * (0.8 + 0.3 * n); r = 0.10;
	} else {
		a *= smoothstep(0.62 - cor.a * 0.75, 0.95 - cor.a * 0.6, n * 0.7 + bloco * 0.45) * (1.0 - 0.5 * sulco); c *= 0.8 + 0.5 * n; r = 0.85;
	}
	ALPHA = a * longe; ALBEDO = c * encosta((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz); ROUGHNESS = r; SPECULAR = t == 2 ? 0.6 : t == 1 ? mix(0.12, 0.5, step(r, 0.4)) : 0.3;
	EMISSION = c * postes((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, 1.0);
}
