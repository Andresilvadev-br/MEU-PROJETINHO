shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_add;
global uniform float mundo_noite;
void fragment() { float a = smoothstep(0.5, 0.1, abs(UV.x - 0.5)) * smoothstep(0.0, 0.3, UV.y) * smoothstep(1.0, 0.6, UV.y); ALBEDO = vec3(0.55, 0.62, 0.70) * mix(0.55, 0.14, mundo_noite); ALPHA = a * 0.26; }
