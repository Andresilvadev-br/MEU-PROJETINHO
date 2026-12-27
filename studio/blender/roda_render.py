"""Estúdio de fotografia das rodas: blender -b -P roda_render.py -- entrada.npz saida vistas [cena.blend] [extras.npz ...]
As partes chegam com o nome do material. Eixo da roda em y, face para +y."""
import bpy, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; src, out, views = a[0], a[1], a[2].split(","); blend = a[3] if len(a) > 3 and a[3] != "-" else ""; extra = a[4:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
#            cor                 metal rug  verniz anis
MAT = dict(rim_face=((.80, .81, .83), 1, .23, .35, .7), rim_pocket=((.010, .010, .011), .2, .22, .9, 0), rim_satin=((.060, .062, .067), .85, .36, .35, 0), rim_barrel=((.030, .030, .032), .5, .42, .2, 0), rim_cap=((.012, .012, .013), .2, .25, .8, 0), rim_silver=((.55, .56, .58), .95, .30, .7, 0), rim_chrome=((.86, .87, .89), 1, .05, 0, 0), rim_matte=((.016, .016, .017), .2, .62, 0, 0), rim_black=((.006, .006, .007), 0, .10, 1, 0),
    chrome=((.80, .81, .83), 1, .09, 0, 0), emblem=((.85, .86, .88), 1, .14, 0, 0), metal_dark=((.075, .077, .082), .9, .38, 0, 0), alu=((.55, .56, .57), 1, .38, 0, 0), rubber=((.0085, .0085, .009), 0, .74, 0, 0), rubber_part=((.012, .012, .012), 0, .6, 0, 0), letter=((.020, .020, .021), 0, .62, 0, 0), disc=((.42, .42, .43), 1, .28, 0, .8), disc_hat=((.24, .235, .23), .9, .5, 0, 0), caliper=((.36, .37, .38), .7, .45, .1, 0), pad=((.05, .045, .04), .1, .85, 0, 0), black=((.012, .012, .013), 0, .7, 0, 0))
def mat(k):
    if k in bpy.data.materials: return bpy.data.materials[k]
    c, me, ro, co, an = MAT.get(k, MAT["metal_dark"]); m = bpy.data.materials.new(k); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]; i = b.inputs
    i["Base Color"].default_value = (*c, 1); i["Metallic"].default_value = me; i["Roughness"].default_value = ro; i["Coat Weight"].default_value = co; i["Coat Roughness"].default_value = .04
    if an:                                              # torneado: o brilho estica em volta do eixo
        i["Anisotropic"].default_value = an; t = N.new("ShaderNodeTangent"); t.direction_type = "RADIAL"; t.axis = "Y"; L.new(t.outputs[0], i["Tangent"])
    if k in ("rubber", "letter"):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 900; b2 = N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value = .12; b2.inputs["Distance"].default_value = .0004; L.new(n.outputs[0], b2.inputs["Height"]); L.new(b2.outputs[0], i["Normal"])
    return m
def poe(d, pref=""):
    for k in sorted({n[:-2] for n in d.files if n.endswith(".v")}):
        v, f, n = d[k + ".v"], d[k + ".f"], d[k + ".n"]
        if not len(f): continue
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]      # triângulo com vértice repetido derruba o Blender
        v = np.c_[-v[:, 0], v[:, 1], v[:, 2]] if False else v; me = bpy.data.meshes.new(pref + k); me.vertices.add(len(v)); me.vertices.foreach_set("co", v.astype("f4").ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.astype("i4").ravel())
        me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype="i4")); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(n.tolist())
        me.materials.append(mat(k.split("|")[-1])); sc.collection.objects.link(bpy.data.objects.new(pref + k, me))
poe(np.load(src)); [poe(np.load(e), "x_") for e in extra]
z0 = min((min(v.co.z for v in o.data.vertices) for o in sc.objects if o.type == "MESH"), default=-.33)
def simples(nome, cor, r):
    m = bpy.data.materials.new(nome); m.use_nodes = True; i = m.node_tree.nodes["Principled BSDF"].inputs; i["Base Color"].default_value = (*cor, 1); i["Roughness"].default_value = r; return m
bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, z0)); bpy.context.object.data.materials.append(simples("chao", (.16, .165, .175), .45))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.055, .058, .065, 1)
def area(loc, size, e, tgt=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = e; o = bpy.data.objects.new("a", l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
area((-.9, 1.3, 1.5), (1.4, .5), 26); area((1.5, 1.2, .5), (.35, 1.4), 15); area((0, 2.3, .1), (2.6, .25), 7); area((-.2, -.9, 1.1), (1.2, .5), 12)
V = dict(frente=((0, 2.3, .02), (0, 0, 0), 112), tq=((-1.05, 1.35, .28), (0, .0, -.005), 88), tq2=((1.15, 1.2, .12), (0, 0, 0), 70), perto=((-.30, .62, .17), (.015, .05, .075), 60), pneu=((-.62, .60, .30), (-.05, .02, .20), 62), banda=((-1.0, .10, .20), (0, 0, .03), 62), tras=((.7, -1.5, .3), (0, 0, 0), 70), freio=((-.45, .75, .15), (.05, 0, 0), 60))
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for dv in pr.devices: dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .55; sc.render.resolution_x = sc.render.resolution_y = 900
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
if blend: bpy.ops.wm.save_as_mainfile(filepath=blend)
for q in views:
    loc, tgt, lens = V[q]; cam.location = loc; cam.data.lens = lens; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = f"{out}_{q}.png"; bpy.ops.render.render(write_still=True)
