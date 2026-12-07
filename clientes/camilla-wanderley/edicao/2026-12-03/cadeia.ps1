# Cor dos trechos usados, montagem dos planos e render dos vídeos das diárias de 19/11 e 03/12, em sequência.
# Log em perfil-video\out\2026-12-03\cadeia.log
param([string]$ids = 'dente-parou-de-doer,natal-antes-do-recesso,arrancar-nao-e-a-unica-saida,vlog-2026-11-19,vlog-2026-12-03')
Set-Location $PSScriptRoot
$py = "$env:LOCALAPPDATA\Programs\Python312\python.exe"
New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot '..\perfil-video\out\2026-12-03') | Out-Null
$log = Join-Path $PSScriptRoot '..\perfil-video\out\2026-12-03\cadeia.log'
"[$(Get-Date -Format 'HH:mm:ss')] cor" | Out-File $log -Encoding utf8
& $py gradear.py 2>&1 | Out-File $log -Append -Encoding utf8
"[$(Get-Date -Format 'HH:mm:ss')] montagem" | Out-File $log -Append -Encoding utf8
& $py montar.py ($ids -split ',') 2>&1 | Where-Object { $_ -notmatch 'WARN|graph engine' } | Out-File $log -Append -Encoding utf8
"[$(Get-Date -Format 'HH:mm:ss')] render" | Out-File $log -Append -Encoding utf8
& powershell -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'render_todos.ps1') -ids $ids -nomeLog render.log
"[$(Get-Date -Format 'HH:mm:ss')] fim" | Out-File $log -Append -Encoding utf8
