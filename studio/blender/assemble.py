"""Projetinho Studio — montagem no Blender: hierarquia, pivôs, LODs, exportação GLB e renders.
blender -b -P assemble.py -- modulos=a,b glb=saida.glb views=... out=prefixo lod=1 """
import bpy, sys, json, math, numpy as np, pathlib
from mathutils import Vector, Matrix
A = dict(a.split("=", 1) for a in sys.argv[sys.argv.index("--") + 1:]); import os; W = pathlib.Path(__file__).parents[1] / "workspace" / os.environ.get("STUDIO_OBRA", "")
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sys.path.insert(0, str(pathlib.Path(__file__).parent)); from materiais import MAT
def cam_ref(vn, cam):
    """Vistas ref_*: usa a câmera calculada por camfoto.py para sobrepor o modelo à foto."""
    if not vn.startswith("ref_"): return
    from mathutils import Matrix
    c = json.loads((W / f"cam_{vn[4:]}.json").read_text()); cam.matrix_world = Matrix.Translation(c["loc"]) @ Matrix(c["rot"]).to_4x4(); cam.data.lens = c["lens"]; cam.data.shift_x = -c.get("cx", 0) / 1280; cam.data.shift_y = c.get("cy", 0) / 1280; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.render.resolution_percentage = 100
def material(n):
    if n in bpy.data.materials: return bpy.data.materials[n]
    c, me, ro, co, al, em = (tuple(MAT.get(n, ((.5, 0, .5), 0, .5))) + (0,) * 6)[:6] if len(MAT.get(n, ())) >= 3 else ((.5, 0, .5), 0, .5, 0, 0, 0)
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = (*c, 1); b["Metallic"].default_value = me; b["Roughness"].default_value = ro; b["Coat Weight"].default_value = co; b["Coat Roughness"].default_value = .03; b["Alpha"].default_value = 1 - al
    if em: b["Emission Color"].default_value = (*c, 1); b["Emission Strength"].default_value = em
    if n not in MAT: print("MATERIAL SEM DEFINICAO", n)
    return m
OBJ, NODES, PARTS = {}, {}, {}
EIXO = [float(q) for q in A.get("eixos", ".855,3.421,.766,.329").split(",")]      # eixo dianteiro, traseiro, meia bitola, altura do cubo
import fnmatch
from mathutils.bvhtree import BVHTree
LIM = json.loads(A.get("partes", "{}")) if "glb" in A else {}
def dec(v, f, lim):
    """Reduz uma peça sozinha, antes de juntar: a pintura e as frestas nunca são tocadas. Recalcula as normais com quebra nas quinas."""
    _, i, inv = np.unique(np.round(v / 2e-5).astype(np.int64), axis=0, return_index=True, return_inverse=True); f = inv.ravel()[f]; v = v[i]; f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]
    me = bpy.data.meshes.new("r"); me.from_pydata(v.tolist(), [], f.tolist()); me.validate(); o = bpy.data.objects.new("r", me); sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o
    md = o.modifiers.new("d", "DECIMATE"); md.ratio = min(1, lim / len(f)); md.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d"); me = o.data
    arv = BVHTree.FromPolygons(v.tolist(), f.tolist()); solto = 0      # a redução às vezes atira um vértice para longe e cria uma ponta: ele volta à superfície original
    for q in me.vertices:
        c, _, _, d = arv.find_nearest(q.co)
        if c is not None and d > .003: q.co = c; solto += 1
    if solto: print(f"REDUCAO {solto} vértices devolvidos à superfície")
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); ruim = []        # e triângulo comprido que atravessa o ar, longe da superfície, sai
    for p in bm.faces:
        for e in p.edges:
            if e.calc_length() > .02 and arv.find_nearest((e.verts[0].co + e.verts[1].co) / 2)[3] > .004: ruim.append(p); break
    if ruim: print(f"REDUCAO {len(ruim)} triângulos soltos removidos"); bmesh.ops.delete(bm, geom=ruim, context="FACES"); bm.to_mesh(me)
    bm.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.set_sharp_from_angle(angle=.70); n = len(me.loops); a, b, c = np.empty(n, "i4"), np.empty(n * 3, "f4"), np.empty(len(me.vertices) * 3, "f4")
    me.loops.foreach_get("vertex_index", a); me.corner_normals.foreach_get("vector", b); me.vertices.foreach_get("co", c); b = b.reshape(-1, 3); _, i, inv = np.unique(np.c_[a, np.round(b * 400).astype(int)], axis=0, return_index=True, return_inverse=True)
    out = c.reshape(-1, 3)[a[i]], inv.ravel().reshape(-1, 3), b[i]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return out
def load(mod):
    """Junta as peças de todos os módulos por nó (a porta tem lataria no exterior e forro no interior).
    Os geradores usam y positivo = lado esquerdo do carro. Com x para trás e z para cima isso é um sistema
    canhoto, então aqui y é espelhado: no Blender e no jogo o motorista fica à esquerda, como no Brasil.
    As rodas são modeladas com a face externa em +y e não são espelhadas."""
    d = np.load(W / f"{mod}.npz"); mir = mod != "wheels"; s = np.array([1, -1, 1]) if mir else np.ones(3)
    for n, meta in json.loads(str(d["nodes"])).items():
        meta["pivot"] = [float(a) for a in np.array(meta["pivot"]) * s]
        for q in ("axis", "normal"):
            if q in meta: meta[q] = [float(a) for a in np.array(meta[q]) * s]
        old = NODES.get(n)
        if old is None: NODES[n] = meta
        elif any(meta["pivot"]) and any(old["pivot"]) and not np.allclose(meta["pivot"], old["pivot"]): raise SystemExit(f"Error: pivôs diferentes para {n}")
        elif any(meta["pivot"]): NODES[n] = {**old, **meta}
    for key in d.files:
        if key.endswith(".v"):
            n, mt = key[:-2].split("|"); f = d[key[:-2] + ".f"]
            lim = next((q for k_, q in LIM.items() if fnmatch.fnmatch(f"{mod}|{n}|{mt}", k_)), 0)
            if lim and len(f) > lim * 1.1:
                v, f, nn = dec(d[key] * s, f[:, ::-1] if mir else f, lim); PARTS.setdefault(n, []).append((mt, v, f, nn)); continue
            PARTS.setdefault(n, []).append((mt, d[key] * s, f[:, ::-1] if mir else f, d[key[:-2] + ".n"] * s))
def build(n):
    meta = NODES[n]; pv = np.array(meta["pivot"]); me = bpy.data.meshes.new(n); V, F, N, MI, names = [], [], [], [], []; o = 0
    for mt, v, f, nn in PARTS.get(n, []):
        if mt not in names: names.append(mt); me.materials.append(material(mt))
        V.append(v - pv); F.append(f + o); N.append(nn); MI.append(np.full(len(f), names.index(mt))); o += len(v)
    if V:
        v, f, nn, mi = np.concatenate(V).astype("f4"), np.concatenate(F).astype("i4"), np.concatenate(N), np.concatenate(MI).astype("i4")
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0]); q = np.sort(f, 1); u = np.zeros(len(f), bool); u[np.unique(q, axis=0, return_index=True)[1]] = True; ok &= u; f, mi = f[ok], mi[ok]      # triângulo com vértice repetido derruba o Blender ao receber as normais
        me.vertices.add(len(v)); me.vertices.foreach_set("co", v.ravel()); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 3, dtype="i4")); me.polygons.foreach_set("material_index", mi); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); me.normals_split_custom_set_from_vertices(nn.tolist())
    ob = bpy.data.objects.new(n, me if V else None); sc.collection.objects.link(ob); ob["pivot"] = meta["pivot"]; ob["parent_name"] = meta["parent"]; OBJ[n] = ob
    for kk, vv in meta.items():
        if kk not in ("pivot", "parent"): ob[kk] = vv
def text(node, body, size, loc, rot, mat, ext=.0012, seat=None):
    """Texto vira malha comum, somada às peças do nó antes de montar o objeto."""
    cu = bpy.data.curves.new("t", "FONT"); cu.body = body; cu.size = size; cu.extrude = ext; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.resolution_u = 3; cu.space_character = 1.15; o = bpy.data.objects.new("t", cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(o.matrix_world); me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); f = np.array([q.vertices[:] for q in me.loop_triangles]); 
    if seat:                                             # assenta cada letra na chapa, acompanhando a curva
        from mathutils.bvhtree import BVHTree
        T = []
        for q in PARTS[node]:
            if q[0] == seat: T.append((q[1], q[2]))
        off = np.cumsum([0] + [len(a) for a, _ in T]); bv = BVHTree.FromPolygons(np.concatenate([a for a, _ in T]).tolist(), np.concatenate([b + o_ for (_, b), o_ in zip(T, off)]).tolist())
        from mathutils import Euler
        fr = Euler(rot).to_matrix() @ Vector((0, 0, 1)); fr_ = np.array(fr)          # para onde a letra olha: traseira, frente ou lateral
        for i, p in enumerate(v):
            d = float((p - np.array(loc)) @ fr_); h, n_, _, _ = bv.ray_cast(Vector(p - fr_ * d) + fr * 6, -fr)
            if h is not None: v[i] = np.array(h + (n_ if n_.dot(fr) > 0 else -n_) * (d + ext * 1.2))
    t = v[f]; nn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
    PARTS[node].append((mat, t.reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3), np.repeat(nn, 3, 0))); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
for m in A["modulos"].split(","): load(m)
def plate(node, side):
    v = np.concatenate([p[1] for p in PARTS[node] if p[0] == "plate"]); return (v[:, 0].max() if side > 0 else v[:, 0].min()) + side * .0004, (v[:, 2].min() + v[:, 2].max()) / 2 - .004
if "exterior" in A["modulos"]:
    TR = "bumper_r" if any(q[0] == "plate" for q in PARTS.get("bumper_r", [])) else "tailgate"      # a placa de trás fica na tampa ou no para-choque
    A_PL = plate(TR, 1) + plate("bumper_f", -1); R = lambda d: (math.pi / 2, 0, math.radians(90 + d)); TX = json.loads(A.get("textos", "{}"))
    if TX.get("placa"): text(TR, TX["placa"], .076, (A_PL[0], 0, A_PL[1]), R(0), "black", .0006); text("bumper_f", TX["placa"], .080, (A_PL[2], 0, A_PL[3]), R(180), "black", .0006)
    for q in TX.get("letreiros", []): text(q["no"], q["texto"], q["altura"], q["pos"], [math.radians(a) for a in q["rot"]], q.get("material", "trim_silver"), q.get("relevo", .0014), q.get("assenta"))
for n in NODES: build(n)
for n, o in OBJ.items():       # posiciona pelos pivôs e monta a hierarquia
    p = o["parent_name"]; pv = Vector(o["pivot"])
    if p: o.parent = OBJ[p]; o.location = pv - Vector(OBJ[p]["pivot"])
    else: o.location = pv
def tris(o): return len(o.data.loop_triangles) if o.data else 0
if "glb" in A:
    limits = json.loads(A.get("limits", "{}"))
    for n, o in OBJ.items():
        if not o.data: continue
        o.data.calc_loop_triangles(); t = tris(o); lim = limits.get(n) or next((v for k_, v in limits.items() if k_.endswith("*") and n.startswith(k_[:-1])), 0)
        if lim and t > lim * 1.1:
            bpy.context.view_layer.objects.active = o; md = o.modifiers.new("d", "DECIMATE"); md.ratio = lim / t; md.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d"); print(f"reduzido {n}: {t} -> {lim}")
    root = bpy.data.objects.new("root", None); sc.collection.objects.link(root)
    for o in list(OBJ.values()):
        if not o.parent: o.parent = root
    # Godot: -z à frente. x do Studio (para trás) vira +z; centro entre os eixos na origem.
    root.rotation_euler = (0, 0, -math.pi / 2); root.location = (0, float(A.get("origem", 2.138)), 0)
    # peças trocáveis: cada uma vai para o próprio arquivo e sai do carro
    OPT = dict(export_format="GLB", export_apply=False, export_yup=True, export_extras=True, export_animations=False, export_texcoords=False, export_tangents=False, use_selection=True); fora = set()
    def grava(path, names):
        bpy.ops.object.select_all(action="DESELECT"); root.select_set(True); [OBJ[n].select_set(True) for n in names]; pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True); bpy.ops.export_scene.gltf(filepath=path, **OPT); print("PECA", path, pathlib.Path(path).stat().st_size >> 10, "KB", sum(tris(OBJ[n]) for n in names), "tri")
    for path, names in json.loads(A.get("pecas", "{}")).items(): grava(path, names); fora |= set(names)
    fora |= {n for n in OBJ if any(fnmatch.fnmatch(n, q) for q in filter(None, A.get("fora", "").split(",")))}
    grava(A["glb"], [n for n in OBJ if n not in fora])
    print("GLB", pathlib.Path(A["glb"]).stat().st_size >> 20, "MB", sum(tris(o) for o in OBJ.values()), "tri")
if "views" in A:
    hide = set(A.get("hide", "").split(",")); show = set(A.get("show", "").split(","))
    var = ("exhaust_dual", "exhaust_quad", "kit_", "wing_", "tire_", "rim_", "disc_", "caliper_", "opt_", "steering_sport", "seat_sport", "turbo_hybrid", "turbo_big", "intake_cold", "downpipe_sport", "radiator_sport")
    for n, o in OBJ.items():
        if (n.startswith(var) and n not in show) or n in hide: o.hide_render = True
    PN = next((n for n in OBJ if n.startswith("tire_")), None)
    if PN:
        for x in EIXO[:2]:
            for s in (1, -1):
                for n in (PN, "rim_stock", "disc_stock", "caliper_stock"):
                    q = bpy.data.objects.new(n + "i", OBJ[n].data); sc.collection.objects.link(q); q.location = (x, s * EIXO[2], EIXO[3]); q.rotation_euler = (0, math.radians(70 if "caliper" in n else 0) * (1 if x > 2 else 0) + (math.pi if "caliper" in n and x < 2 else 0) * 0, 0 if s > 0 else math.pi)
    for spec in filter(None, A.get("open", "").split(",")):
        n, ax, dg = spec.split(":"); setattr(OBJ[n].rotation_euler, ax, math.radians(float(dg)))
    if A["modulos"] == "lab": pass
    me = bpy.data.meshes.new("chao"); me.from_pydata([*[(x, y, -.3 if A["modulos"] == "lab" else 0) for x, y in ((-30, -30), (30, -30), (30, 30), (-30, 30))]], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new("chao", me); mm = bpy.data.materials.new("chao"); mm.use_nodes = True; bb = mm.node_tree.nodes["Principled BSDF"].inputs; bb["Base Color"].default_value = (.09, .09, .095, 1); bb["Roughness"].default_value = .32; me.materials.append(mm); sc.collection.objects.link(g)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .054, .062, 1)
    def area(loc, size, e, tgt=(2.1, 0, .6)):
        l = bpy.data.lights.new("a", "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = size; l.energy = e; o = bpy.data.objects.new("a", l); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    if A["modulos"] == "lab": [area((x, y, 3.78), (2.5, .3), 260, (x, y + .001, 0)) for x in (-3, 3) for y in (-5.6, -1.5, 1.5, 4.3)]
    else: area((2.1, 0, 4.2), (5.5, 1.2), 420); area((2.1, 4.5, 2.6), (6, .9), 280); area((2.1, -4.5, 2.6), (6, .9), 280); area((-4, 0, 2.4), (3.4, .8), 190); area((8.3, 0, 2.4), (3.4, .8), 190)
    if "luz_interna" in A: area((2.0, 0, 1.40), (.5, .5), float(A["luz_interna"]), (2.0, 0, .5))
    V = {"tq_f": ((-3.3, -3.5, 1.35), (1.95, 0, .60), 50), "tq_r": ((7.6, 3.7, 1.65), (2.4, 0, .64), 50), "lado": ((2.13, 9.5, .95), (2.13, 0, .72), 72), "frente": ((-7.0, 0, .95), (0, 0, .72), 95), "tras": ((11.4, 0, 1.05), (4, 0, .75), 95), "farol": ((-1.25, 1.65, .98), (.32, .50, .68), 52), "lanterna": ((5.7, 1.5, 1.25), (3.95, .40, .84), 50), "roda": ((-.1, 2.6, .55), (.86, .8, .36), 60), "foto": ((1.91, -23.2, 1.0), (1.91, 0, 1.0), 191.8), "coluna": ((-.1, -2.4, 1.55), (1.75, -.68, 1.28), 85), "canto": ((-.3, -2.6, .9), (1.30, -.86, .45), 85), "tras2": ((6.6, -2.3, 1.55), (4.0, -.35, .98), 75), "roda2": ((.5, -3.2, .5), (.855, -.85, .33), 95), **{f"ref_{q}": ((0, 0, 0), (1, 0, 0), 50) for q in ("tras", "f34", "n1", "n2")}, "espelho": ((3.0, -2.1, 1.30), (1.57, -.92, 1.09), 95), "espelho2": ((.35, -2.0, 1.25), (1.55, -.92, 1.09), 95), "porta": ((2.6, 3.0, 1.25), (2.2, .7, .75), 38),
         "painel": ((2.45, .02, 1.20), (1.35, .06, .93), 20), "motorista": ((2.22, -.37, 1.17), (1.40, -.30, .93), 20), "bancos": ((1.55, -.10, 1.28), (2.7, .05, .75), 18), "cabine": ((2.3, -4.6, 2.0), (2.2, -.2, .75), 50), "motor": ((-.55, .35, 1.95), (.72, 0, .72), 42), "motor2": ((.55, 1.25, 1.75), (.72, 0, .75), 38), "traseiro": ((1.9, 0, 1.25), (3.2, 0, .75), 18), "lab1": ((-6.8, -3.2, 2.1), (1.5, 1.6, .7), 20), "lab2": ((6.6, -2.6, 2.3), (-1.8, 1.2, .8), 20), "lab3": ((-.2, 2.3, 1.7), (1.8, 5.2, 1.0), 20), "lab4": ((-4.6, 2.0, 1.6), (-1.0, 0, .1), 24),
         "baixo": ((-1.2, 2.2, -.9), (2.2, 0, .3), 35)}
    V.update({q: tuple(map(tuple, v[:2])) + (v[2],) for q, v in json.loads(A.get("vistas", "{}")).items()})          # vistas próprias de um carro de outro tamanho
    sc.render.engine = "CYCLES"; sc.cycles.samples = int(A.get("samples", 24)); sc.cycles.use_denoising = True; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for dv in pr.devices: dv.use = dv.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.transparent_max_bounces = 12; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(A.get("exp", .6)); sc.render.resolution_x, sc.render.resolution_y = 960, 540
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02
    for vn in A["views"].split(","):
        c_ = [float(q) for q in A["v_" + vn].split(":")] if "v_" + vn in A else None; loc, tgt, lens = (c_[:3], c_[3:6], c_[6]) if c_ else V[vn]; cam.data.shift_x = .0441 if vn == "foto" else 0; cam.location = loc; cam.data.lens = lens; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cam_ref(vn, cam); sc.render.filepath = str(W / f"{A.get('pre', 'as')}_{vn}.png"); bpy.ops.render.render(write_still=True)
