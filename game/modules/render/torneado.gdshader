shader_type spatial;
// Metal passado no torno (face diamantada da roda e pista do disco): o brilho estica em volta do eixo z e as marcas da ferramenta aparecem de perto.
render_mode specular_schlick_ggx;
uniform vec4 albedo_color : source_color = vec4(.77, .78, .80, 1.0);
uniform float metal = .78;                          // parte difusa: micro-riscos do torno espalham a luz do ambiente
uniform float rough = .24;
uniform float anis = .65;
uniform float verniz = .35;
uniform float passo = 1400.0;                        // marcas por metro
uniform float marca = .5;
varying vec3 pos;
float h(float x) { return fract(sin(x * 127.1) * 43758.5453); }
void vertex() {
	pos = VERTEX;
	vec3 t = cross(vec3(0.0, 0.0, 1.0), VERTEX);
	t -= NORMAL * dot(NORMAL, t);
	TANGENT = length(t) > 1e-5 ? normalize(t) : vec3(1.0, 0.0, 0.0);
	BINORMAL = normalize(cross(NORMAL, TANGENT));
}
void fragment() {
	float x = length(pos.xy) * passo, w = fwidth(x), i = floor(x), f = smoothstep(0.0, 1.0, fract(x));
	float n = mix(h(i), h(i + 1.0), f) - .5, k = marca * (1.0 - smoothstep(.35, 1.1, w));
	ALBEDO = albedo_color.rgb * (1.0 + .10 * n * k);
	METALLIC = metal;
	ROUGHNESS = clamp(rough + .14 * n * k, .05, 1.0);
	NORMAL = normalize(NORMAL + BINORMAL * n * k * .05);
	ANISOTROPY = anis;
	CLEARCOAT = verniz;
	CLEARCOAT_ROUGHNESS = .05;
}
