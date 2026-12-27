"""Folha de vistas de qualquer GLB/OBJ/STL, para conferir uma peça ou servir de imagem de entrada da IA.
blender -b -P ver_malha.py -- entrada.glb saida [vistas=3q,frente,esquerda,tras] [lado=512] [liso=1] [giro=0] [fundo=0]"""
import bpy, sys, math, numpy as np
from mathutils import Vector
import os; a = sys.argv[sys.argv.index("--") + 1:]; src, out = map(os.path.abspath, a[:2]); o = dict(q.split("=", 1) for q in a[2:])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; e = src.lower().rsplit(".", 1)[-1]
if e in ("glb", "gltf"): bpy.ops.import_scene.gltf(filepath=src)
elif e == "obj": bpy.ops.wm.obj_import(filepath=src)
elif e == "stl": bpy.ops.wm.stl_import(filepath=src)
else: sys.exit("formato não aceito: " + e)
import re
for x in [x for x in bpy.data.objects if x.type == "MESH" and o.get("sem") and re.search(o["sem"], "/".join([x.name] + [p.name for p in (x.parent, x.parent and x.parent.parent) if p]))]: bpy.data.objects.remove(x)
M = [x for x in bpy.data.objects if x.type == "MESH"]; bpy.context.view_layer.update()
if o.get("liso", "0") == "1":
    m = bpy.data.materials.new("cinza"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs[0].default_value = (.42, .43, .45, 1); b.inputs["Roughness"].default_value = .45
    for x in M: x.data.materials.clear(); x.data.materials.append(m); x.data.shade_smooth()
P = np.array([list(x.matrix_world @ Vector(c)) for x in M for c in x.bound_box]); lo, hi = P.min(0), P.max(0); C = Vector((lo + hi) / 2); R = float(np.linalg.norm(hi - lo)) / 2
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .78, .82, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .7
for rot, en in (((.8, .1, .6), 3.2), ((1.1, 0, -1.9), 1.4), ((1.2, 0, 3.4), 1.0)):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); l.data.energy = en; l.data.angle = .25; l.rotation_euler = rot; sc.collection.objects.link(l)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 70; cam.data.clip_start = R * .01; cam.data.clip_end = R * 100
sc.render.engine = next(k for k in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT") if k in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] or k == "BLENDER_EEVEE")
n = int(o.get("lado", 512)); sc.render.resolution_x = sc.render.resolution_y = n; sc.view_settings.view_transform = "AgX"; sc.render.film_transparent = o.get("fundo", "0") == "1"
V = {"3q": (-40, 22), "frente": (0, 4), "esquerda": (90, 4), "tras": (180, 4), "direita": (-90, 4), "cima": (0, 85), "3qt": (140, 22)}; g = float(o.get("giro", 0))
for v in o.get("vistas", "3q,frente,esquerda,tras").split(","):
    az, el = V[v] if v in V else map(float, v.split("/")); az = math.radians(az + g); el = math.radians(el); d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = C + d * R * 4.15; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}_{v.replace('/', '_')}.png"; bpy.ops.render.render(write_still=True)
print("MEDIDAS", [round(float(q), 4) for q in hi - lo], "FACES", sum(len(x.data.polygons) for x in M))
