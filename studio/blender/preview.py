"""Render de inspeção: blender -b -P preview.py -- entrada.npz saida vistas(frente,lado,...)"""
import bpy, sys, numpy as np, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; src, out, views = a[0], a[1], a[2].split(",")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, col, met=0, rough=.4, coat=0, trans=0, emit=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*col, 1); b["Metallic"].default_value = met; b["Roughness"].default_value = rough
    b["Coat Weight"].default_value = coat; b["Coat Roughness"].default_value = .03; b["Alpha"].default_value = 1 - trans
    if emit: b["Emission Color"].default_value = (*col, 1); b["Emission Strength"].default_value = emit
    return m
M = {"paint": mat("paint", (.33, .035, .03), .55, .32, 1), "glass": mat("glass", (.01, .012, .014), 0, .03, 1), "black": mat("black", (.018, .018, .02), 0, .55),
     "gloss": mat("gloss", (.006, .006, .007), 0, .08, 1), "lens": mat("lens", (.75, .78, .8), .2, .08, 1), "red": mat("red", (.35, .005, .008), 0, .08, 1), "open": mat("open", (.004, .004, .004), 0, .9), "metal": mat("metal", (.6, .61, .63), 1, .25)}
def pick(k):
    for p, m in (("glass", "glass"), ("lens_tail", "red"), ("lens", "lens"), ("open", "open"), ("clad", "black"), ("skid", "metal"), ("roof", "gloss"), ("seal", "gloss"), ("trim", "gloss"), ("tire", "black"), ("rim", "metal"), ("inner", "open")):
        if k.startswith(p): return M[m]
    return M["paint"]
d = np.load(src)
for k in sorted({n[:-2] for n in d.files if n != 'rodas'}):
    v, f, n = d[k + ".v"], d[k + ".f"], d[k + ".n"]; me = bpy.data.meshes.new(k)
    me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3)); me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(n.tolist())
    me.materials.append(pick(k)); sc.collection.objects.link(bpy.data.objects.new(k, me))
RD = d["rodas"] if "rodas" in d.files else (.855, 3.421, .329, .765, .215); X1, X2, RW, HT, RR = map(float, RD)
if "rodas" not in a:
    for x in (X1, X2):
        for s in (1, -1):
            bpy.ops.mesh.primitive_torus_add(major_radius=RW - .057, minor_radius=.057, location=(x, s * HT, RW), rotation=(math.pi / 2, 0, 0), major_segments=64); o = bpy.context.object; o.scale.z = 1.9; o.data.materials.append(M["black"])
            bpy.ops.mesh.primitive_cylinder_add(radius=RR, depth=.20, location=(x, s * HT, RW), rotation=(math.pi / 2, 0, 0), vertices=64); bpy.context.object.data.materials.append(M["metal"])
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat("chao", (.10, .10, .105), 0, .35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.035, .038, .045, 1)
def area(loc, size, e, tgt=(2.1, 0, .6)):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = e; o = bpy.data.objects.new("a", l); o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
area((2.1, 0, 4.2), (5.5, 1.2), 380); area((2.1, 4.5, 2.6), (6, .9), 260); area((2.1, -4.5, 2.6), (6, .9), 260); area((-4, 0, 2.4), (3.4, .8), 170); area((8.3, 0, 2.4), (3.4, .8), 170)
V = {"tq_f": ((-3.6, 3.9, 1.45), (2.0, 0, .62), 48), "tq_r": ((7.8, 4.0, 1.7), (2.3, 0, .66), 48), "lado": ((2.13, 9.5, .95), (2.13, 0, .72), 70), "frente": ((-7.5, 0, .95), (0, 0, .7), 85), "tras": ((11.8, 0, 1.05), (4, 0, .75), 85), "topo": ((2.13, 0.01, 10), (2.13, 0, 0), 70),
     "farol": ((-1.6, 1.75, .95), (.35, .55, .65), 50), "cima_f": ((-3.2, 1.2, 3.1), (1.4, 0, .7), 50), "porta": ((2.3, 3.2, 1.1), (2.3, .8, .8), 45), "lanterna": ((5.9, 1.6, 1.2), (3.9, .5, .85), 50)}
sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for dv in pr.devices: dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .6
sc.render.resolution_x, sc.render.resolution_y = 960, 540
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
for vname in views:
    loc, tgt, lens = V[vname]; cam.location = loc; cam.data.lens = lens; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f"{out}_{vname}.png"; bpy.ops.render.render(write_still=True)
