# Agenda na Post for Me (conta @passaportedogaleguinho, spc_FORKU8NqK4UrTyfHVM6F) a semana de 11 a 16/12/2026
# (pedido da Talyta, 2026-12-10): de manhã (9h) o carrossel do tema do vídeo da véspera, à noite (19h) o próximo vídeo.
# Cada post leva 3 stories (regra do cliente), 5, 10 e 15 minutos depois. Espera entre envios por causa do limite da
# Post for Me (429 não cria post, então repetir não duplica). Ids em agendados.md.
Set-Location (Resolve-Path "$PSScriptRoot\..\..\..\..")
$node = "$env:LOCALAPPDATA\Programs\node\node.exe"
$pub = ".claude/skills/publicar-social-ratos/scripts/publish-postforme.js"
$d = "clientes/passaporte-do-galeguinho/posts/2026-12"
$conta = "spc_FORKU8NqK4UrTyfHVM6F"
$reg = "$d/agendados.md"
# Retomada de 2026-12-14: a 1ª execução parou em 13/12 (a sessão fechou). O carrossel do lanche simples (14/12, 9h)
# não saiu; os três carrosséis que faltavam andaram um dia (15, 16 e 17/12, 9h). Os vídeos ficam nos dias combinados.
# Item que já está em agendados.md é pulado: rodar de novo não duplica.
$grade = @(
  @("2026-12-14", "19:00", "video", "2026-12-14-video-pedido-chegou"),
  @("2026-12-15", "09:00", "carrossel", "2026-12-carrossel-lanche-simples"),
  @("2026-12-15", "19:00", "video", "2026-12-15-video-duvidas"),
  @("2026-12-16", "09:00", "carrossel", "2026-12-carrossel-pedido-chegou"),
  @("2026-12-17", "09:00", "carrossel", "2026-12-carrossel-duvidas")
)
function Envia([string[]]$extra, [string]$rotulo) {
  if ((Test-Path $reg) -and (Select-String -Path $reg -Pattern ("| " + $rotulo + " | sp_") -SimpleMatch -Quiet)) { Write-Output "$rotulo ja agendado"; return }
  for ($t = 1; $t -le 4; $t++) {
    $out = (& $node --env-file=.env $pub --platform instagram --account-id $conta @extra 2>&1 | Out-String)
    $id = [regex]::Match($out, "(sp_\w+)").Groups[1].Value
    if ($id) { Add-Content $reg "| $rotulo | $id |" -Encoding utf8; Write-Output "$rotulo -> $id"; return }
    Write-Output "${rotulo}: falhou (tentativa $t): $($out.Trim() -replace '\s+', ' ')"
    Start-Sleep -Seconds 120
  }
  Add-Content $reg "| $rotulo | FALHOU |" -Encoding utf8
}

if (-not (Test-Path $reg)) { Set-Content $reg "# Agendados na Post for Me · Galeguinho, 11 a 16/12/2026`n`n| quando · o quê | id |`n|---|---|" -Encoding utf8 }
foreach ($g in $grade) {
  $dia, $hora, $tipo, $id = $g
  $quando = "${dia}T${hora}:00-03:00"
  if ($tipo -eq "video") {
    Envia @("--video", "$d/$id.mp4", "--caption-file", "$d/$id-legenda.md", "--schedule", $quando) "$dia $hora reels $id"
  } else {
    $imgs = (Get-ChildItem "$d/$id-slide-*.png" | Sort-Object Name | ForEach-Object { "$d/" + $_.Name }) -join ","
    Envia @("--images", $imgs, "--caption-file", "$d/$id-legenda.md", "--schedule", $quando) "$dia $hora carrossel $id"
  }
  Start-Sleep -Seconds 75
  $base = [datetime]::ParseExact("$dia $hora", "yyyy-MM-dd HH:mm", $null)
  foreach ($n in 1, 2, 3) {
    $h = $base.AddMinutes(5 * $n).ToString("yyyy-MM-ddTHH:mm:00-03:00")
    Envia @("--images", "$d/$id-story-0$n.png", "--placement", "stories", "--caption", "Passaporte do Galeguinho", "--schedule", $h) "$dia story $n de $id"
    Start-Sleep -Seconds 75
  }
}
Write-Output "fim"
