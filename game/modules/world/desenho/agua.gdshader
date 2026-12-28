shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx, shadows_disabled;
// Rio e mar.
#include "comum.gdshaderinc"
uniform sampler2D fundo : hint_depth_texture, repeat_disable, filter_nearest;
varying vec3 mundo;

void vertex() { mundo = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz + mundo_origem; }

vec2 onda(vec2 p, float t) {
	float e = 0.35; float a = ruido(p + t); return vec2(ruido(p + t + vec2(e, 0.0)) - a, ruido(p + t + vec2(0.0, e)) - a) / e;
}

void fragment() {
	float mar = mix(1.0, smoothstep(9150.0, 9450.0, mundo.x), step(0.5, UV2.x));      // UV2 = 1 no rio, 0 no mar
	float d = -VERTEX.z; float perto = smoothstep(420.0, 20.0, d);
	vec2 g = onda(mundo.xz * 0.9, TIME * 0.55) * 0.10 * perto + onda(mundo.xz * 0.19, -TIME * 0.22) * mix(0.10, 0.22, mar) * smoothstep(2200.0, 100.0, d);
	NORMAL = normalize((VIEW_MATRIX * vec4(-g.x, 1.0, -g.y, 0.0)).xyz);
	float z = texture(fundo, SCREEN_UV).r;
	vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0);
	float prof = clamp(d + q.z / q.w, 0.0, 30.0);
	vec3 c = mix(vec3(0.075, 0.070, 0.035), mix(vec3(0.05, 0.30, 0.29), vec3(0.012, 0.085, 0.13), smoothstep(0.5, 12.0, prof)), mar);
	float esp = mar * smoothstep(1.5, 0.0, prof) * smoothstep(0.35, 0.75, ruido(mundo.xz * 0.5 + vec2(TIME * 0.4, 0.0)));
	ALBEDO = mix(c, vec3(0.85), esp);
	ALPHA = clamp(smoothstep(0.0, 0.9, prof) * 0.45 + 0.55 * smoothstep(0.0, 3.0, prof), 0.0, 1.0);
	ROUGHNESS = mix(0.07, 0.22, smoothstep(50.0, 900.0, d)); SPECULAR = 0.5;
}
