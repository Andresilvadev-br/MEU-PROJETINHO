shader_type spatial;
render_mode cull_disabled, diffuse_burley, specular_schlick_ggx;
// Tudo que é construído: um material só para a cidade inteira.
// UV2.x = camada da textura; UV2.y = sorteio da janela, ou -1 para lâmpada. COLOR = tinta.
#include "comum.gdshaderinc"
uniform sampler2DArray cor : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray relevo : repeat_enable, filter_linear_mipmap_anisotropic;
varying flat float camada;
varying flat float sorte;

void vertex() {
	camada = floor(UV2.x + 0.5);
	sorte = UV2.y;
}

void fragment() {
	vec4 c = texture(cor, vec3(UV, camada));
	vec4 r = texture(relevo, vec3(UV, camada));
	vec3 n = normalize(NORMAL);
	// base tangente tirada das derivadas: poupa um atributo por vértice
	vec3 dx = dFdx(VERTEX); vec3 dy = dFdy(VERTEX); vec2 ux = dFdx(UV); vec2 uy = dFdy(UV);
	vec3 px = cross(dy, n); vec3 py = cross(n, dx);
	vec3 t = px * ux.x + py * uy.x; vec3 b = px * ux.y + py * uy.y;
	float k = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-12));
	vec2 m = (r.xy * 2.0 - 1.0) * smoothstep(90.0, 25.0, -VERTEX.z);
	NORMAL = normalize(n + (t * m.x - b * m.y) * k);
	ALBEDO = c.rgb * mix(vec3(1.0), COLOR.rgb, c.a);
	float cima = clamp((INV_VIEW_MATRIX * vec4(n, 0.0)).y, 0.0, 1.0);
	float mol = mundo_molhado * (0.35 + 0.65 * cima);
	ALBEDO *= 1.0 - 0.32 * mol * step(0.3, r.b);
	ROUGHNESS = mix(r.b, 0.12, mol * 0.75);
	SPECULAR = 0.45;
	METALLIC = 0.0;
	EMISSION = ALBEDO * postes((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, cima);
	if (sorte < -0.5) {
		EMISSION += COLOR.rgb * 9.0 * mundo_noite;
	} else if (r.a > 0.05) {
		if (camada > 31.5 && camada < 59.5) {
			EMISSION += c.rgb * r.a * 3.0 * mundo_noite;
		} else {
			vec2 q = floor(UV * vec2(1.0, 0.9999));
			float h = acaso(q + vec2(floor(sorte * 7.0), sorte));
			vec3 luz = mix(vec3(1.0, 0.70, 0.38), vec3(0.80, 0.90, 1.0), step(0.72, fract(h * 17.0)));
			EMISSION += luz * r.a * step(h, 0.34) * (0.5 + fract(h * 41.0)) * 1.1 * mundo_noite * (0.45 + c.rgb);
		}
	}
}
