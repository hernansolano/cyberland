# Toma capturas reales del juego para el trabajo escrito.
# Copia el proyecto a una carpeta temporal (no modifica el original ni el progreso del jugador),
# inyecta capturador.gd como autoload y ejecuta Godot.
param(
    [string]$Godot = "C:\Users\jsola\OneDrive\Desktop\2026 IISEM\00 ANIM Y PROD\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe",
    [string]$Salida = "$PSScriptRoot\salida"
)
$ErrorActionPreference = "Stop"
$proyecto = Resolve-Path "$PSScriptRoot\..\.."
$copia = Join-Path $env:TEMP "cyberland_capturas"

robocopy $proyecto $copia /MIR /XD respaldos herramientas .godot /XF *.docx *.pdf /NFL /NDL /NJH /NJS | Out-Null
Copy-Item "$PSScriptRoot\capturador.gd" "$copia\capturador.gd" -Force

$cfg = Get-Content "$copia\project.godot" -Raw -Encoding UTF8
$cfg = $cfg -replace 'config/name="[^"]*"', 'config/name="CyberLand Capturas"'
$cfg = $cfg -replace '\[autoload\]\r?\n', "[autoload]`n`nCapturador=`"*res://capturador.gd`"`n"
[IO.File]::WriteAllText("$copia\project.godot", $cfg, (New-Object Text.UTF8Encoding $false))

New-Item -ItemType Directory -Force $Salida | Out-Null
$ErrorActionPreference = "Continue"   # Godot escribe avisos en stderr durante la importación
& $Godot --headless --path $copia --import 2>&1 | Out-Null
& $Godot --path $copia --resolution 1280x720 --position 40,40 -- $Salida 2>&1 | Select-String "captura|prueba|ERROR|SCRIPT"
