# Abre el .pptx en PowerPoint real (Windows), informa lo que PowerPoint lee de cada diapositiva
# y exporta PNG para la revision visual. Si PowerPoint no esta instalado, lo dice y termina.
# Uso: powershell -ExecutionPolicy Bypass -File verificar_powerpoint.ps1 -Pptx "C:\ruta\animada.pptx" -Salida "C:\ruta\png"
param([Parameter(Mandatory=$true)][string]$Pptx, [Parameter(Mandatory=$true)][string]$Salida)
try { $pp = New-Object -ComObject PowerPoint.Application } catch { Write-Output "PowerPoint no esta disponible: omitiendo esta verificacion."; exit 0 }
$pres = $pp.Presentations.Open((Resolve-Path $Pptx).Path, $true, $false, $false)
foreach ($s in $pres.Slides) {
  $formas = 0; $imgs = 0
  foreach ($sh in $s.Shapes) { if ($sh.Type -eq 13) { $imgs++ } elseif ($sh.Type -eq 6) { $formas += $sh.GroupItems.Count } else { $formas++ } }
  $seq = $s.TimeLine.MainSequence; $clics = 0
  for ($i = 1; $i -le $seq.Count; $i++) { if ($seq.Item($i).Timing.TriggerType -eq 1) { $clics++ } }
  "Diapositiva {0}: formas={1} imagenes={2} transicion={3} efectos={4} clics={5}" -f $s.SlideIndex, $formas, $imgs, $s.SlideShowTransition.EntryEffect, $seq.Count, $clics
}
New-Item -ItemType Directory -Force $Salida | Out-Null
$pres.Export((Resolve-Path $Salida).Path, "PNG", 1280, 720)
$pres.Close()
Write-Output "PNG exportados en $Salida"
