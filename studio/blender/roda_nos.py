"""Projetinho Wheel Studio no Blender: a roda como Geometry Nodes, com os controles no painel do modificador.
Abre a ficha, deixa mexer em nº de raios, curvatura, largura, espessura e concavidade ao vivo e devolve os números para a ficha.
  blender -b --factory-startup -P roda_nos.py -- <id> cena.blend [foto.png]
Dentro do Blender (ou pelo Blender MCP), rode o texto "salvar_ficha.py" para gravar os controles em studio/rodas/<id>.json; depois publique com ferramentas/roda_studio.py."""
import bpy, json, math, pathlib, sys
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; S = pathlib.Path(__file__).resolve().parents[1]; F = S / f"rodas/{A[0]}.json"; d = json.load(open(F, encoding="utf8")); sc = bpy.context.scene
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; rr = d["aro"] * .0127; yl = d["tala"] * .0127 + .0105 - .011
CTRL = [("Raios", "NodeSocketInt", d.get("n", 5), 3, 20, "n", 1), ("Curvatura", "NodeSocketFloat", d.get("curva", 0), -60, 60, "curva", 1), ("Largura", "NodeSocketFloat", d.get("largura", 1), .4, 2.2, "largura", 1), ("Espessura (mm)", "NodeSocketFloat", d.get("espessura", .03) * 1000, 12, 60, "espessura", 1000), ("Concavidade (mm)", "NodeSocketFloat", d.get("concavidade", .02) * 1000, -10, 75, "concavidade", 1000), ("Curva da face", "NodeSocketFloat", d.get("perfil", 1.6), .5, 5, "perfil", 1)]
g = bpy.data.node_groups.new("Projetinho Raios", "GeometryNodeTree"); g.is_modifier = True; I = g.interface; I.new_socket("Geometria", in_out="INPUT", socket_type="NodeSocketGeometry"); I.new_socket("Geometria", in_out="OUTPUT", socket_type="NodeSocketGeometry"); IDS = {}
for n, t, v, a, b, *_ in CTRL: s = I.new_socket(n, in_out="INPUT", socket_type=t); s.default_value = int(v) if "Int" in t else float(v); s.min_value, s.max_value = a, b; IDS[n] = s.identifier
s = I.new_socket("Material", in_out="INPUT", socket_type="NodeSocketMaterial"); IDS["Material"] = s.identifier
N = g.nodes; L = g.links.new; col = [0]
def no(t, x=0, y=0, **k):
    q = N.new(t); q.location = (x * 190, y * -170); [setattr(q, a, b) for a, b in k.items()]; return q
def m(op, a, b=None, x=0, y=0, c=None):
    q = no("ShaderNodeMath", x, y, operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: L(v, q.inputs[i])
    return q.outputs[0]
E = no("NodeGroupInput", -1, 0); O = no("NodeGroupOutput", 16, 0); e = {q.name: q for q in E.outputs}
# traço (linha com largura em cada ponto) -> curva -> giro proporcional ao raio -> altura da face
c = no("GeometryNodeMeshToCurve", 0, 0); L(e["Geometria"], c.inputs["Mesh"]); rs = no("GeometryNodeResampleCurve", 1, 0); rs.inputs["Count"].default_value = 40; L(c.outputs[0], rs.inputs["Curve"])
p = no("GeometryNodeInputPosition", 0, 2); sx = no("ShaderNodeSeparateXYZ", 1, 2); L(p.outputs[0], sx.inputs[0]); r = no("ShaderNodeVectorMath", 1, 3, operation="LENGTH"); L(p.outputs[0], r.inputs[0]); r = r.outputs["Value"]
q = m("MULTIPLY", m("RADIANS", e["Curvatura"], None, 2, 4), m("POWER", m("DIVIDE", r, rr, 2, 3), 1.4, 3, 3), 4, 3); vr = no("ShaderNodeVectorRotate", 5, 2, rotation_type="Z_AXIS"); L(p.outputs[0], vr.inputs["Vector"]); L(q, vr.inputs["Angle"])
r0 = d.get("cubo_r", .2) * rr; u = no("ShaderNodeMapRange", 3, 5); L(r, u.inputs["Value"]); u.inputs["From Min"].default_value, u.inputs["From Max"].default_value = r0, rr * .985
conc = m("DIVIDE", e["Concavidade (mm)"], 1000, 3, 6); z = m("SUBTRACT", yl, m("MULTIPLY", conc, m("SUBTRACT", 1, m("POWER", u.outputs[0], e["Curva da face"], 4, 5), 5, 5), 6, 5), 7, 5)
s2 = no("ShaderNodeSeparateXYZ", 6, 2); L(vr.outputs[0], s2.inputs[0]); cb = no("ShaderNodeCombineXYZ", 8, 2); L(s2.outputs[0], cb.inputs[0]); L(s2.outputs[1], cb.inputs[1]); L(z, cb.inputs[2]); sp = no("GeometryNodeSetPosition", 8, 0); L(rs.outputs[0], sp.inputs["Geometry"]); L(cb.outputs[0], sp.inputs["Position"])
# fita com a largura do traço, com corpo para trás e cantos arredondados
nm = no("GeometryNodeSetCurveNormal", 9, 0); [setattr(nm, "mode", "Z_UP") if hasattr(nm, "mode") else None]; L(sp.outputs[0], nm.inputs[0]); pf = no("GeometryNodeCurvePrimitiveLine", 9, 2); pf.inputs["Start"].default_value = (-.5, 0, 0); pf.inputs["End"].default_value = (.5, 0, 0)
at = no("GeometryNodeInputNamedAttribute", 9, 3, data_type="FLOAT"); at.inputs["Name"].default_value = "largura"; cm = no("GeometryNodeCurveToMesh", 10, 0); L(nm.outputs[0], cm.inputs["Curve"]); L(pf.outputs[0], cm.inputs["Profile Curve"]); L(m("MULTIPLY", at.outputs[0], e["Largura"], 10, 3), cm.inputs["Scale"])
ex = no("GeometryNodeExtrudeMesh", 11, 0); ex.inputs["Individual"].default_value = False; L(cm.outputs[0], ex.inputs["Mesh"]); of = no("ShaderNodeCombineXYZ", 11, 2); L(m("DIVIDE", e["Espessura (mm)"], -1000, 10, 4), of.inputs[2]); L(of.outputs[0], ex.inputs["Offset"]); jn = no("GeometryNodeJoinGeometry", 12, 0); L(ex.outputs[0], jn.inputs[0]); L(cm.outputs[0], jn.inputs[0]); mg = no("GeometryNodeMergeByDistance", 13, 0); mg.inputs["Distance"].default_value = 1e-5; L(jn.outputs[0], mg.inputs["Geometry"])
# repete em volta do eixo
pt = no("GeometryNodeMeshLine", 12, 2); L(e["Raios"], pt.inputs["Count"]); pt.inputs["Offset"].default_value = (0, 0, 0); ix = no("GeometryNodeInputIndex", 12, 4); an = m("MULTIPLY", ix.outputs[0], m("DIVIDE", 2 * math.pi, e["Raios"], 12, 5), 13, 4); ro = no("ShaderNodeCombineXYZ", 13, 3); L(an, ro.inputs[2]); ip = no("GeometryNodeInstanceOnPoints", 14, 0); L(pt.outputs[0], ip.inputs["Points"]); L(mg.outputs[0], ip.inputs["Instance"]); L(ro.outputs[0], ip.inputs["Rotation"])
rl = no("GeometryNodeRealizeInstances", 15, 0); L(ip.outputs[0], rl.inputs[0]); mt = no("GeometryNodeSetMaterial", 15, 1); L(rl.outputs[0], mt.inputs["Geometry"]); L(e["Material"], mt.inputs["Material"]); L(mt.outputs[0], O.inputs[0])
def mat(n, cor, me, ru): q = bpy.data.materials.new(n); q.use_nodes = True; b = q.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ru; return q
face, preto = mat("face", (.62, .63, .65), 1, .25), mat("preto", (.02, .02, .022), .3, .35)
def poe(md, k, v): getattr(md.properties.inputs, k).value = v
eixo = bpy.data.objects.new("roda", None); sc.collection.objects.link(eixo); eixo.rotation_euler[2] = math.radians(d.get("fase", 90))
for i, t in enumerate(d["tracos"]):                       # os traços são linhas editáveis: entre em edição, mova os pontos e a roda acompanha
    for sg in ((1, -1) if t.get("espelho") else (1,)):
        P = [(a * rr, b * rr * sg, 0) for a, b in t["p"]]; me = bpy.data.meshes.new(f"traco{i + 1}{'' if sg > 0 else '_espelho'}"); me.from_pydata(P, [(k, k + 1) for k in range(len(P) - 1)], []); W = t["w"]; at = me.attributes.new("largura", "FLOAT", "POINT")
        for k in range(len(P)): x = k / max(len(P) - 1, 1) * (len(W) - 1); j = min(int(x), len(W) - 2) if len(W) > 1 else 0; at.data[k].value = (W[j] + (W[min(j + 1, len(W) - 1)] - W[j]) * (x - j)) * rr
        o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); o.parent = eixo; o["traco"] = i; o["lado"] = sg; md = o.modifiers.new("Raios", "NODES"); md.node_group = g
        for n, _t, v, *_ in CTRL: poe(md, IDS[n], int(v) if n == "Raios" else float(v))
        poe(md, IDS["Material"], preto if t.get("pintado") or d.get("face") == d.get("fundo") else face)
        mb = o.modifiers.new("Cantos", "BEVEL"); mb.width = d.get("arredonda", .0045) * .7; mb.segments = 3; mb.limit_method = "ANGLE"; mb.angle_limit = math.radians(50)
def torno(n, p, mt, seg=128):
    V = [(a * math.cos(q), a * math.sin(q), b) for a, b in p for q in [2 * math.pi * k / seg for k in range(seg)]]; Q = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(p) - 1) for k in range(seg)]; me = bpy.data.meshes.new(n); me.from_pydata(V, [], Q); me.polygons.foreach_set("use_smooth", [True] * len(Q)); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); o.data.materials.append(mt); o.parent = eixo; return o
w = d["tala"] * .0127; torno("aro", [(rr + .017, w + .008), (rr + .010, w + .0105), (rr - .004, w - .004), (rr - .010, w - .04), (rr - .022, w - .06), (rr - .022, -w * .2), (rr - .004, -w + .02), (rr + .017, -w - .008)], preto); yh = max(yl - d.get("concavidade", .02), d["et"] * .001 + .013); torno("cubo", [(.028, yh + .001), (d["furos"][1] * .0005 + .014, yh), (d["furos"][1] * .0005 + .019, yh - .006), (d["furos"][1] * .0005 + .021, d["et"] * .001)], preto)
tx = bpy.data.texts.new("salvar_ficha.py"); tx.from_string(f'''import bpy, json
F = r"{F}"; d = json.load(open(F, encoding="utf8")); rr = d["aro"] * .0127
o = [q for q in bpy.data.objects if "traco" in q]; md = o[0].modifiers["Raios"]; le = lambda i: getattr(md.properties.inputs, i).value     # os controles do primeiro traço valem para a roda
for k, i, m in {[(c[5], IDS[c[0]], c[6]) for c in CTRL]!r}: d[k] = int(le(i)) if k == "n" else round(le(i) / m, 5)
for q in o:
    if q["lado"] > 0: d["tracos"][q["traco"]]["p"] = [[round(v.co.x / rr, 4), round(v.co.y / rr, 4)] for v in q.data.vertices]
json.dump(d, open(F, "w", encoding="utf8", newline="\\n"), ensure_ascii=False, indent=1); print("ficha salva", F)
'''); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); print("RAIOS", sum(len(o.evaluated_get(dg).data.polygons) for o in bpy.data.objects if "traco" in o), "faces")
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.35, .37, .40, 1); la = bpy.data.lights.new("luz", "AREA"); la.size = 1.2; la.energy = 90; lo = bpy.data.objects.new("luz", la); lo.location = (.6, .9, 1.3); lo.rotation_euler = (Vector() - lo.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(lo)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); cam.location = (.30, -.42, 1.12); cam.data.lens = 70; cam.rotation_euler = (Vector((0, 0, .06)) - cam.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(cam); sc.camera = cam
if len(A) > 2: sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x = sc.render.resolution_y = 700; sc.render.filepath = str(pathlib.Path(A[2]).resolve()); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(A[1]).resolve())); print("CENA", A[1])
