"""Fotografa o carro já montado, sem abrir o jogo: blender -b -P previa_glb.py -- model.glb prefixo x,y,z_do_volante "nome;x,y,z;x,y,z;lente;esconder1,esconder2" ...   (coordenadas do Studio, y positivo = esquerda)."""
import bpy, sys, fnmatch
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=a[0]); sc = bpy.context.scene
for m in bpy.data.materials:
    m.use_backface_culling = True
    if m.name.startswith("glass"): m.blend_method = "BLEND"; b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Alpha"].default_value = .05
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .58, .62, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.1
st = bpy.data.objects["steering"].matrix_world.translation; piv = [float(q) for q in a[2].split(",")]
def P(s): x, y, z = [float(q) for q in s.split(",")]; return Vector((-y, st.y - (x - piv[0]), z - piv[2] + st.z))                # o carro montado tem outra origem e a frente em +Y
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
l = bpy.data.lights.new("a", "POINT"); l.energy = 9; l.shadow_soft_size = .25; luz = bpy.data.objects.new("a", l); sc.collection.objects.link(luz)
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = True; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
for dv in pr.devices: dv.use = dv.type == "OPTIX"
sc.cycles.device = "GPU"; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = .6; sc.render.resolution_x, sc.render.resolution_y = 1100, 700; sc.render.use_persistent_data = True
for q in a[3:]:
    n, c, t, lente, esc = (q.split(";") + [""])[:5]; c, t = P(c), P(t); cam.location = c; cam.rotation_euler = (t - c).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = float(lente); luz.location = c + Vector((0, 0, .12))
    for o in bpy.data.objects:
        if o.type == "MESH": o.hide_render = any(fnmatch.fnmatch(o.name, e) or (o.parent and fnmatch.fnmatch(o.parent.name, e)) for e in esc.split(",") if e)
    sc.render.filepath = f"{a[1]}{n}.png"; bpy.ops.render.render(write_still=True)
