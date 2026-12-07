# Analisa os 10 vlogs de 22/11/2026 (Downloads): áudio 16 kHz + palavras (faster-whisper turbo) por arquivo.
# Saída em analise/: IMG_xxxx.wav, IMG_xxxx-palavras.json, transcricoes.txt
$ff = "C:\Users\kumyt\AppData\Local\CapCut\Apps\9.6.0.4097\ffmpeg.exe"
$py = "C:\Users\kumyt\AppData\Local\Programs\Python312\python.exe"
$pw = "C:\Users\kumyt\Documents\Projeto TK FILMES\TK FILMES\tk-filmes\videos\remotion\scripts\palavras-fw.py"
$an = Join-Path $PSScriptRoot "analise"
$tx = Join-Path $an "transcricoes.txt"
foreach ($n in 2068, 2069, 2070, 2071, 2072, 2074, 2075, 2076, 2077, 2078) {
  $f = "C:\Users\kumyt\Downloads\IMG_$n.MOV"
  $w = Join-Path $an "IMG_$n.wav"
  & $ff -hide_banner -loglevel error -y -i $f -ac 1 -ar 16000 -sample_fmt s16 $w
  Add-Content -Path $tx -Value "===== IMG_$n" -Encoding utf8
  & $py $pw $w (Join-Path $an "IMG_$n-palavras.json") 2>$null | Add-Content -Path $tx -Encoding utf8
}
Add-Content -Path $tx -Value "===== FIM" -Encoding utf8
