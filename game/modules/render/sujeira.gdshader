shader_type spatial;
// Camada de sujeira por cima do que não é pintura: plástico, vidro, lente, forro e roda. Só existe quando o carro está sujo.
render_mode blend_mix, depth_draw_never, cull_disabled;
#include "sujeira.gdshaderinc"
instance uniform vec3 origem : instance_index(0) = vec3(0.0);
instance uniform float roda : instance_index(1) = -1.0;          // na peça que gira, o barro dela; 0 é lataria, -0.5 só recebe barro, -1 é cabine e fica limpa
instance uniform float eh_roda : instance_index(2) = 0.0;
uniform float forca = 1.0;
uniform bool vidro = false;
varying vec3 op;
varying vec3 on;
void vertex() { op = VERTEX + origem; on = NORMAL; }
void fragment() {
	if (roda < -.9 || (!vidro && !FRONT_FACING)) discard;
	Suja sj; vec3 n = NORMAL;
	if (eh_roda > .5) {          // roda e cubo: película que gruda do aro para o centro, com a casca real
		vec4 k = texture(casca, op.xy * 2.4 + op.z); float r = length(op.xy); float m = roda * (.55 + 1.5 * r);
		sj.tom = k.r; sj.relevo = k.gb * 2.0 - 1.0; sj.barro = smoothstep(.98 - m, 1.30 - m, k.a * .55 + texture(jato, op.xy * 1.3).b * .6); sj.grosso = sj.barro * k.a; sj.poeira = clamp(dirt * (.35 + .5 * texture(jato, op.yx * .9).b), 0.0, .8);
	} else {
		sj = sujeira(op, on);
		if (roda < -.2 || (!vidro && dot(on, op - vec3((eixos.x + eixos.y) * .5, .75, 0.0)) < 0.0)) sj.poeira = 0.0;          // o que olha para dentro do carro não pega poeira
	}
	float a = max(sj.barro, sj.poeira) * forca;
	if (a < .01) discard;
	if (sj.barro > .02) {
		vec3 dx = dFdx(VERTEX), dy = dFdy(VERTEX); vec3 r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1);
		vec3 gr = sign(det) * (dFdx(sj.grosso) * r1 + dFdy(sj.grosso) * r2) * .006 * clamp(1.0 - length(fwidth(op)) * 90.0, 0.0, 1.0);
		n = normalize(abs(det) * n - gr + n * 1e-9);
		NORMAL = n;
	}
	ALBEDO = mix(cor_poeira(sj), cor_barro(sj), sj.barro); ROUGHNESS = mix(.95, aspero_barro(sj), sj.barro); SPECULAR = .35; ALPHA = a;
}
