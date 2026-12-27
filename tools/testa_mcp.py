"""Conversa com os servidores MCP como um cliente real. Uso: venv-mcp python tools/testa_mcp.py blender|godot"""
import asyncio, base64, json, pathlib, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
R = pathlib.Path(__file__).resolve().parents[1]; OUT = R / "game/tests/out"; OUT.mkdir(parents=True, exist_ok=True)
CENA = r"""import bpy, math
bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r'%s')
w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .6, .65, 1)
l = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); l.data.energy = 4; l.rotation_euler = (.9, .3, 2.6); bpy.context.collection.objects.link(l)
r = [o for o in bpy.data.objects if o.type == 'MESH'][0]
c = r.matrix_world.translation
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); bpy.context.scene.camera = cam
cam.location = (c.x + .45, c.y + 1.0, c.z + .3); cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
print(len(bpy.data.objects), 'objetos', sum(len(m.polygons) for m in bpy.data.meshes), 'faces', tuple(round(v, 3) for v in r.dimensions))
"""
async def main(which):
    c = json.loads((R / ".mcp.json").read_text(encoding="utf8"))["mcpServers"][which]
    async with stdio_client(StdioServerParameters(command=c["command"], args=c["args"], env=c["env"], cwd=str(R))) as (r, w):
        async with ClientSession(r, w) as s:
            i = await s.initialize(); tools = (await s.list_tools()).tools; print("servidor", i.serverInfo.name, i.serverInfo.version, "|", len(tools), "ferramentas")
            async def call(n, **a):
                x = await s.call_tool(n, a); txt = " ".join(q.text for q in x.content if q.type == "text")
                for k, q in enumerate(x.content):
                    if q.type == "image": f = OUT / f"mcp_{which}_{n}.png"; f.write_bytes(base64.b64decode(q.data)); txt += f" [imagem {f.name}]"
                print(("ERRO  " if x.isError else "OK    ") + n, txt[:420].replace("\n", " ")); return x
            if which == "blender":
                await call("execute_blender_code", code=CENA % (R / "game/parts/wheels/ypsilon/model.glb"), **({"user_prompt": "teste"} if any(t.name == "execute_blender_code" and "user_prompt" in t.inputSchema.get("required", []) for t in tools) else {}))
                need = {t.name: t.inputSchema.get("required", []) for t in tools}
                print("look:", json.dumps(next(t.inputSchema for t in tools if t.name == "look"))[:500])
                for n in sorted(need):
                    if n in ("get_scene_info",) or n in ("look", "get_addon_status"): await call(n, **({"mode": "camera"} if n == "look" else {}))
            else:
                await call("project_info"); await call("script_check"); await call("game_run"); await asyncio.sleep(9)
                await call("game_scene_tree"); await call("game_performance"); await call("game_screenshot"); await call("game_stop")
asyncio.run(main(sys.argv[1]))
