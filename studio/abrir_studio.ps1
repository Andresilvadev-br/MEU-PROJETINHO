# Abre o Projetinho Studio (interface gráfica).
$raiz = Split-Path $PSScriptRoot -Parent
$g = Get-ChildItem "$raiz\.tools\godot\Godot_*_win64.exe" | Select-Object -First 1
Start-Process $g.FullName -ArgumentList "--path", "`"$PSScriptRoot\app`""
