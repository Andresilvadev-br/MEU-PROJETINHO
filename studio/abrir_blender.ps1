# Abre o Blender do projeto com a ponte MCP ligada em 127.0.0.1:9876, sem telemetria.
$env:DISABLE_TELEMETRY = "true"; $env:BLENDERMCP_NO_UPDATE_CHECK = "1"
$b = Get-ChildItem "$PSScriptRoot\..\.tools\blender\*\blender.exe" | Select-Object -First 1
& $b.FullName @args
