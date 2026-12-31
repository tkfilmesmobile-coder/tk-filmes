# Converte os clipes usados, aplica a cor, monta e renderiza os vídeos da gravação de 07/12, em sequência.
# Log em perfil-video\out\2026-12-07\cadeia.log
param([string]$ids = 'ceia-e-os-dentes,natal-agradecimento,doce-de-natal-e-carie,ano-novo-agradecimento,meta-ir-ao-dentista,primeira-consulta-do-ano')
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot '..\perfil-video\out\2026-12-07') | Out-Null
$log = Join-Path $PSScriptRoot '..\perfil-video\out\2026-12-07\cadeia.log'
$clipes = (Get-Content cortes.json -Raw -Encoding utf8 | ConvertFrom-Json).videos | ForEach-Object { $_.trechos } | ForEach-Object { $_.arq } | Sort-Object -Unique
"[$(Get-Date -Format 'HH:mm:ss')] conversao: $($clipes.Count) clipes" | Out-File $log -Encoding utf8
& python preparar.py --mp4 @clipes 2>&1 | Out-File $log -Append -Encoding utf8
"[$(Get-Date -Format 'HH:mm:ss')] cor" | Out-File $log -Append -Encoding utf8
& python gradear.py 2>&1 | Out-File $log -Append -Encoding utf8
"[$(Get-Date -Format 'HH:mm:ss')] montagem" | Out-File $log -Append -Encoding utf8
& python montar.py ($ids -split ',') 2>&1 | Where-Object { $_ -notmatch 'WARN|graph engine|symlink|developer mode' } | Out-File $log -Append -Encoding utf8
"[$(Get-Date -Format 'HH:mm:ss')] render" | Out-File $log -Append -Encoding utf8
& powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'render_todos.ps1') -ids $ids -nomeLog render.log
"[$(Get-Date -Format 'HH:mm:ss')] fim" | Out-File $log -Append -Encoding utf8
