"""Prévia rápida de um nó sem montar o carro: blender -b -P previa_v.py -- entrada.npz[;outra.npz] "no1,no2*" prefixo nome=x,y,z:x,y,z:lente[:luz] ...   (câmera e alvo em coordenadas do Studio)."""
import bpy, sys, json, fnmatch, pathlib, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "blender")); from materiais import MAT
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    c, me, ro, co, al, em = (tuple(MAT.get(n, ((.5, 0, .5), 0, .5))) + (0,) * 6)[:6]; m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*c, 1); b["Metallic"].default_value = me; b["Roughness"].default_value = ro; b["Coat Weight"].default_value = co
    if em: b["Emission Color"].default_value = (*c, 1); b["Emission Strength"].default_value = em
    if n not in MAT: print("MATERIAL SEM DEFINICAO", n)
    return m
MAT["leather"] = ((.012,.012,.013),0,.46); MAT["leather_accent"] = ((.085,.086,.092),0,.80); MAT["stitch"] = ((.45,.03,.02),0,.6)
tot = 0
for d, k in [(d, k) for d in map(np.load, a[0].split(";")) for k in d.files]:
    if not k.endswith(".v"): continue
    no, mt = k[:-2].split("|")
    if not any(fnmatch.fnmatch(no, q) for q in a[1].split(",")): continue
    v, f, n = d[k] * [1, -1, 1], d[k[:-2] + ".f"][:, ::-1], d[k[:-2] + ".n"] * [1, -1, 1]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; tot += len(f)
    me = bpy.data.meshes.new(k); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype("f4").ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype("i4").ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype="i4")); me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(n.tolist()); me.materials.append(mat(mt)); m = me.materials[0]; m.use_backface_culling = True; sc.collection.objects.link(bpy.data.objects.new(k, me))
P = lambda s: Vector([float(q) * (-1 if i == 1 else 1) for i, q in enumerate(s.split(","))])
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .105, .115, 1)
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for dv in pr.devices: dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .9; sc.render.resolution_x, sc.render.resolution_y = 1100, 700; sc.render.use_persistent_data = True

for q_ in a[3:]:
    nome, r = q_.split("="); r = r.split(":"); c, t = P(r[0]), P(r[1]); e = float(r[3]) if len(r) > 3 else 1.
    for o in [o for o in sc.collection.objects if o.type in ("LIGHT", "CAMERA")]: bpy.data.objects.remove(o)
    D = (c - t).length; U = Vector((0, 0, 1)); L = (t - c).normalized().cross(U)
    for q, s, en in ((c + U * D * .9 - L * D * .5, .5, 14), (c + U * D * .3 + L * D * .9, .25, 7), (t + U * D * 1.1, .8, 8)):
        l = bpy.data.lights.new("a", "AREA"); l.size = s * D * 1.6; l.energy = en * e * D * D; o = bpy.data.objects.new("a", l); o.location = q; o.rotation_euler = (t - q).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .01; cam.location = c; cam.rotation_euler = (t - c).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = float(r[2])
    sc.render.filepath = a[2] + nome + ".png"; bpy.ops.render.render(write_still=True)
