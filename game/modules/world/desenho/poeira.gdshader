shader_type spatial;
// Nuvem de poeira, fumaça de pneu e água levantada.
render_mode blend_mix, depth_draw_never, cull_disabled, specular_disabled, diffuse_burley, shadows_disabled;
#include "particula.gdshaderinc"
uniform vec4 cor : source_color = vec4(1.0);
uniform sampler2D nuvem : source_color, filter_linear_mipmap;
uniform sampler2D fundo : hint_depth_texture, filter_nearest;
void vertex() { mat4 mv; mat3 n; vira(INV_VIEW_MATRIX, VIEW_MATRIX, MODEL_MATRIX, INSTANCE_CUSTOM.x, 1.0, mv, n); MODELVIEW_MATRIX = mv; MODELVIEW_NORMAL_MATRIX = n; lugar = (INV_VIEW_MATRIX * mv * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	if (na_cabine(lugar)) { discard; }
	vec4 t = texture(nuvem, UV) * COLOR; ALBEDO = t.rgb * cor.rgb; BACKLIGHT = vec3(0.75); ROUGHNESS = 1.0;
	vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(fundo, SCREEN_UV).r, 1.0);
	ALPHA = t.a * cor.a * clamp((VERTEX.z - q.z / q.w) / 0.4, 0.0, 1.0) * smoothstep(0.15, 0.9, -VERTEX.z);
}
