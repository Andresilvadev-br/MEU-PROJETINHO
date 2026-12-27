"""Grava .mcp.json com os caminhos desta máquina (o arquivo não vai para o repositório).
Blender: abra com studio/abrir_blender.ps1. Godot: não precisa do editor aberto para rodar e fotografar o jogo."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; T = R / ".tools"; p = lambda x: str(x).replace("\\", "/")
godot = next((T / "godot").glob("Godot_*_console.exe"))
cfg = {"mcpServers": {
    "blender": {"command": p(T / "venv-mcp/Scripts/mcp-for-blender.exe"), "args": [], "env": {"DISABLE_TELEMETRY": "true", "BLENDER_HOST": "127.0.0.1", "BLENDER_PORT": "9876"}},
    "godot": {"command": p(T / "mcp/godot-mcp.exe"), "args": ["--project", p(R / "game"), "--godot", p(godot)], "env": {}}}}
if __name__ == "__main__":
    (R / ".mcp.json").write_text(json.dumps(cfg, indent=2), encoding="utf8"); print("gravado", R / ".mcp.json")
