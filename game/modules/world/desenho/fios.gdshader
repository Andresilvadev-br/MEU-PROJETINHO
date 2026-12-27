shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled;
// Fio aéreo: fita que nunca fica mais fina que um ponto da tela; o que faltar de largura vira transparência.
// A direção do fio vem na normal e o lado, em UV.x.
varying float forca;

void vertex() {
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	vec3 d = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	float um = -v.z * 2.0 / (PROJECTION_MATRIX[1][1] * VIEWPORT_SIZE.y);
	float real = 0.014; float l = max(real, um * 0.6);
	forca = clamp(real / l, 0.0, 1.0) * smoothstep(320.0, 200.0, -v.z);
	v.xyz += normalize(cross(d, normalize(v.xyz))) * UV.x * l;
	POSITION = PROJECTION_MATRIX * v;
}

void fragment() { ALBEDO = vec3(0.018); ALPHA = forca; }
