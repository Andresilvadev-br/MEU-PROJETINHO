"""Fotografa o mundo gerado, sem abrir o jogo: blender -b -P previa_mundo.py -- saida.png x y altura alvo_x alvo_y alvo_altura [lente] [raio]"""
import bpy, sys, json, struct, zlib, math
import numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2]; W = R / "game" / "world"; a = sys.argv[sys.argv.index("--") + 1:]
sai = a[0]; X, Y, H, AX, AY, AH = map(float, a[1:7]); lente = float(a[7]) if len(a) > 7 else 28; raio = float(a[8]) if len(a) > 8 else 420


def le(p):
    b = Path(p).read_bytes(); n = struct.unpack("<I", b[4:8])[0]; c = json.loads(b[8:8 + n]); o = 8 + n; return c, {k: zlib.decompress(b[o + i:o + i + z]) for k, (i, z, t) in c["b"].items()}


bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
tex = bpy.data.images.load(str(W / "texturas" / "cor.png")); rel = bpy.data.images.load(str(W / "texturas" / "relevo.png")); rel.colorspace_settings.name = "Non-Color"; fol = bpy.data.images.load(str(W / "texturas" / "folhas.png"))


def mat_cidade(via=False):
    m = bpy.data.materials.new("via" if via else "cidade"); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; bs = N["Principled BSDF"]
    M = lambda op, x, y=0.0, z=None: (lambda n: ([L.new(v, n.inputs[i]) if hasattr(v, "links") or hasattr(v, "node") else setattr(n.inputs[i], "default_value", v) for i, v in enumerate((x, y) if z is None else (x, y, z))], n.outputs[0])[1])((lambda n: (setattr(n, "operation", op), n)[1])(N.new("ShaderNodeMath")))
    at = lambda n: (lambda q: (setattr(q, "attribute_name", n), q)[1])(N.new("ShaderNodeAttribute"))
    uv = N.new("ShaderNodeSeparateXYZ"); L.new(at("uv0").outputs["Vector"], uv.inputs[0]); cam = N.new("ShaderNodeSeparateXYZ"); L.new(at("uv1").outputs["Vector"], cam.inputs[0]); cor = at("cor")
    if via:
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(cor.outputs["Vector"], sp.inputs[0]); tp = M("ROUND", M("MULTIPLY", sp.outputs[1], 16.0)); lay = M("ADD", 22.0, M("ADD", M("MULTIPLY", M("COMPARE", tp, 4.0, .1), -1.0), M("MULTIPLY", M("COMPARE", tp, 5.0, .1), 2.0))); u, v = M("DIVIDE", uv.outputs[0], 2.5), M("DIVIDE", uv.outputs[1], 2.5)
    else: lay, u, v = M("ROUND", cam.outputs[0]), uv.outputs[0], uv.outputs[1]
    fu, fv = M("FRACT", u), M("FRACT", v); fu = M("ADD", M("MULTIPLY", fu, .996), .002); fv = M("ADD", M("MULTIPLY", fv, .996), .002); cb = N.new("ShaderNodeCombineXYZ"); L.new(M("DIVIDE", M("ADD", M("MODULO", lay, 8.0), fu), 8.0), cb.inputs[0]); L.new(M("SUBTRACT", 1.0, M("DIVIDE", M("ADD", M("FLOOR", M("DIVIDE", lay, 8.0)), fv), 8.0)), cb.inputs[1])
    i = N.new("ShaderNodeTexImage"); i.image = tex; i.image.alpha_mode = "CHANNEL_PACKED"; L.new(cb.outputs[0], i.inputs[0]); j = N.new("ShaderNodeTexImage"); j.image = rel; L.new(cb.outputs[0], j.inputs[0]); q = N.new("ShaderNodeSeparateColor"); L.new(j.outputs[0], q.inputs[0]); L.new(q.outputs[2], bs.inputs["Roughness"])
    if via:
        lat = uv.outputs[0]; s = uv.outputs[1]; ab = M("ABSOLUTE", lat); hw = M("MULTIPLY", sp.outputs[0], 32.0); tr = M("LESS_THAN", M("FRACT", M("DIVIDE", s, 12.0)), .33); b = M("COMPARE", M("SUBTRACT", hw, ab), .5, .07); e = M("MULTIPLY", M("LESS_THAN", ab, .06), tr); duas = M("ADD", M("COMPARE", tp, 1.0, .1), M("COMPARE", tp, 2.0, .1)); am = M("ADD", M("COMPARE", tp, 0.0, .1), M("COMPARE", tp, 3.0, .1))
        k = M("MINIMUM", M("ADD", M("MULTIPLY", b, M("ADD", duas, M("COMPARE", tp, 3.0, .1))), M("MULTIPLY", e, duas)), 1.0); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(k, mx.inputs[0]); L.new(i.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.75, .75, .72, 1); my = N.new("ShaderNodeMix"); my.data_type = "RGBA"; L.new(M("MULTIPLY", e, am), my.inputs[0]); L.new(mx.outputs[2], my.inputs[6]); my.inputs[7].default_value = (.8, .5, .04, 1); L.new(my.outputs[2], bs.inputs["Base Color"])
    else:
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; L.new(i.outputs[1], x.inputs[0]); L.new(i.outputs[0], x.inputs[6]); L.new(cor.outputs[0], x.inputs[7]); L.new(x.outputs[2], bs.inputs["Base Color"])
    return m


def mat_folha():
    m = bpy.data.materials.new("folhas"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; bs = N["Principled BSDF"]; i = N.new("ShaderNodeTexImage"); i.image = fol; u = N.new("ShaderNodeAttribute"); u.attribute_name = "uv0"; s = N.new("ShaderNodeSeparateXYZ"); c = N.new("ShaderNodeCombineXYZ"); L.new(u.outputs["Vector"], s.inputs[0]); L.new(s.outputs[0], c.inputs[0]); f = N.new("ShaderNodeMath"); f.operation = "SUBTRACT"; f.inputs[0].default_value = 1; L.new(s.outputs[1], f.inputs[1]); L.new(f.outputs[0], c.inputs[1]); L.new(c.outputs[0], i.inputs[0])
    k = N.new("ShaderNodeAttribute"); k.attribute_name = "cor"; x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; L.new(i.outputs[0], x.inputs[6]); L.new(k.outputs[0], x.inputs[7]); L.new(x.outputs[2], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = .7
    # como no jogo: a normal macia vale para os dois lados e a luz atravessa a folha
    tr = N.new("ShaderNodeBsdfTranslucent"); L.new(x.outputs[2], tr.inputs[0]); mi = N.new("ShaderNodeMixShader"); mi.inputs[0].default_value = .45; L.new(bs.outputs[0], mi.inputs[1]); L.new(tr.outputs[0], mi.inputs[2]); tp = N.new("ShaderNodeBsdfTransparent"); ma = N.new("ShaderNodeMixShader"); cl = N.new("ShaderNodeMath"); cl.operation = "GREATER_THAN"; cl.inputs[1].default_value = .4; L.new(i.outputs[1], cl.inputs[0]); L.new(cl.outputs[0], ma.inputs[0]); L.new(tp.outputs[0], ma.inputs[1]); L.new(mi.outputs[0], ma.inputs[2]); L.new(ma.outputs[0], N["Material Output"].inputs[0]); return m


def simples(n, cor, r=.9): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = r; return m


MT = {"cidade": mat_cidade(), "via": mat_cidade(True), "folhas": mat_folha(), "agua": simples("agua", (.06, .10, .08), .05), "fios": simples("fios", (.02, .02, .02))}; MT["longe"] = MT["cidade"]


def malha(nome, b, pref, nv, off, mat):
    f = lambda n, k: np.frombuffer(b[pref + n], "<f4").reshape(-1, k); p = f("p", 3); i = np.frombuffer(b[pref + "i"], "<i4").reshape(-1, 3)[:, ::-1]; me = bpy.data.meshes.new(nome); v = np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
    if mat == "folhas":                                            # o jogo ignora o lado do cartão; aqui a face precisa concordar com a normal macia
        no = f("n", 3); no = np.stack([no[:, 0], -no[:, 2], no[:, 1]], 1); q = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]]); vira = (q * no[i].sum(1)).sum(1) < 0; i = i.copy(); i[vira] = i[vira][:, ::-1]
    me.from_pydata(v.tolist(), [], i.tolist())
    for n, k in (("u", "uv0"), ("v", "uv1"), ("c", "cor")): q = f(n, 4 if n == "c" else 2); z = np.zeros((len(p), 3), "f4"); z[:, :min(q.shape[1], 3)] = q[:, :3]; me.attributes.new(k, "FLOAT_VECTOR", "POINT").data.foreach_set("vector", z.ravel())
    if mat == "folhas": no = f("n", 3); me.normals_split_custom_set_from_vertices(np.stack([no[:, 0], -no[:, 2], no[:, 1]], 1).tolist())
    me.materials.append(MT[mat]); o = bpy.data.objects.new(nome, me); o.location = off; sc.collection.objects.link(o); return o


cp, bp = le(W / "pecas.set"); pec = {}
for n, d in cp["pecas"].items():
    pec[n] = {}
    for lod, mt, nv, ni in d["m"]: o = malha(f"{n}{lod}{mt}", bp, f"{n}.{lod}.{mt}.", nv, (0, 0, 0), mt); sc.collection.objects.unlink(o); pec[n].setdefault(lod, []).append(o.data)
terra = bpy.data.materials.new("terreno"); terra.use_nodes = True; nn = terra.node_tree; NN, NL = nn.nodes, nn.links; ge = NN.new("ShaderNodeNewGeometry"); pesos = NN.new("ShaderNodeAttribute"); pesos.attribute_name = "cor"; p4 = NN.new("ShaderNodeAttribute"); p4.attribute_name = "cana"; spx = NN.new("ShaderNodeSeparateXYZ"); NL.new(pesos.outputs["Vector"], spx.inputs[0])


def amostra(lay, lado):
    """Uma camada do conjunto de texturas repetida a cada 'lado' metros."""
    sp = NN.new("ShaderNodeSeparateXYZ"); NL.new(ge.outputs["Position"], sp.inputs[0]); cb = NN.new("ShaderNodeCombineXYZ")
    for k in (0, 1):
        a = NN.new("ShaderNodeMath"); a.operation = "DIVIDE"; NL.new(sp.outputs[k], a.inputs[0]); a.inputs[1].default_value = lado; f = NN.new("ShaderNodeMath"); f.operation = "FRACT"; NL.new(a.outputs[0], f.inputs[0]); m = NN.new("ShaderNodeMath"); m.operation = "MULTIPLY_ADD"; NL.new(f.outputs[0], m.inputs[0]); m.inputs[1].default_value = .996 / 8; m.inputs[2].default_value = (lay % 8 if k == 0 else 7 - lay // 8) / 8 + .002 / 8; NL.new(m.outputs[0], cb.inputs[k])
    t = NN.new("ShaderNodeTexImage"); t.image = tex; NL.new(cb.outputs[0], t.inputs[0]); return t.outputs[0]


def junta(a, b, f):
    m = NN.new("ShaderNodeMix"); m.data_type = "RGBA"; NL.new(a, m.inputs[6]); NL.new(b, m.inputs[7]); (NL.new(f, m.inputs[0]) if hasattr(f, "links") else setattr(m.inputs[0], "default_value", f)); return m.outputs[2]


ct_ = junta(amostra(23, 4), amostra(23, 17), .45)
for q_, (l_, m_) in enumerate(((24, 4), (25, 4), (26, 8))): ct_ = junta(ct_, amostra(l_, m_), spx.outputs[q_])
ct_ = junta(ct_, amostra(27, 8), p4.outputs["Fac"]); NL.new(ct_, NN["Principled BSDF"].inputs["Base Color"]); NN["Principled BSDF"].inputs["Roughness"].default_value = .95
tot = 0; r2 = max(raio * 3, 1200)
for sx in range(40):
    for sy in range(40):
        ox, oy = sx * 256, sy * 256; d = math.hypot(max(ox - X, 0, X - ox - 256), max(oy - Y, 0, Y - oy - 256))
        if d > r2: continue
        perto = d < raio; c, b = le(W / "setores" / f"p_{sx}_{sy}.set"); h = np.frombuffer(b["h"], "<u2").reshape(129, 129) * c["he"] + c["h0"] - np.frombuffer(b["af"], "u1").reshape(129, 129) / 100; q = 1 if perto else 4; g = np.arange(0, 129, q) * 2.0; x, y = np.meshgrid(g, g); hh = h[::q, ::q]; n = len(g); me = bpy.data.meshes.new("t"); j = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)).ravel()
        me.from_pydata(np.stack([x.ravel(), y.ravel(), hh.ravel()], 1).tolist(), [], np.stack([j, j + 1, j + n + 1, j + n], 1).tolist()); cb = np.frombuffer(b["cob"], "u1").reshape(129, 129, 4)[::q, ::q].reshape(-1, 4) / 255; co = cb[:, :3]; me.attributes.new("cana", "FLOAT", "POINT").data.foreach_set("value", cb[:, 3].astype("f4"))
        me.attributes.new("cor", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", co.astype("f4").ravel()); me.materials.append(terra); me.shade_smooth(); o = bpy.data.objects.new("t", me); o.location = (ox, oy, 0); sc.collection.objects.link(o)
        if not perto:
            f = W / "setores" / f"l_{sx}_{sy}.set"
            if not f.exists(): continue
            c, b = le(f)
        for gp, (nv, ni) in c["m"].items(): malha(gp, b, gp + ".", nv, (ox, oy, 0), gp); tot += ni // 3
        for t, n in c["i"].items():
            tq = t; t = t.split("@")[0]
            if t not in pec: print("sem peça", t); continue
            M_ = np.frombuffer(b["i." + tq], "<f4").reshape(-1, 12); A = np.stack([M_[:, 3], M_[:, 7], M_[:, 11], np.arctan2(M_[:, 2], M_[:, 0]), M_[:, 5]], 1); dd = np.hypot(ox + A[:, 0] - X, oy - A[:, 2] - Y); lo = np.where(dd < cp["pecas"][t]["v"][0], 0, 1)
            for lod, mt, nv, ni in cp["pecas"][t]["m"]:
                Q = A[lo == lod]
                if not len(Q): continue
                pf = f"{t}.{lod}.{mt}."; f = lambda n, k: np.frombuffer(bp[pf + n], "<f4").reshape(-1, k); P, N = f("p", 3), f("n", 3); ca, sa = np.cos(Q[:, 3])[:, None], np.sin(Q[:, 3])[:, None]; g = lambda V, e: np.stack([V[None, :, 0] * ca + V[None, :, 2] * sa, np.broadcast_to(V[None, :, 1], (len(Q), len(V))), -V[None, :, 0] * sa + V[None, :, 2] * ca], 2) * e; k = len(Q); ix = np.frombuffer(bp[pf + "i"], "<i4"); tot += k * ni // 3
                malha(t, {"p": (g(P, Q[:, 4][:, None, None]) + Q[:, None, :3]).astype("<f4").tobytes(), "n": g(N, 1).astype("<f4").tobytes(), **{n: np.tile(f(n, z), (k, 1)).tobytes() for n, z in (("u", 2), ("v", 2), ("c", 4))}, "i": (ix[None] + np.arange(k)[:, None] * len(P)).astype("<i4").tobytes()}, "", 0, (ox, oy, 0), mt)
print("TRI", tot)
mar = bpy.data.meshes.new("mar"); mar.from_pydata([(9000, -2000, 0), (16000, -2000, 0), (16000, 12000, 0), (9000, 12000, 0)], [], [(0, 1, 2, 3)]); mar.materials.append(simples("mar", (.02, .12, .14), .08)); sc.collection.objects.link(bpy.data.objects.new("mar", mar))
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = lente; cam.data.clip_end = 20000; from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get()
def chao(x, y):
    o = sc.ray_cast(dg, Vector((x, y, 900)), Vector((0, 0, -1))); return o[1].z if o[0] else 0
def base(x, y): c, b = le(W / "setores" / f"p_{int(x // 256)}_{int(y // 256)}.set"); h = np.frombuffer(b["h"], "<u2").reshape(129, 129) * c["he"] + c["h0"]; return h[int(y % 256 / 2), int(x % 256 / 2)]
cam.location = (X, Y, base(X, Y) + H); al = Vector((AX, AY, base(AX, AY) + AH)); cam.rotation_euler = (al - cam.location).to_track_quat("-Z", "Y").to_euler()
s = bpy.data.lights.new("sol", "SUN"); s.energy = 5.0; s.angle = .01; s.color = (1, .92, .78); so = bpy.data.objects.new("sol", s); so.rotation_euler = (math.radians(48), 0, math.radians(35)); sc.collection.objects.link(so); w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; sk = w.node_tree.nodes.new("ShaderNodeTexSky"); sk.sky_type = "MULTIPLE_SCATTERING"; sk.sun_disc = False; sk.sun_elevation = math.radians(42); sk.sun_rotation = math.radians(145); w.node_tree.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .19
sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"
sc.render.resolution_x, sc.render.resolution_y = 1500, 820; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Base Contrast"; sc.render.filepath = sai; bpy.ops.render.render(write_still=True)
# faces vistas pelo avesso: diz de que textura e onde
from collections import Counter
dg = bpy.context.evaluated_depsgraph_get(); q = cam.matrix_world; o = q.translation; ct = Counter()
for i in range(200):
    for j in range(110):
        d = (q.to_3x3() @ Vector(((i / 199 - .5) * 36 / lente, (j / 109 - .5) * 36 / lente * 820 / 1500, -1))).normalized(); r = sc.ray_cast(dg, o, d, distance=900)
        if r[0] and r[2].dot(d) > 0 and r[4].data.materials[0].name in ("cidade", "via"):
            me = r[4].data; v = me.polygons[r[3]].vertices[0]; l = me.attributes["uv1"].data[v].vector[0]; ct[(r[4].name.split(".")[0], int(l), tuple(round(x) for x in (r[4].matrix_world.to_3x3() @ r[2])))] += 1
print("AVESSO Error", ct.most_common(14))
