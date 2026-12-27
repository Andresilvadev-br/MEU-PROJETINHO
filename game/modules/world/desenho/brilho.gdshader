shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
// Ponto de luz de cada poste, visível de qualquer distância. De longe não fica menor que um pixel e pouco: por isso a cidade acesa aparece no horizonte.
#include "comum.gdshaderinc"
uniform float neblina = 0.0001;
varying vec3 cor;
varying float forca;

void vertex() {
	vec3 c = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float d = length(c);
	float px = d * 2.0 / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);
	float real = 0.55; float raio = max(real, px * 2.2);
	forca = mundo_noite * exp(-d * neblina * 0.7) * max(pow(real / raio, 1.2), 0.10) * smoothstep(6.0, 30.0, d) * smoothstep(9000.0, 6000.0, d);
	cor = COLOR.rgb;
	c *= 1.0 - min(0.7 / max(d, 1.0), 0.5);                  // um pouco à frente da luminária, para ela não tapar
	POSITION = forca < 0.002 ? vec4(2.0, 2.0, 2.0, 1.0) : PROJECTION_MATRIX * vec4(c + vec3(VERTEX.xy * raio * 2.0, 0.0), 1.0);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float a = smoothstep(0.45, 0.0, r) * 3.0 + pow(max(1.0 - r, 0.0), 2.5) * 0.5;
	ALBEDO = cor * a * forca;
}
