# Assina as fotos tratadas da Chácara Flor de Mandacaru: selo da logo num canto + frase do vídeo embaixo, no centro.
# Pedidos da Talyta em 06/12/2026: logo elegante em todas as fotos + a frase de impacto do vídeo;
# depois: selo no cantinho, onde não interfira na decoração, e frase um pouco maior no mesmo lugar.
# O canto é escolhido sozinho (o de menos detalhe); -Canto força: "IMG_2669=id,IMG_2670=se"
#   se = superior esquerdo, sd = superior direito, ie = inferior esquerdo, id = inferior direito.
# Uso: .\assinar-fotos.ps1 -Entrada <fotos tratadas> -Saida <pasta> [-Arquivos ...] [-Canto ...]
param(
  [Parameter(Mandatory)] [string]$Entrada,
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Logo = (Join-Path $PSScriptRoot "..\assets\logo-mandacaru-150.png"),
  [string]$Frase = "Seu evento começa aqui",
  [string[]]$Arquivos,
  [string]$Canto = "",
  [double]$TamLogo = 0.12,   # diâmetro do selo, fração da largura
  [double]$Margem = 0.045,   # distância do selo até a borda, fração da largura
  [double]$TamFrase = 0.056, # tamanho da frase, fração da largura
  [double]$Escuro = 0.50     # força do degradê escuro na base (legibilidade)
)
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$serif = 'C\:/Windows/Fonts/PER_____.TTF'
New-Item -ItemType Directory -Force $Saida | Out-Null
$txt = Join-Path $Saida "_frase.txt"
[IO.File]::WriteAllText($txt, $Frase, (New-Object System.Text.UTF8Encoding($false)))
$txtF = $txt.Replace('\','/').Replace(':','\:')
function N($x) { ([double]$x).ToString([Globalization.CultureInfo]::InvariantCulture) }
$forcado = @{}
foreach ($par in ($Canto -split ',')) { if ($par -match '^\s*(\w+?)(\.JPG)?\s*=\s*(se|sd|ie|id)\s*$') { $forcado[$Matches[1].ToUpper()] = $Matches[3] } }

# Quanto detalhe tem cada canto (média das bordas detectadas numa cópia reduzida).
function Medir-Cantos($arq, $W, $H) {
  $k = 600.0 / $W; $R = [int](($TamLogo + 2 * $Margem) * $W * $k); $h = [int]($H * $k)
  $pos = @{ se = "0:0"; sd = "$(600-$R):0"; ie = "0:$($h-$R)"; id = "$(600-$R):$($h-$R)" }
  $res = @{}
  foreach ($c in $pos.Keys) {
    $l = & $ff -hide_banner -i $arq -vf "scale=600:-2,crop=$($R):$($R):$($pos[$c]),edgedetect=low=0.08:high=0.25,signalstats,metadata=print:key=lavfi.signalstats.YAVG" -f null - 2>&1 | Select-String 'YAVG='
    $v = [double]::Parse(([regex]::Match("$l", 'YAVG=([\d.]+)').Groups[1].Value), [Globalization.CultureInfo]::InvariantCulture)
    if ($c -like 'i*') { $v *= 0.9 }   # leve preferência pelos cantos de baixo
    $res[$c] = $v
  }
  $res
}

$lista = if ($Arquivos) { $Arquivos | ForEach-Object { Get-Item (Join-Path $Entrada $_) } } else { Get-ChildItem $Entrada -Filter *.JPG }
foreach ($f in $lista) {
  $m = [regex]::Match(((& $ff -hide_banner -i $f.FullName 2>&1 | Select-String 'Video:').Line), '(\d{3,5})x(\d{3,5})')
  $W = [int]$m.Groups[1].Value; $H = [int]$m.Groups[2].Value
  $S  = 2 * [int]($W * $TamLogo / 2)
  $mg = [int]($W * $Margem)
  $fs = [int]($W * $TamFrase)
  $p  = [int]($S * 0.12)
  $yTxt = $H - [int]($W * 0.075) - $fs
  $sh = [math]::Max(2, [int]($fs * 0.05))
  $nome = $f.BaseName.ToUpper()
  if ($forcado.ContainsKey($nome)) { $c = $forcado[$nome]; $info = "forçado" }
  else { $med = Medir-Cantos $f.FullName $W $H; $c = ($med.GetEnumerator() | Sort-Object Value | Select-Object -First 1).Key
         $info = (($med.GetEnumerator() | Sort-Object Name | % { "$($_.Key) $([math]::Round($_.Value,1))" }) -join ' ') }
  $xLogo = if ($c -like '*e') { $mg } else { $W - $mg - $S }
  $yLogo = if ($c -like 's*') { $mg } else { $H - $mg - $S }
  $g = "[0:v]format=rgba[base];" +
    "color=c=black:s=16x256,format=rgba,geq=r=0:g=0:b=0:a='255*$(N $Escuro)*pow(clip((Y/H-0.58)/0.42\,0\,1)\,1.5)',scale=$($W):$($H)[grad];" +
    "[base][grad]overlay=0:0[b1];" +
    "[1:v]scale=$($S):$($S):flags=lanczos,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*0.96*clip((W/2-1-hypot(X-W/2+0.5\,Y-H/2+0.5))/2\,0\,1)',split[lg][lg2];" +
    "[lg2]pad=$($S+2*$p):$($S+2*$p):$($p):$($p):color=black@0,geq=r=0:g=0:b=0:a='alpha(X,Y)*0.5',gblur=sigma=$([int]($S/22))[sombra];" +
    "[b1][sombra]overlay=$($xLogo-$p):$($yLogo-$p+[int]($S*0.025))[b2];" +
    "[b2][lg]overlay=$($xLogo):$($yLogo)[b3];" +
    "[b3]drawtext=fontfile='$serif':textfile='$txtF':fontsize=$($fs):fontcolor=white:x=(w-tw)/2:y=$($yTxt):shadowcolor=black@0.45:shadowx=$($sh):shadowy=$($sh)," +
    "scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p[out]"
  $dst = Join-Path $Saida $f.Name
  & $ff -hide_banner -loglevel error -y -i $f.FullName -i $Logo -filter_complex $g -map "[out]" -frames:v 1 -update 1 -q:v 1 $dst
  if ($LASTEXITCODE -ne 0) { Write-Output "FALHOU: $($f.Name)" } else { Write-Output "ok: $($f.Name) canto $c ($info)" }
}
Remove-Item $txt -ErrorAction SilentlyContinue