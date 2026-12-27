shader_type spatial;
// Superfícies da oficina e do acabamento: ruído triplanar em metros, sem arquivos de textura.
uniform vec3 col : source_color = vec3(0.4);
uniform vec3 col2 : source_color = vec3(0.3);
uniform float rough = 0.6;
uniform float metal = 0.0;
uniform float scale = 3.0;
uniform float contrast = 0.35;
uniform float bump = 0.0;
uniform float bump_scale = 400.0;
uniform float stain = 0.0;
uniform float tread = 0.0;
uniform float brick = 0.0;
uniform float world = 1.0;
varying vec3 wp;
varying vec3 wn;
float h(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float ns(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(mix(mix(h(i), h(i + vec3(1,0,0)), f.x), mix(h(i + vec3(0,1,0)), h(i + vec3(1,1,0)), f.x), f.y), mix(mix(h(i + vec3(0,0,1)), h(i + vec3(1,0,1)), f.x), mix(h(i + vec3(0,1,1)), h(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p) { return ns(p) * 0.5 + ns(p * 2.1 + 5.0) * 0.27 + ns(p * 4.3 + 9.0) * 0.15 + ns(p * 9.1) * 0.08; }
void vertex() { wp = world > 0.5 ? (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz : VERTEX; wn = world > 0.5 ? normalize(mat3(MODEL_MATRIX) * NORMAL) : NORMAL; }
void fragment() {
	float px = length(fwidth(wp)); float a = fbm(wp * scale); vec3 c = mix(col2, col, clamp(0.5 + (a - 0.5) * 2.2 * (contrast + 0.2), 0.0, 1.0)); float r = rough * (0.75 + 0.5 * a * (0.4 + contrast));
	if (stain > 0.0) { float s = smoothstep(0.60, 0.74, fbm(wp * 0.9 + 3.0)); c *= 1.0 - 0.45 * s * stain; r = mix(r, 0.18, s * stain * 0.7); float g = max(step(0.996, fract(wp.x / 3.0)), step(0.996, fract(wp.z / 3.0))); c *= 1.0 - 0.45 * g; }
	if (brick > 0.0) { vec2 u = abs(wn.x) > 0.5 ? wp.zy : wp.xy; u /= vec2(0.39, 0.19); u.x += 0.5 * mod(floor(u.y), 2.0); vec2 f = fract(u); float m = max(step(f.x, 0.022), step(f.y, 0.045)); float v = clamp(1.0 - px * 60.0, 0.0, 1.0); c *= 1.0 - 0.20 * m * brick * v; c *= 0.96 + 0.08 * h(vec3(floor(u), 1.0)); if (wp.y < 1.13) c *= vec3(0.42, 0.44, 0.45); }
	vec3 g3 = vec3(0.0);
	if (tread > 0.0) { vec2 u = wp.xz * 22.0; vec2 cell = floor(u); vec2 f = fract(u) - 0.5; float fl = mod(cell.x + cell.y, 2.0); f = fl > 0.5 ? vec2(f.x + f.y, f.x - f.y) : vec2(f.x - f.y, f.x + f.y); float d = length(f * vec2(1.0, 3.6)); float b = smoothstep(0.46, 0.34, d) * clamp(1.0 - px * 45.0, 0.0, 1.0) * step(0.5, wn.y); c = mix(c, c * 1.7, b * tread); r = mix(r, 0.32, b * tread); g3 += vec3(f.x, 0.0, f.y) * b * 0.5; }
	if (bump > 0.0) { float v = clamp(1.0 - px * bump_scale * 0.7, 0.0, 1.0); if (v > 0.0) { vec3 p = wp * bump_scale; float n0 = ns(p); g3 += (vec3(ns(p + vec3(0.6,0,0)), ns(p + vec3(0,0.6,0)), ns(p + vec3(0,0,0.6))) - n0) * bump * v; } }
	if (dot(g3, g3) > 0.0) { vec3 nw = normalize(wn - g3); NORMAL = normalize((VIEW_MATRIX * vec4(world > 0.5 ? nw : mat3(MODEL_MATRIX) * nw, 0.0)).xyz); if (!FRONT_FACING) NORMAL = -NORMAL; }
	ALBEDO = c; ROUGHNESS = clamp(r, 0.05, 1.0); METALLIC = metal;
}
