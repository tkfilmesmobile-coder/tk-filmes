# Um quadro por cena, lado a lado (pra identificar quem aparece). uso: cenas.ps1 <n> <t1,t2,...>
param([string]$n, [string]$tempos)
$ff = "C:\Users\kumyt\AppData\Local\CapCut\Apps\9.6.0.4097\ffmpeg.exe"
$an = Join-Path $PSScriptRoot "analise"
$ts = $tempos.Split(",") | % { [double]$_ }
$i = 0; $in = @()
foreach ($t in $ts) { & $ff -hide_banner -loglevel error -y -ss $t -i "C:\Users\kumyt\Downloads\IMG_$n.MOV" -frames:v 1 -vf scale=150:-1 "$env:TEMP\s$i.jpg"; $in += "-i"; $in += "$env:TEMP\s$i.jpg"; $i++ }
$fc = ((0..($i - 1) | % { "[$_]" }) -join '') + "hstack=$i"
& $ff -hide_banner -loglevel error -y @in -filter_complex $fc (Join-Path $an "cenas-$n.jpg")
