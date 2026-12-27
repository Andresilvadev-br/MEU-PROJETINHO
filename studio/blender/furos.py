"""Procura furos vistos de dentro da cabine, sem abrir o jogo: blender -b -P furos.py -- model.glb x,y,z_do_volante
O jogo não desenha o avesso das faces. Um raio que sai do carro sem cruzar nenhuma face virada para o olho é um furo; a peça listada é a que devia estar tapada."""
import bpy, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); V, F, nome = [], [], []
fora = ("seat", "steering", "kit_"); dupla = ("glass", "black", "gloss_black", "clad")                # materiais de duas faces em material_lib.gd
for o in bpy.data.objects:
    if o.type != "MESH" or o.name.startswith(fora) or (o.parent and o.parent.name.startswith(fora)): continue
    n0 = len(V); M = o.matrix_world; V += [M @ v.co for v in o.data.vertices]; mt = [m.name if m else "" for m in o.data.materials]
    for p in o.data.polygons: F.append([n0 + i for i in p.vertices]); nome.append(o.name.split(".")[0] + "|" + mt[p.material_index])
T = BVHTree.FromPolygons(V, F); st = bpy.data.objects["steering"].matrix_world.translation
for quem, o in (("motorista", st + Vector((0, -.55, .28))), ("carona", Vector((-st.x, st.y - .55, st.z + .28))), ("atras", st + Vector((0, -1.25, .28)))):
    c, tot = {}, 0
    for ie in range(-50, 3):
        for ia in range(240):
            e, z = math.radians(ie * 1.5), math.radians(ia * 1.5); d = Vector((math.cos(e) * math.cos(z), math.cos(e) * math.sin(z), math.sin(e))); p = o.copy(); prim = None; tot += 1; ok = False
            for _ in range(60):
                h, n, i, q = T.ray_cast(p, d)
                if h is None: break
                if n.dot(d) < 0 or nome[i].split("|")[1].startswith(dupla): ok = True; break
                prim = prim or (nome[i], h.copy()); p = h + d * 1e-4
            if not ok and prim: c.setdefault(prim[0], []).append(prim[1])
    print("FURO", quem, sum(len(q) for q in c.values()), "de", tot)
    for k, p in sorted(c.items(), key=lambda t: -len(t[1])): print("FURO   ", k, len(p), [tuple(round(f(q[i] for q in p), 2) for i in range(3)) for f in (min, max)])
    g = {}
    for k, p in c.items():
        for h in p: t = (k, round(h.x / .15) * .15, round(h.y / .3) * .3, round(h.z / .15) * .15); g[t] = g.get(t, 0) + 1
    for t, n in sorted(g.items(), key=lambda t: -t[1])[:14]: print("GRUPO   ", quem, n, t[0], [round(q, 2) for q in t[1:]])
