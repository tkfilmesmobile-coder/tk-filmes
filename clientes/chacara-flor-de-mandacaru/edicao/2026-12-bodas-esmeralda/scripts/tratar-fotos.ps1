# Tratamento de cor das fotos da Chácara Flor de Mandacaru (Bodas de Esmeralda, 05/12/2026)
# Pedido da Talyta (06/12/2026): cor mais viva, toque de sol, tom romântico, tudo suave,
# sem mudar nada da foto (sem recorte, sem retoque): só cor, brilho difuso e luz de sol.
#
# Uso: .\tratar-fotos.ps1 -Entrada <pasta com .JPG> -Saida <pasta> [-Largura 0] [-Arquivos IMG_2669.JPG,...]
#   -Largura 0 = resolução original; um número (ex. 900) = prévia reduzida.
param(
  [Parameter(Mandatory)] [string]$Entrada,
  [Parameter(Mandatory)] [string]$Saida,
  [int]$Largura = 0,
  [string[]]$Arquivos,
  # Cor aprovada pela Talyta em 06/12/2026 (opção "2"): cor valorizada + filtro de cinema por cima.
  # Já recusadas: saturada demais; cinematográfica contida; clara/arejada (A e B).
  [string]$Cor = "curves=master='0/0.03 0.2/0.14 0.5/0.50 0.8/0.86 1/0.95'," +
                 "vibrance=intensity=0.30,eq=saturation=1.10," +
                 "colorbalance=rs=-0.06:gs=0:bs=0.05:rm=0.012:bm=-0.012:rh=0.05:gh=0.012:bh=-0.045," +
                 "selectivecolor=reds='-0.05 0.03 0.05 0':yellows='-0.03 0 0.05 0':greens='-0.10 0 0.02 0.05':cyans='-0.15 0 0.05 0'",
  [double]$LuzSol = 0.06,
  [double]$Brilho = 0.22,
  [double]$Vinheta = 0.45,
  [double]$Halacao = 0.25,  # brilho quente em volta das luzes (filtro de cinema), 0 = desligado
  [double]$Grao = 8,        # grão de filme na luminância, 0 = desligado
  # -Suave: opção 2 com vermelho/rosa/laranja contidos (pedido da Talyta em 06/12/2026 para
  # IMG_2682 a IMG_2686: mesa laranja e flores vermelhas saturadas demais).
  [switch]$Suave,
  # -Verde: o -Suave sem o amarelado no fundo verde (verde esmeralda, sem luz de sol, halação menor).
  # Pedido da Talyta em 06/12/2026 para IMG_2682 e IMG_2683.
  [switch]$Verde
)
if ($Verde) {
  $Cor = "curves=master='0/0.03 0.2/0.14 0.5/0.50 0.8/0.86 1/0.95',vibrance=intensity=0.18,eq=saturation=1.0," +
         "colorbalance=rs=-0.06:gs=0:bs=0.06:rm=-0.01:bm=0.01:rh=0.0:gh=0:bh=0.0," +
         "selectivecolor=reds='0.03 0 0.02 0':yellows='0.08 0 -0.10 0':greens='0.10 0 -0.15 0.05':cyans='-0.15 0 0.05 0'," +
         "huesaturation=saturation=-0.32:colors=r+m:strength=1,huesaturation=saturation=-0.12:colors=y:strength=1,huesaturation=hue=10:colors=g+y:strength=1"
  $LuzSol = 0; $Halacao = 0.10; $Suave = $false
}
if ($Suave) {
  $Cor = "curves=master='0/0.03 0.2/0.14 0.5/0.50 0.8/0.86 1/0.95'," +
         "vibrance=intensity=0.18,eq=saturation=1.0," +
         "colorbalance=rs=-0.06:gs=0:bs=0.05:rm=0.012:bm=-0.012:rh=0.05:gh=0.012:bh=-0.045," +
         "selectivecolor=reds='0.03 0 0.02 0':yellows='-0.03 0 0.05 0':greens='-0.10 0 0.02 0.05':cyans='-0.15 0 0.05 0'," +
         "huesaturation=saturation=-0.32:colors=r+m:strength=1,huesaturation=saturation=-0.10:colors=y:strength=1"
}
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
New-Item -ItemType Directory -Force $Saida | Out-Null

# Luz de sol vindo do canto superior direito (dourado), gerada pequena e ampliada (fica lisa).
$sol = "color=c=black:s=300x400,format=rgb24," +
       "geq=r='255*exp(-(pow(X-W*0.92,2)+pow(Y+H*0.06,2))/(2*pow(W*0.45,2)))':" +
       "g='178*exp(-(pow(X-W*0.92,2)+pow(Y+H*0.06,2))/(2*pow(W*0.45,2)))':" +
       "b='96*exp(-(pow(X-W*0.92,2)+pow(Y+H*0.06,2))/(2*pow(W*0.45,2)))'"

$lista = if ($Arquivos) { $Arquivos | ForEach-Object { Get-Item (Join-Path $Entrada $_) } } else { Get-ChildItem $Entrada -Filter *.JPG }
foreach ($f in $lista) {
  $esc = if ($Largura -gt 0) { "scale=$($Largura):-2," } else { "" }
  $w = $Largura
  if ($w -le 0) { $w = [int]([regex]::Match(((& $ff -hide_banner -i $f.FullName 2>&1 | Select-String 'Video:').Line), '(\d{3,5})x\d{3,5}').Groups[1].Value) }
  $sigma = [math]::Round($w / 90, 1)
  $grafo = "[0:v]$($esc)format=gbrp," +
    # cor cinematográfica (sem pl=1 no colorbalance: quebra cor saturada)
    "$Cor,format=gbrp," +
    "split[base][g];" +
    # brilho difuso suave (efeito Orton leve)
    "[g]gblur=sigma=$($sigma)[blur];" +
    "[base][blur]blend=all_mode=softlight:all_opacity=$($Brilho.ToString([Globalization.CultureInfo]::InvariantCulture))[glow];" +
    "$sol[sol0];[sol0][glow]scale2ref=w=iw:h=ih[sol][glow2];" +
    "[glow2][sol]blend=all_mode=screen:all_opacity=$($LuzSol.ToString([Globalization.CultureInfo]::InvariantCulture)),format=gbrp[luz0];" +
    # halação: realces desfocados e tingidos de laranja, somados por tela (assinatura de filme)
    "[luz0]split[l1][l2];[l2]curves=all='0/0 0.72/0 1/1',gblur=sigma=$([math]::Round($w/45,1)),colorchannelmixer=rr=1:gg=0.55:bb=0.25,format=gbrp[hal];" +
    "[l1][hal]blend=all_mode=screen:all_opacity=$($Halacao.ToString([Globalization.CultureInfo]::InvariantCulture)),format=gbrp[luz];" +
    # vinheta como máscara (vignette direto em gbrp escurece só o verde = cantos roxos)
    "color=c=white:s=300x400,format=yuv444p,vignette=angle=PI/5,format=gbrp[vg0];[vg0][luz]scale2ref=w=iw:h=ih[vg][luz2];" +
    "[luz2][vg]blend=all_mode=multiply:all_opacity=$($Vinheta.ToString([Globalization.CultureInfo]::InvariantCulture)),format=gbrp," +
    "scale=out_color_matrix=bt601:out_range=pc,format=yuvj444p$(if ($Grao -gt 0) { ",noise=c0s=$([int]$Grao):c0f=u" })[out]"
  $dst = Join-Path $Saida $f.Name
  & $ff -hide_banner -loglevel error -y -i $f.FullName -filter_complex $grafo -map "[out]" -frames:v 1 -update 1 -q:v 1 $dst
  if ($LASTEXITCODE -ne 0) { Write-Output "FALHOU: $($f.Name)" } else { Write-Output "ok: $($f.Name)" }
}

