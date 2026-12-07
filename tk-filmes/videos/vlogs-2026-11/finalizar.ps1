# Finaliza cada vlog renderizado (cor bt709 faixa tv, como os outros vídeos da TK) e copia pro Drive com nome legível.
# Espera cada Vlog-<n>.mp4 aparecer (o render roda em paralelo, um por vez).
$ff = "C:\Users\kumyt\AppData\Local\CapCut\Apps\9.6.0.4097\ffmpeg.exe"
$out = "C:\Users\kumyt\Documents\Projeto TK FILMES\TK FILMES\tk-filmes\videos\remotion\out\vlogs"
$drive = "H:\Meu Drive\TK FILMES\02 CONTEÚDO TK\05 Vlogs (nov 2026)"
$nomes = [ordered]@{
  "2068" = "Vlog - Serra da Barriga (Consciência Negra)"; "2078" = "Vlog - Arrastão da Negritude (Consciência Negra)";
  "2069" = "Vlog - Rotina de produção"; "2070" = "Vlog - Gratidão"; "2071" = "Vlog - Apaixonada pelo marketing";
  "2072" = "Vlog - Corrida e Natal da Tamara"; "2074" = "Vlog - Gravar com criança (Pingo de Gente)";
  "2075" = "Vlog - Açougue e tatuagem da Ary"; "2076" = "Vlog - Feira de Empreendedorismo"; "2077" = "Vlog - Moda no Parque Bliss" }
$ordem = "2068", "2078", "2069", "2070", "2071", "2072", "2074", "2075", "2076", "2077"
for ($k = 0; $k -lt $ordem.Count; $k++) {
  $n = $ordem[$k]; $src = Join-Path $out "Vlog-$n.mp4"
  # pronto = o arquivo existe e o render já passou pro próximo (ou é o último e parou de crescer)
  while ($true) {
    if (Test-Path $src) {
      $prox = if ($k -lt $ordem.Count - 1) { Join-Path $out ("Vlog-" + $ordem[$k + 1] + ".mp4") } else { $null }
      $s1 = (Get-Item $src).Length; Start-Sleep -Seconds 20; $s2 = (Get-Item $src).Length
      if ($s1 -eq $s2 -and $s2 -gt 0) { break }
    } else { Start-Sleep -Seconds 20 }
  }
  $fin = Join-Path $out "final-$n.mp4"
  & $ff -hide_banner -loglevel error -y -i $src -vf "scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p" `
    -c:v h264_nvenc -preset p6 -rc vbr -cq 18 -b:v 0 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a copy -movflags +faststart $fin
  Copy-Item $fin (Join-Path $drive ($nomes[$n] + ".mp4")) -Force
  "$(Get-Date -Format HH:mm) $n finalizado e no Drive"
}
