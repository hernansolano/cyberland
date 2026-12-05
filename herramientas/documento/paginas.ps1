# Abre el .docx con Word (solo lectura), lista las páginas de títulos, tablas y figuras
# y, si se indica, exporta el PDF. Lo usa sincronizar.py para los números del índice.
param(
    [Parameter(Mandatory)][string]$Docx,
    [string]$Json = "",
    [string]$Pdf = ""
)
$ErrorActionPreference = "Stop"
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $doc = $word.Documents.Open($Docx, $false, $true, $false)
    $doc.Repaginate()
    if ($Json -ne "") {
        $lista = New-Object System.Collections.ArrayList
        foreach ($p in $doc.Paragraphs) {
            $t = $p.Range.Text
            if ($t.Length -gt 0) { $t = $t.TrimEnd([char]13, [char]7) }
            $nivel = $p.OutlineLevel
            $tipo = ""
            if ($nivel -ge 1 -and $nivel -le 3 -and $t.Trim() -ne "") { $tipo = "h$nivel" }
            elseif ($t -match '^TABLA [IVXLC]+$') { $tipo = "tabla" }
            elseif ($t -match '^Figura \d+\. ' -and -not $t.Contains("`t")) { $tipo = "figura" }
            if ($tipo -ne "") {
                [void]$lista.Add([ordered]@{ tipo = $tipo; texto = $t; pagina = $p.Range.Information(1) })
            }
        }
        $total = $doc.ComputeStatistics(2)
        $salida = [ordered]@{ paginas = $total; elementos = $lista }
        [IO.File]::WriteAllText($Json, ($salida | ConvertTo-Json -Depth 4), (New-Object Text.UTF8Encoding $false))
    }
    if ($Pdf -ne "") {
        $doc.ExportAsFixedFormat($Pdf, 17)
    }
    $doc.Close([ref]0)
}
finally {
    $word.Quit()
    [void][Runtime.InteropServices.Marshal]::ReleaseComObject($word)
}
