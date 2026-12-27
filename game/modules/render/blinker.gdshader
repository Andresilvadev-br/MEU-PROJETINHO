shader_type spatial;
// Seta: a mesma malha tem os dois lados; o lado sai da posição local.
uniform float left = 0.0;
uniform float right = 0.0;
uniform float side_only = 0.0;
varying float sz;
void vertex() { sz = VERTEX.z; }
void fragment() { float on = side_only > 0.5 ? left : (side_only < -0.5 ? right : (sz > 0.0 ? left : right)); ALBEDO = vec3(0.55, 0.20, 0.02); ROUGHNESS = 0.3; EMISSION = vec3(1.0, 0.33, 0.02) * on * 7.0; }
