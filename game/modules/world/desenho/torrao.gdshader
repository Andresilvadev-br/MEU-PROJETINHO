shader_type spatial;
// Torrão, pedrinha e pingo de barro: cada um com a sua forma e o seu tamanho; a maioria é miúda e poucos são grandes, como sai do pneu de verdade.
render_mode cull_disabled, diffuse_burley;
#include "particula.gdshaderinc"
uniform vec4 cor : source_color = vec4(1.0);
uniform float aspero = 0.9;
varying flat float sorte;
void vertex() {
	sorte = fract(sin(float(INSTANCE_ID) * 12.9898 + 4.1) * 43758.5453); float outra = fract(sorte * 91.7);
	mat4 mv; mat3 n; vira(INV_VIEW_MATRIX, VIEW_MATRIX, MODEL_MATRIX, INSTANCE_CUSTOM.x, mix(0.22, 1.0, sorte * sorte * sorte), mv, n);
	VERTEX.x *= mix(0.45, 1.0, outra); MODELVIEW_MATRIX = mv; MODELVIEW_NORMAL_MATRIX = n; lugar = (INV_VIEW_MATRIX * mv * vec4(VERTEX, 1.0)).xyz;
}
void fragment() {
	if (na_cabine(lugar)) { discard; }
	vec2 p = UV * 2.0 - 1.0; float g = ruido(p * 2.3 + sorte * 60.0); float g2 = ruido(p * 6.0 + sorte * 91.0); float r = length(p) + (g - 0.5) * 0.75 + (g2 - 0.5) * 0.28;
	if (r > 0.62) { discard; }
	NORMAL = normalize(NORMAL + vec3(p.x, -p.y, 0.0) * 1.1 + vec3(g2 - 0.5, g - 0.5, 0.0) * 1.2);
	ALBEDO = cor.rgb * (0.7 + 0.6 * g2); ROUGHNESS = aspero; SPECULAR = 0.35;
}
