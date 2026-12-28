// Partícula de frente para a câmera que nunca aparece dentro da cabine: o que cair no miolo do carro é apagado ponto a ponto.
#include "comum.gdshaderinc"
varying vec3 lugar;

void vira(mat4 inv, mat4 vista, mat4 modelo, float ang, float tam, inout mat4 mv, inout mat3 mvn) {
	float e = length(modelo[0].xyz) * tam; float c = cos(ang); float s = sin(ang);
	mat4 w = mat4(vec4(normalize(inv[0].xyz) * e, 0.0), vec4(normalize(inv[1].xyz) * e, 0.0), vec4(normalize(inv[2].xyz) * e, 0.0), modelo[3]);
	w = w * mat4(vec4(c, -s, 0.0, 0.0), vec4(s, c, 0.0, 0.0), vec4(0.0, 0.0, 1.0, 0.0), vec4(0.0, 0.0, 0.0, 1.0));
	mv = vista * w; mvn = mat3(normalize(mv[0].xyz), normalize(mv[1].xyz), normalize(mv[2].xyz));
}

bool na_cabine(vec3 p) {
	vec2 d = p.xz - carro_pos.xz; vec2 l = abs(vec2(dot(d, carro_eixo.xy), dot(d, vec2(-carro_eixo.y, carro_eixo.x)))); float h = p.y - carro_pos.y;
	return l.x < carro_eixo.z * 0.66 && l.y < carro_eixo.w && h > 0.28 && h < 1.55;
}
