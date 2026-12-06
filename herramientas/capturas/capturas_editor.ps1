# Abre cada escena en el editor de Godot (sobre una copia del proyecto) y captura la ventana.
param(
    [string]$Godot = "C:\Users\jsola\OneDrive\Desktop\2026 IISEM\00 ANIM Y PROD\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64.exe",
    [string]$Salida = "$PSScriptRoot\salida",
    [string[]]$Escenas = @(
        "escenas/menus/menu_principal.tscn",
        "escenas/niveles/nivel_3.tscn",
        "escenas/objetos/senal.tscn",
        "escenas/objetos/antena.tscn",
        "escenas/objetos/cerradura.tscn",
        "escenas/objetos/error.tscn"
    ),
    [int]$Espera = 14,
    [string]$Encuadre = "Calle"   # nodo del mapa que se encuadra en las escenas de nivel
)
# Copia "autocontenida" de Godot (archivo _sc_) para no tocar la configuración del editor del usuario:
# escala de interfaz al 100 % y ajustes propios en editor_data.
$godotSc = Join-Path $env:TEMP "godot_sc"
if (-not (Test-Path "$godotSc\godot.exe")) {
    New-Item -ItemType Directory -Force $godotSc | Out-Null
    Copy-Item $Godot "$godotSc\godot.exe"
    New-Item -ItemType File "$godotSc\_sc_" | Out-Null
    New-Item -ItemType Directory -Force "$godotSc\editor_data" | Out-Null
    $ajustes = "[gd_resource type=`"EditorSettings`" format=3]`n`n[resource]`ninterface/editor/display_scale = 7`ninterface/editor/custom_display_scale = 1.15`n"
    [IO.File]::WriteAllText("$godotSc\editor_data\editor_settings-4.7.tres", $ajustes)
}
$Godot = "$godotSc\godot.exe"
Add-Type -AssemblyName System.Windows.Forms
$proyecto = Resolve-Path "$PSScriptRoot\..\.."
$copia = Join-Path $env:TEMP "cyberland_editor"
robocopy $proyecto $copia /MIR /XD respaldos herramientas /XF *.docx *.pdf /NFL /NDL /NJH /NJS | Out-Null
New-Item -ItemType Directory -Force $Salida | Out-Null

Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public class Ventana {
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr h, int x, int y, int w, int hh, bool r);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] public static extern bool SetCursorPos(int x, int y);
  [DllImport("user32.dll")] public static extern void mouse_event(int f, int x, int y, int d, int e);
  public struct RECT { public int Left, Top, Right, Bottom; }
}
"@
[Ventana]::SetProcessDPIAware() | Out-Null

foreach ($e in $Escenas) {
    $p = Start-Process -FilePath $Godot -ArgumentList @("-e", "--path", "`"$copia`"", "res://$e") -PassThru
    Start-Sleep -Seconds $Espera
    $p.Refresh()
    $h = $p.MainWindowHandle
    if ($h -eq [IntPtr]::Zero) { Start-Sleep 6; $p.Refresh(); $h = $p.MainWindowHandle }
    [Ventana]::ShowWindow($h, 1) | Out-Null
    [Ventana]::MoveWindow($h, 0, 0, 2400, 1350, $true) | Out-Null
    [Ventana]::SetForegroundWindow($h) | Out-Null
    Start-Sleep -Seconds 1
    [System.Windows.Forms.SendKeys]::SendWait("^{F1}")   # pantalla principal 2D
    Start-Sleep -Seconds 1
    # en los niveles se encuadra la calle o camino del mapa (se busca con el filtro de nodos);
    # en lo demás, el nodo raíz y se acerca la vista
    $esNivel = $e -like "escenas/niveles/*"
    if ($esNivel) {
        [Ventana]::SetCursorPos(150, 155) | Out-Null       # filtro de nodos
        [Ventana]::mouse_event(2, 0, 0, 0, 0); [Ventana]::mouse_event(4, 0, 0, 0, 0)
        [System.Windows.Forms.SendKeys]::SendWait($Encuadre)
        Start-Sleep -Milliseconds 800
        [Ventana]::SetCursorPos(150, 200) | Out-Null       # el filtro deja solo el nodo buscado, en la primera fila
    } else {
        [Ventana]::SetCursorPos(117, 200) | Out-Null
    }
    [Ventana]::mouse_event(2, 0, 0, 0, 0); [Ventana]::mouse_event(4, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 500
    [Ventana]::SetCursorPos(1300, 700) | Out-Null          # clic central en la vista 2D (no cambia la selección)
    [Ventana]::mouse_event(0x20, 0, 0, 0, 0); [Ventana]::mouse_event(0x40, 0, 0, 0, 0)
    Start-Sleep -Milliseconds 500
    [System.Windows.Forms.SendKeys]::SendWait("+f")      # Shift+F: encuadrar lo seleccionado
    Start-Sleep -Milliseconds 800
    if (-not $esNivel) {
        foreach ($i in 1..9) { [Ventana]::mouse_event(0x800, 0, 0, 120, 0); Start-Sleep -Milliseconds 150 }  # acercar
    } else {
        # se borra el filtro y se pliega Mundo para que se vea la estructura del nivel
        [Ventana]::SetCursorPos(150, 155) | Out-Null
        [Ventana]::mouse_event(2, 0, 0, 0, 0); [Ventana]::mouse_event(4, 0, 0, 0, 0)
        [System.Windows.Forms.SendKeys]::SendWait("^a{DEL}")
        Start-Sleep -Milliseconds 800
        [Ventana]::SetCursorPos(117, 224) | Out-Null
        [Ventana]::mouse_event(2, 0, 0, 0, 0); [Ventana]::mouse_event(4, 0, 0, 0, 0)
        Start-Sleep -Milliseconds 300
        [System.Windows.Forms.SendKeys]::SendWait("{LEFT}")
        Start-Sleep -Milliseconds 500
    }
    [Ventana]::SetCursorPos(117, 200) | Out-Null         # seleccionar el nodo raíz para llenar el Inspector
    [Ventana]::mouse_event(2, 0, 0, 0, 0); [Ventana]::mouse_event(4, 0, 0, 0, 0)
    [Ventana]::SetCursorPos(1300, 1300) | Out-Null
    Start-Sleep -Seconds 3
    $r = New-Object Ventana+RECT
    [Ventana]::GetWindowRect($h, [ref]$r) | Out-Null
    $r.Left += 8; $r.Right -= 8; $r.Bottom -= 8   # bordes invisibles de la ventana
    $w = $r.Right - $r.Left; $hh = $r.Bottom - $r.Top
    $bmp = New-Object System.Drawing.Bitmap $w, $hh
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($r.Left, $r.Top, 0, 0, $bmp.Size)
    $nombre = "editor_" + [IO.Path]::GetFileNameWithoutExtension($e) + ".png"
    $chica = New-Object System.Drawing.Bitmap 1600, 900
    $g2 = [System.Drawing.Graphics]::FromImage($chica)
    $g2.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g2.DrawImage($bmp, 0, 0, 1600, 900)
    $chica.Save((Join-Path $Salida $nombre), [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose(); $bmp.Dispose(); $g2.Dispose(); $chica.Dispose()
    "captura: $nombre ${w}x${hh}"
    Stop-Process -Id $p.Id -Force
    Start-Sleep -Seconds 2
}
