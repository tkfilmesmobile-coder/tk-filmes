# Renderiza os vídeos da diárias de 19/11 e 03/12, exporta em yuv420p (faixa de TV, abre em qualquer player e no
# Instagram) e confere cada um. Log em out\2026-12-03\render.log.
param([string[]]$ids = @('vlog-2026-11-19','vlog-2026-12-03','dente-parou-de-doer','natal-antes-do-recesso','arrancar-nao-e-a-unica-saida','anestesia-infantil','comunicacao-crianca'), [string]$nomeLog = 'render.log')
$ErrorActionPreference = 'Continue'
$ids = @($ids | ForEach-Object { $_ -split ',' } | Where-Object { $_ })  # -File passa "a,b,c" como um texto só
$env:Path = "$env:LOCALAPPDATA\Programs\node;$env:Path"
$pv = Join-Path $PSScriptRoot '..\perfil-video'
Set-Location $pv
$out = 'out\2026-12-03'
New-Item -ItemType Directory -Force $out | Out-Null
$log = Join-Path $out $nomeLog  # um log por lote (dois lotes ao mesmo tempo não brigam pelo arquivo)
$ff = 'node_modules\@remotion\compositor-win32-x64-msvc\ffmpeg.exe'
$py = "$env:LOCALAPPDATA\Programs\Python312\python.exe"
"[$(Get-Date -Format 'HH:mm:ss')] inicio: $($ids -join ', ')" | Out-File $log -Append -Encoding utf8
foreach ($id in $ids) {
  $t = Get-Date
  & npx.cmd remotion render $id "$out\$id-render.mp4" --concurrency=4 --log=error --browser-executable="C:\Program Files\Google\Chrome\Application\chrome.exe" 2>&1 | Out-File $log -Append -Encoding utf8
  if (Test-Path "$out\$id-render.mp4") {
    & $ff -v error -y -i "$out\$id-render.mp4" -vf "scale=in_range=pc:out_range=tv,format=yuv420p" -color_range tv -c:v libx264 -profile:v high -crf 18 -preset medium -c:a aac -b:a 192k -movflags +faststart "$out\$id.mp4" 2>&1 | Out-File $log -Append -Encoding utf8
    & $py (Join-Path $PSScriptRoot 'conferir.py') "$out\$id.mp4" "$out\$id-conferir.jpg" 2>&1 | Out-File $log -Append -Encoding utf8
    $modo = if ($id -match 'vlog|crianca|infantil') { '--vlog' } else { '' }
    & $py (Join-Path $PSScriptRoot 'enquadramento.py') "$out\quadros" "$out\$id.mp4" $modo 2>$null | Out-File $log -Append -Encoding utf8  # 2026-12-13: vídeo inteiro, 1 quadro por segundo
    "[$(Get-Date -Format 'HH:mm:ss')] $id ok em $([int]((Get-Date) - $t).TotalSeconds)s" | Out-File $log -Append -Encoding utf8
  } else {
    "[$(Get-Date -Format 'HH:mm:ss')] $id FALHOU" | Out-File $log -Append -Encoding utf8
  }
}
"[$(Get-Date -Format 'HH:mm:ss')] fim" | Out-File $log -Append -Encoding utf8
