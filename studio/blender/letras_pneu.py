"""Letras em relevo dos pneus: usa a fonte livre que vem no Blender e grava cada letra já em triângulos, para o jogo não depender das fontes do computador.
blender -b --factory-startup -P letras_pneu.py -- saida.json"""
import bpy, json, sys
CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/().-%&"; out = {}
def glifo(c):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = c; cu.size = 1; cu.resolution_u = 3; cu.offset = .018; cu.extrude = .5; cu.bevel_depth = 0
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); d = bpy.context.evaluated_depsgraph_get(); d.update(); m = bpy.data.meshes.new_from_object(o.evaluated_get(d)); m.calc_loop_triangles(); return o, m
o, m = glifo("H"); alt = max(v.co.y for v in m.vertices)
def largura(s): o, m = glifo(s); return max(v.co.x for v in m.vertices) - min(v.co.x for v in m.vertices)
hh = largura("HH") - largura("H")
for c in CH:
    o, m = glifo(c); V, N, I = [], [], []
    for t in m.loop_triangles:
        n = t.normal
        if n.z < -.5: continue                                # o verso fica dentro da borracha
        for k in t.vertices: p = m.vertices[k].co; V += [round(p.x / alt, 4), round(p.y / alt, 4), 1 if p.z > 0 else 0]; N += [round(n.x, 3), round(n.y, 3), round(n.z, 3)]
    out[c] = dict(a=round((largura("H" + c + "H") - largura("HH")) / alt, 4), v=V, n=N)
out[" "] = dict(a=.42, v=[], n=[])
json.dump(out, open(sys.argv[sys.argv.index("--") + 1], "w"), separators=(",", ":")); print("letras", len(out), "triângulos", sum(len(q["v"]) // 9 for q in out.values()))
