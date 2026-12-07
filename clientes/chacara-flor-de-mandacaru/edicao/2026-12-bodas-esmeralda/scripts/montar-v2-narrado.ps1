# Vídeo 2 · narrado e dinâmico · Chácara Flor de Mandacaru (06/12/2026)
# Talyta: narração dela (WhatsApp 13.37.50), música Download (10), base de edição Download (9)
# (fundo de papel, fotos em cartões) + complementos (palavra grande por item, transições rápidas).
# Material: decoração das bodas (IMG_2668.MOV), fotos tratadas e o vídeo de julho da pasta HELENA (0706).
# Revisão 2 (pedido da Talyta, 06/12/2026):
#  - legendas do vídeo de julho ficam como estão (sem faixa por cima); frase nova só acima delas,
#    no mesmo estilo (condensada branca com sombra)
#  - tipografia das artes da chácara no Drive: títulos Berlin Sans FB Bold em dois verdes,
#    texto em Century Gothic, destaques em Arial Rounded Bold, @ em terracota
#  - áudio tratado: narração com declip, EQ, de-esser, compressor e limitador; volume final medido
#    em duas passadas e ganho fixo (sem bombear), limitador no fim
#  - efeitos sonoros gerados aqui: whoosh nas transições, swoosh nos cortes com zoom, impacto nos
#    flashes e feixes, pop nos cartões
#  - movimento: zoom in/out em todos os planos, "soco" de zoom nos cortes da parte rápida, cartões
#    entrando com pulo (escala com overshoot)
#  - tempo do vídeo = tempo da narração; música [0-22,59] + [11,34-fim]: o piano entra no "Seja para renovar votos"
#  - sem estabilização, sem porta-retrato do casal, sem lembrancinhas com nomes
param(
  [Parameter(Mandatory)] [string]$Bruto,      # IMG_2668.MOV
  [Parameter(Mandatory)] [string]$Julho,      # 0706(1).mp4
  [Parameter(Mandatory)] [string]$Musica,     # wav da música (Download 10)
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Base = (Join-Path $PSScriptRoot ".."),
  [string]$Trab = "$env:TEMP\mandacaru-v2n",
  [int[]]$So,                                  # renderiza só estes planos (1 = primeiro)
  [switch]$SoMontagem,
  [switch]$SoAudio
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($x) { ([double]$x).ToString('0.####', $inv) }
function Q($t) { [math]::Round([double]$t * 30) / 30 }
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$fps = 30; $total = 70.50
$Narracao = Join-Path $Base "audio\narracao-2026-12-06.ogg"
$Logo     = Join-Path $Base "assets\logo-mandacaru-150.png"
$Feixe    = Join-Path $Base "assets\feixe-luz.mp4"
$Fotos    = Join-Path $Base "out\fotos-tratadas"
$feixeDur = 1.2

# fontes das artes da chácara (IDENTIDADE VISUAL no Drive) e das legendas do vídeo de julho
$fTit   = 'C\:/Windows/Fonts/BRLNSB.TTF'      # títulos (O PODER DA CHACARRA)
$fCorpo = 'C\:/Windows/Fonts/GOTHIC.TTF'      # texto corrido (Conheça os benefícios)
$fCorpoB= 'C\:/Windows/Fonts/GOTHICB.TTF'
$fRed   = 'C\:/Windows/Fonts/ARLRDBD.TTF'     # destaque arredondado (Onde estamos localizados)
$fLeg   = 'C\:/Windows/Fonts/FRADMCN.TTF'     # legendas de julho (Franklin Gothic Demi Cond)
$creme = '0xEDE4D3'; $verdeE = '0x3F5A36'; $verdeC = '0x6E8F4A'; $terra = '0xC0532F'
$sombra = "shadowcolor=black@0.60:shadowx=3:shadowy=4"

# ---------- cor (a mesma da v7 e das fotos) ----------
$grade = "format=gbrp," +
  "curves=master='0/0.045 0.2/0.16 0.5/0.48 0.8/0.83 1/0.95'," +
  "eq=saturation=0.94,vibrance=intensity=0.15," +
  "colorbalance=rs=-0.05:gs=0.005:bs=0.05:rm=0.01:bm=-0.01:rh=0.04:gh=0.012:bh=-0.04," +
  "selectivecolor=reds='0.05 0 0 0':yellows='0.04 0 -0.04 0':greens='0.06 0 -0.03 0.03',format=gbrp"
function Brilho($s) { "split[a$s][b$s];[b$s]gblur=sigma=14[bl$s];[a$s][bl$s]blend=all_mode=softlight:all_opacity=0.22,format=gbrp" }
function Lento($vel) { $f = 30.0 / $vel; "minterpolate=fps=$(N $f):mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,setpts=(PTS-STARTPTS)*$(N $f)/30,fps=30" }
$fim = "noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
$enc = @('-c:v','libx264','-preset','medium','-crf','12','-r',"$fps",'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709')
$vinheta = Join-Path $Trab 'vinheta.png'
if (-not (Test-Path $vinheta)) { & $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=white:s=1080x1920,format=yuv444p,vignette=angle=PI/5,format=gbrp" -frames:v 1 -update 1 $vinheta }

# ---------- movimento ----------
# zoom contínuo (in ou out) ao longo do plano + "soco" (começa 12% mais perto e abre em 0,4 s) nos cortes rápidos.
# Feito com zoompan sobre o quadro em 2x, pra não serrilhar.
function Zoom($tipo, $len, $lead, [double]$amp = 0.08, [switch]$Soco) {
  $tt = "(on/30-$(N $lead))"
  $x = "min(max($tt/$(N ([math]::Max(0.1, $len-$lead))),0),1)"
  $b = if ($tipo -eq 'out') { "(1+$(N $amp)*(1-$x))" } else { "(1+$(N $amp)*$x)" }
  $s = if ($Soco) { "+0.12*pow(max(0,1-max($tt,0)/0.40),3)" } else { "" }
  "scale=2160:3840:flags=bicubic,zoompan=z='$b$s':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30"
}
function Ease($a, $d = 0.5) { "(1-pow(1-min(max((t-$(N $a))/$d,0),1),3))" }
# pulo: 0 -> passa um pouco de 1 -> 1 (back-out)
function Pulo($a, $d = 0.45) { $x = "min(max((t-$(N $a))/$d,0),1)"; "(1+2.70158*pow($x-1,3)+1.70158*pow($x-1,2))" }

# ---------- textos ----------
$script:nt = 0
function Arq($txt) { $script:nt++; $f = Join-Path $Trab "t$($script:nt).txt"; [IO.File]::WriteAllText($f, $txt, $utf8); $f.Replace('\','/').Replace(':','\:') }
function Alfa($a, $b, $f = 0.25) { if ($b -ge 900) { "alpha='if(lt(t,$(N $a)),0,min(1,(t-$(N $a))/$f))'" } else { "alpha='if(lt(t,$(N $a)),0,if(lt(t,$(N $a)+$f),(t-$(N $a))/$f,if(lt(t,$(N $b)-$f),1,if(lt(t,$(N $b)),($(N $b)-t)/$f,0))))'" } }
# estilos sobre vídeo: fonte, tamanho, cor, y (topo), sombra
$estilos = @{
  'L'  = @($fLeg,   58, 'white', 1092, $true)   # frase a mais, acima da legenda de julho, no estilo dela
  'L0' = @($fLeg,   64, 'white', 1180, $true)   # no lugar da legenda (plano sem legenda)
  'I'  = @($fRed,   74, 'white', 1480, $true)   # frase sobre a decoração
  '40' = @($fTit,  190, 'white', 720,  $true)
  'C'  = @($fCorpo, 70, 'white', 960,  $true)
}
function Texto($e, $txt, $a, $b = 999, [switch]$Fixo) {
  $s = $estilos[$e]
  $y = if ($Fixo) { "$($s[3])" } else { "$($s[3])+26*pow(max(0,1-(t-$(N $a))/0.4),2)" }
  $sh = if ($s[4]) { ":$sombra" } else { "" }
  "drawtext=fontfile='$($s[0])':textfile='$(Arq $txt)':fontsize=$($s[1]):fontcolor=$($s[2]):x=(w-tw)/2:y='$y'$($sh):$(Alfa $a $b)"
}
# título de papel: fonte, tamanho, cor, y, início (tempo do clipe)
function TP($font, $size, $cor, $txt, $y, $a, $sobe = 26) {
  "drawtext=fontfile='$font':textfile='$(Arq $txt)':fontsize=$($size):fontcolor=$($cor):x=(w-tw)/2:y='$y+$sobe*pow(max(0,1-(t-$(N $a))/0.4),2)':$(Alfa $a 999)"
}

# ---------- cartões (máscara arredondada + sombra) ----------
function Mascara($w, $h, $r = 28) {
  $f = Join-Path $Trab "mask-$($w)x$($h)-$r.png"
  if (-not (Test-Path $f)) {
    & $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=black:s=$($w)x$($h),format=gray" -vf "geq=lum='255*clip($r+0.5-hypot(max(0,abs(X-W/2+0.5)-(W/2-$r)),max(0,abs(Y-H/2+0.5)-(H/2-$r))),0,1)'" -frames:v 1 -update 1 $f
  }
  $f
}
function CartaoPNG($src, $w, $h, $rot, $dst) {
  $m = Mascara $w $h
  $g = "[0:v]scale=$($w):$($h):force_original_aspect_ratio=increase:flags=lanczos,crop=$($w):$($h),format=rgba[c];[1:v]format=gray[m];" +
       "[c][m]alphamerge,pad=$($w+160):$($h+160):80:80:color=black@0,rotate=a=$(N $rot):c=none,split[a][b];" +
       "[b]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.42,gblur=sigma=18[s];[s][a]overlay=-10:-18:format=auto,format=rgba"
  & $ff -hide_banner -loglevel error -y -i $src -i $m -filter_complex $g -frames:v 1 -update 1 $dst
}
function Papel($len) { "color=c=$($creme):s=1080x1920:r=$($fps):d=$(N $len),format=gbrp,noise=alls=5:allf=t" }

# ---------- planos (tempo do vídeo = tempo da narração) ----------
# entra: C corte · W chicote (deslize + borrão) · F flash branco · L feixe de luz · D fusão
# mov: in/out (zoom contínuo) · soco = zoom de impacto no corte
$trans = @{ 'C' = 2/30; 'W' = 8/30; 'F' = 6/30; 'L' = 12/30; 'D' = 16/30 }
$tipoX = @{ 'C' = 'fade'; 'W' = 'smoothleft'; 'F' = 'fadewhite'; 'L' = 'fade'; 'D' = 'fade' }
$planos = @(
  @{ nome='abertura';        ini=0.00;  tipo='abertura'; tx=@(@('40','40 ANOS',0.56), @('C','de casamento',1.68)) },
  @{ nome='cadeiras-altar';  ini=2.80;  tipo='dec'; src=23.40; vel=0.55; entra='L'; mov='in';  soco=1; tx=@(,@('I','uma comemoração especial',3.28)) },
  @{ nome='salao';           ini=5.52;  tipo='dec'; src=6.00;  vel=0.60; entra='C'; mov='out'; soco=1 },
  @{ nome='lounge-flores';   ini=7.04;  tipo='dec'; src=69.00; vel=0.60; entra='C'; mov='in';  soco=1 },
  @{ nome='rosas';           ini=8.32;  tipo='dec'; src=51.00; vel=0.60; entra='C'; mov='out'; soco=1 },
  @{ nome='corredor-altar';  ini=9.68;  tipo='dec'; src=26.50; vel=0.55; entra='C'; mov='in';  soco=1; tx=@(,@('I','o lugar certo',9.75)) },
  @{ nome='papel-logo';      ini=11.20; tipo='papel1'; entra='F' },
  @{ nome='placa-muro';      ini=13.52; tipo='jul'; src=3.00;  entra='W'; mov='in' },
  @{ nome='portao';          ini=15.36; tipo='jul'; src=6.00;  entra='C'; mov='out'; soco=1 },
  @{ nome='papel-colagem';   ini=17.52; tipo='papel2'; entra='W' },
  @{ nome='patio';           ini=23.28; tipo='jul'; src=8.00;  entra='F'; mov='in' },
  @{ nome='casa-frente';     ini=25.20; tipo='jul'; src=15.00; entra='C'; mov='out'; soco=1 },
  @{ nome='piscina';         ini=27.28; tipo='jul'; src=10.30; entra='F'; mov='in' },
  @{ nome='piscina-infantil';ini=28.40; tipo='jul'; src=13.20; entra='C'; mov='out'; soco=1 },
  @{ nome='churrasco';       ini=29.12; tipo='jul'; src=25.00; entra='W'; mov='in' },
  @{ nome='redario';         ini=30.40; tipo='jul'; src=44.50; entra='W'; mov='out' },
  @{ nome='area-verde';      ini=31.92; tipo='jul'; src=39.00; entra='C'; mov='in';  soco=1; tx=@(,@('L','PERFEITA PRA APROVEITAR',32.48)) },
  @{ nome='casa';            ini=34.16; tipo='jul'; src=17.00; entra='W'; mov='out' },
  @{ nome='cozinha';         ini=37.04; tipo='jul'; src=56.00; entra='W'; mov='in';  tx=@(,@('L','COZINHA AMPLA',37.10)) },
  @{ nome='quarto';          ini=38.48; tipo='jul'; src=61.60; entra='C'; mov='out'; soco=1; tx=@(,@('L','DOIS QUARTOS',38.52)) },
  @{ nome='banheiro';        ini=39.28; tipo='jul'; src=65.00; entra='C'; mov='in';  soco=1; tx=@(,@('L0','E BANHEIRO',39.30)) },
  @{ nome='wc';              ini=40.00; tipo='jul'; src=30.30; entra='W'; mov='out' },
  @{ nome='papel-lazer';     ini=42.48; tipo='papel3'; entra='F' },
  @{ nome='voal-votos';      ini=44.72; tipo='dec'; src=20.40; vel=0.50; entra='L'; mov='in';  amp=0.06; tx=@(,@('I','renovar votos',45.36)) },
  @{ nome='salao-festas';    ini=47.28; tipo='jul'; src=66.20; entra='D'; mov='out'; amp=0.06; tx=@(,@('L','ANIVERSÁRIO',47.52)) },
  @{ nome='familia';         ini=48.24; tipo='jul'; src=35.20; entra='D'; mov='in';  amp=0.06; tx=@(,@('L','REUNIR A FAMÍLIA',48.40)) },
  @{ nome='lounge';          ini=51.20; tipo='dec'; src=66.10; vel=0.55; entra='D'; mov='out'; amp=0.06; tx=@(,@('I','um dia especial',51.76)) },
  @{ nome='samambaia';       ini=53.12; tipo='dec'; src=40.00; vel=0.55; entra='D'; mov='in';  amp=0.06 },
  @{ nome='voal-final';      ini=55.60; tipo='dec'; src=18.30; vel=0.55; entra='D'; mov='out'; amp=0.06; tx=@(,@('I','um espaço pra tudo isso',55.84)) },
  @{ nome='final';           ini=58.16; tipo='fim'; entra='L' }
)
$n = $planos.Count
for ($i = 0; $i -lt $n; $i++) { $planos[$i].ini = Q $planos[$i].ini }
$dur = @()
for ($i = 0; $i -lt $n; $i++) {
  $p = $planos[$i]
  $dIn  = if ($i -gt 0) { $trans[$p.entra] } else { 0 }
  $dOut = if ($i -lt $n-1) { $trans[$planos[$i+1].entra] } else { 0 }
  $fimP = if ($i -lt $n-1) { $planos[$i+1].ini } else { $total }
  $p.dIn = $dIn; $p.dOut = $dOut
  $p.len = ($fimP - $p.ini) + $dIn/2 + $dOut/2
  $p.c0 = $p.ini - $dIn/2
  $p.saiW = ($i -lt $n-1) -and ($planos[$i+1].entra -eq 'W')
  $dur += $p.len
}
function Textos($p) {
  $f = @()
  foreach ($t in $p.tx) {
    $a = [double]$t[2] - $p.c0
    $b = if ($t.Count -gt 3) { [double]$t[3] - $p.c0 } else { 999 }
    $f += Texto $t[0] $t[1] $a $b
  }
  if ($f.Count) { "," + ($f -join ',') } else { "" }
}
function Chicote($p) {
  $b = @()
  if ($p.entra -eq 'W') { $b += "avgblur=sizeX=42:sizeY=1:enable='lt(t,$(N ($p.dIn*0.8)))'" }
  if ($p.saiW) { $b += "avgblur=sizeX=42:sizeY=1:enable='gt(t,$(N ($p.len - $p.dOut*0.8)))'" }
  if ($b.Count) { "," + ($b -join ',') } else { "" }
}
function Mov($p) { $amp = if ($p.amp) { $p.amp } else { 0.08 }; if ($p.soco) { Zoom $p.mov $p.len ($p.dIn/2) $amp -Soco } else { Zoom $p.mov $p.len ($p.dIn/2) $amp } }

# ---------- cartões prontos ----------
if (-not $SoMontagem -and -not $SoAudio) {
  CartaoPNG (Join-Path $Fotos 'IMG_2669.JPG') 430 560 -0.05  (Join-Path $Trab 'c-a.png')
  CartaoPNG (Join-Path $Fotos 'IMG_2673.JPG') 430 560  0.045 (Join-Path $Trab 'c-b.png')
  CartaoPNG (Join-Path $Fotos 'IMG_2675.JPG') 430 560  0.035 (Join-Path $Trab 'c-c.png')
  CartaoPNG (Join-Path $Fotos 'IMG_2685.JPG') 430 560 -0.04  (Join-Path $Trab 'c-d.png')
  & $ff -hide_banner -loglevel error -y -i $Logo -filter_complex "[0:v]scale=400:400:flags=lanczos,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*clip((W/2-1-hypot(X-W/2+0.5,Y-H/2+0.5))/2,0,1)',pad=520:520:60:60:color=black@0,split[a][b];[b]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.35,gblur=sigma=16[s];[s][a]overlay=0:-10:format=auto,format=rgba" -frames:v 1 -update 1 (Join-Path $Trab 'logo-circ.png')
  $mp = Mascara 640 96 48
  & $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=$($verdeC):s=640x96,format=rgba" -i $mp -filter_complex "[1:v]format=gray[m];[0:v][m]alphamerge" -frames:v 1 -update 1 (Join-Path $Trab 'pilula.png')
  foreach ($sz in @(@(900,760),@(440,497))) {
    $mm = Mascara $sz[0] $sz[1]
    & $ff -hide_banner -loglevel error -y -i $mm -filter_complex "[0:v]format=gray,pad=$($sz[0]+160):$($sz[1]+160):80:80:color=black[m];color=c=black:s=$($sz[0]+160)x$($sz[1]+160),format=rgba[k];[k][m]alphamerge,colorchannelmixer=aa=0.42,gblur=sigma=18" -frames:v 1 -update 1 (Join-Path $Trab "sombra-$($sz[0]).png")
  }
}

# ---------- render dos planos ----------
for ($i = 0; $i -lt $n; $i++) {
  $p = $planos[$i]
  if ($SoMontagem -or $SoAudio -or ($So -and -not ($So -contains ($i+1)))) { continue }
  $len = $p.len; $frames = [int][math]::Ceiling($len * $fps)
  $dst = Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))
  $vg = "[1:v]format=gbrp[vg];[g][vg]blend=all_mode=multiply:all_opacity=0.32,format=gbrp"
  switch ($p.tipo) {
    'dec' {
      $ini = [double]$p.src - ($p.dIn/2) * $p.vel
      $vf = "[0:v]setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,$(Lento $p.vel)$(Chicote $p),$(Mov $p),$grade,$(Brilho 'u')[g];$vg,$fim$(Textos $p)"
      & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N ($len * $p.vel + 0.15)) -i $Bruto -loop 1 -i $vinheta -an -filter_complex $vf -frames:v $frames @enc $dst
    }
    'jul' {
      $ini = [double]$p.src - $p.dIn/2
      $vf = "[0:v]setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos$(Chicote $p),$(Mov $p),$grade,$(Brilho 'u')[g];$vg,$fim$(Textos $p)"
      & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N ($len + 0.15)) -i $Julho -loop 1 -i $vinheta -an -filter_complex $vf -frames:v $frames @enc $dst
    }
    'abertura' {
      # 7 lampejos de 0,2 s (velocidade real, flash e soco de zoom em cada um) + corredor com voal em câmera lenta
      $bits = @(69.2, 51.3, 40.3, 66.4, 24.0, 21.0, 27.0)
      $in = @(); $g = ""
      for ($k = 0; $k -lt $bits.Count; $k++) {
        $in += '-ss'; $in += (N $bits[$k]); $in += '-t'; $in += '0.4'; $in += '-i'; $in += $Bruto
        $g += "[$($k):v]setpts=PTS-STARTPTS,fps=30,scale=1080:1920:flags=lanczos,trim=end_frame=6,setpts=PTS-STARTPTS,$(Zoom 'in' 0.2 0 0.04 -Soco),format=gbrp,eq=brightness=0.30:enable='lt(t,0.04)',eq=brightness=0.15:enable='between(t,0.04,0.07)'[m$k];"
      }
      $kv = $bits.Count; $lenV = $len - 1.4
      $in += '-ss'; $in += '17.40'; $in += '-t'; $in += (N ($lenV * 0.5 + 0.15)); $in += '-i'; $in += $Bruto
      $g += "[$($kv):v]setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,$(Lento 0.5),trim=end_frame=$([int][math]::Ceiling($lenV*30)),setpts=PTS-STARTPTS,$(Zoom 'in' $lenV 0 0.10 -Soco),format=gbrp[mv];"
      $g += ((0..$kv | ForEach-Object { if ($_ -lt $kv) { "[m$_]" } else { "[mv]" } }) -join '') + "concat=n=$($kv+1):v=1:a=0,$grade,$(Brilho 'u')[g];"
      $in += '-loop'; $in += '1'; $in += '-i'; $in += $vinheta
      $g += "[$($kv+1):v]format=gbrp[vg];[g][vg]blend=all_mode=multiply:all_opacity=0.32,format=gbrp,$fim$(Textos $p)"
      & $ff -hide_banner -loglevel error -y @in -an -filter_complex $g -frames:v $frames @enc $dst
    }
    'papel1' {
      # logo pula na tela; nome no estilo das artes (dois verdes) e cidade em Century Gothic
      $L = Join-Path $Trab 'logo-circ.png'; $s = "(0.35+0.65*$(Pulo 0.05 0.55))"
      $g = "$(Papel $len)[bg];[1:v]format=gbrp[vg];[bg][vg]blend=all_mode=multiply:all_opacity=0.10,format=rgba[bg2];" +
           "[0:v]format=rgba,scale=w='520*$s':h='520*$s':eval=frame[lg];" +
           "[bg2][lg]overlay=x='(W-w)/2':y='640-h/2':eval=frame:format=auto,$fim," +
           (TP $fTit 150 $verdeC 'CHÁCARA' 940 0.30) + "," +
           (TP $fTit 78 $verdeE 'FLOR DE MANDACARU' 1110 0.45) + "," +
           (TP $fCorpo 44 $terra 'União dos Palmares · AL' 1250 0.80 20)
      & $ff -hide_banner -loglevel error -y -loop 1 -i $L -loop 1 -i $vinheta -an -filter_complex $g -frames:v $frames @enc $dst
    }
    'papel2' {
      # colagem: 4 fotos pulam na tela nas palavras da narração e flutuam devagar
      $c0 = $p.c0
      $cs = @( @{f='c-a.png'; a=17.52; cx=350; cy=600},
               @{f='c-b.png'; a=18.24; cx=760; cy=540},
               @{f='c-c.png'; a=19.20; cx=360; cy=1150},
               @{f='c-d.png'; a=19.76; cx=770; cy=1130} )
      $in = @(); $g = "$(Papel $len)[b0];"
      for ($k = 0; $k -lt 4; $k++) {
        $c = $cs[$k]; $a = $c.a - $c0; $s = "(0.35+0.65*$(Pulo $a 0.5))"
        $in += '-loop'; $in += '1'; $in += '-i'; $in += (Join-Path $Trab $c.f)
        $g += "[$($k):v]format=rgba,scale=w='590*$s':h='720*$s':eval=frame[k$k];"
        $g += "[b$k][k$k]overlay=x='$($c.cx)-w/2':y='$($c.cy)-h/2-10*max(0,t-$(N $a))':eval=frame:enable='gte(t,$(N $a))':format=auto[b$($k+1)];"
      }
      $g += "[b4]$fim," +
            (TP $fTit 120 $verdeE 'CELEBRAR' 1450 (17.60-$c0)) + "," +
            (TP $fTit 120 $verdeC 'HISTÓRIAS' 1570 (17.90-$c0)) + "," +
            (TP $fCorpo 46 $verdeE 'e criar lembranças que ficam pra toda a vida' 1715 (19.30-$c0) 20)
      & $ff -hide_banner -loglevel error -y @in -an -filter_complex $g -frames:v $frames @enc $dst
    }
    'papel3' {
      # área de lazer: 4 vídeos de julho em cartões que pulam na batida (recorte de cima, sem a legenda)
      $c0 = $p.c0; $m = Mascara 440 497; $sh = Join-Path $Trab 'sombra-440.png'
      $cs = @( @{s=10.6; a=42.75; cx=290; cy=700;  t='piscina'},
               @{s=22.0; a=43.22; cx=790; cy=700;  t='churrasco'},
               @{s=40.5; a=43.69; cx=290; cy=1280; t='área verde'},
               @{s=56.4; a=44.16; cx=790; cy=1280; t='casa completa'} )
      $in = @('-loop','1','-i',$m,'-loop','1','-i',$sh); $g = "$(Papel $len)[b0];[0:v]format=gray,split=4[m0][m1][m2][m3];[1:v]format=rgba,split=4[s0][s1][s2][s3];"
      $txt = @()
      for ($k = 0; $k -lt 4; $k++) {
        $c = $cs[$k]; $a = $c.a - $c0; $s = "(0.35+0.65*$(Pulo $a 0.45))"; $ix = $k + 2
        $in += '-ss'; $in += (N $c.s); $in += '-t'; $in += (N ($len + 0.2)); $in += '-i'; $in += $Julho
        $g += "[$($ix):v]setpts=PTS-STARTPTS,fps=30,crop=956:1080:62:40,scale=440:497:flags=lanczos,format=gbrp,$grade,format=rgba[v$k];[v$k][m$k]alphamerge,scale=w='440*$s':h='497*$s':eval=frame[cv$k];"
        $g += "[s$k]scale=w='600*$s':h='657*$s':eval=frame[ss$k];"
        $g += "[b$k][ss$k]overlay=x='$($c.cx)-w/2+6':y='$($c.cy)-h/2+14':eval=frame:enable='gte(t,$(N $a))':format=auto[bs$k];"
        $g += "[bs$k][cv$k]overlay=x='$($c.cx)-w/2':y='$($c.cy)-h/2':eval=frame:enable='gte(t,$(N $a))':format=auto[b$($k+1)];"
        $txt += "drawtext=fontfile='$fRed':textfile='$(Arq $c.t)':fontsize=46:fontcolor=white:$($sombra):x=$($c.cx-220+26):y=$($c.cy+248-74):$(Alfa ($a+0.30) 999 0.2)"
      }
      $g += "[b4]$fim," + (TP $fTit 96 $verdeE 'ÁREA DE' 200 0.10) + "," + (TP $fTit 140 $verdeC 'LAZER' 300 0.25) + "," + ($txt -join ',')
      & $ff -hide_banner -loglevel error -y @in -an -filter_complex $g -frames:v $frames @enc $dst
    }
    'fim' {
      # cartão final: vídeo do salão em cartão, logo pulando, contato no estilo da arte de localização
      $c0 = $p.c0; $m = Mascara 900 760; $sh = Join-Path $Trab 'sombra-900.png'; $L = Join-Path $Trab 'logo-circ.png'; $pl = Join-Path $Trab 'pilula.png'
      $vel = 0.55; $e0 = Ease 0.10 0.6
      $in = @('-ss','5.80','-t',(N ($len*$vel+0.2)),'-i',$Bruto,'-loop','1','-i',$m,'-loop','1','-i',$sh,'-loop','1','-i',$L,'-loop','1','-i',$pl)
      $aL = 0.9; $aP = 61.40 - $c0; $sL = "(0.3+0.7*$(Pulo $aL 0.5))"
      $g = "$(Papel $len)[b0];" +
           "[0:v]setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,crop=1080:912:0:560,scale=900:760:flags=lanczos,$(Lento $vel),scale=1800:1520:flags=bicubic,zoompan=z='1+0.10*on/$([int]($len*30))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=900x760:fps=30,$grade,format=rgba[v];[1:v]format=gray[m];[v][m]alphamerge[cv];" +
           "[b0][2:v]overlay=x=16:y='84-900*(1-$e0)':eval=frame:format=auto[b1];[b1][cv]overlay=x=90:y='150-900*(1-$e0)':eval=frame:format=auto[b2];" +
           "[3:v]format=rgba,scale=w='300*$sL':h='300*$sL':eval=frame[lg];" +
           "[b2][lg]overlay=x='(W-w)/2':y='905-h/2':eval=frame:enable='gte(t,$(N $aL))':format=auto[b3];" +
           "[b3][4:v]overlay=x=220:y='1330+30*pow(max(0,1-(t-$(N $aP))/0.4),2)':enable='gte(t,$(N $aP))':format=auto[b4];" +
           "[b4]$fim," +
           (TP $fTit 92 $verdeE 'ENTRE EM' 1075 (58.20-$c0)) + "," +
           (TP $fTit 128 $verdeC 'CONTATO' 1160 (58.45-$c0)) + "," +
           (TP $fCorpoB 44 $terra '@chacara.flordemandacaru' 1295 (59.60-$c0) 20) + "," +
           "drawtext=fontfile='$fRed':textfile='$(Arq '(82) 99637-6043')':fontsize=50:fontcolor=white:x=(w-tw)/2:y='1378-th/2+30*pow(max(0,1-(t-$(N $aP))/0.4),2)':$(Alfa $aP 999 0.15)," +
           (TP $fCorpoB 38 $verdeE 'UNIÃO DOS PALMARES · AL' 1462 (62.00-$c0) 20) + "," +
           (TP $fRed 92 $verdeC 'Aguardamos você!' 1590 (66.40-$c0)) + "," +
           "fade=t=out:st=$(N ($len-1.3)):d=1.3:color=$creme"
      & $ff -hide_banner -loglevel error -y @in -an -filter_complex $g -frames:v $frames @enc $dst
    }
  }
  if ($LASTEXITCODE -ne 0) { throw "falhou o plano $($i+1) $($p.nome)" }
  Write-Output ("plano {0:D2} {1,-17} tela {2}-{3}s  clipe {4}s  entra {5}" -f ($i+1), $p.nome, (N $p.ini), (N ($p.ini + $len - $p.dIn/2 - $p.dOut/2)), (N $len), $p.entra)
}

# ---------- áudio ----------
# mede o volume (LUFS integrado) depois de uma cadeia de filtros
function Saida2($a) { $ErrorActionPreference = 'Continue'; & $ff @a 2>&1 | ForEach-Object { "$_" } | Out-String }
function MedirI($in, $chain) {
  $o = Saida2 @('-hide_banner','-i',$in,'-af',"$chain,loudnorm=I=-16:TP=-1:LRA=11:print_format=json",'-f','null','-')
  $j = [regex]::Match($o, '\{[^{}]*"input_i"[^{}]*\}').Value | ConvertFrom-Json
  [double]::Parse($j.input_i, $inv)
}
$voz = Join-Path $Trab 'voz.wav'; $mus = Join-Path $Trab 'musica-longa.wav'; $mix = Join-Path $Trab 'mix.wav'
if (-not $SoMontagem -or $SoAudio) {
  # narração: tira o estalo dos picos (declip), corta grave de manuseio, limpa o "embolado", dá presença,
  # segura o "s", comprime de leve e limita; ganho fixo até -16 LUFS e limitador a -2 dB
  $cv = "aresample=48000,adeclip,highpass=f=90,equalizer=f=230:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1.2:g=2,deesser=i=0.35," +
        "acompressor=threshold=-26dB:ratio=3:attack=4:release=80:knee=6:makeup=4,alimiter=limit=0.5:attack=2:release=50:level=false"
  $gV = -16 - (MedirI $Narracao $cv)
  & $ff -hide_banner -loglevel error -y -i $Narracao -af "$cv,volume=$(N $gV)dB,alimiter=limit=0.79:attack=2:release=60:level=false" -ac 2 -ar 48000 -c:a pcm_f32le $voz
  # música: emenda no compasso, ganho fixo até -20 LUFS
  $A = 22.591; $Lp = 11.25
  $musTmp = Join-Path $Trab 'musica-emenda.wav'
  & $ff -hide_banner -loglevel error -y -i $Musica -filter_complex "[0:a]atrim=0:$(N ($A+0.01)),asetpts=N/SR/TB[a];[0:a]atrim=start=$(N ($A-$Lp-0.01)),asetpts=N/SR/TB[b];[a][b]acrossfade=d=0.02:c1=tri:c2=tri,aresample=48000" -c:a pcm_f32le $musTmp
  $gM = -20 - (MedirI $musTmp 'anull')
  & $ff -hide_banner -loglevel error -y -i $musTmp -af "volume=$(N $gM)dB" -c:a pcm_f32le $mus

  # efeitos sonoros (gerados aqui, sem banco de sons)
  $sfx = @{
    whoosh = "aevalsrc='(random(0)*2-1)*pow(sin(PI*pow(t/0.55,0.7)),2)*(1-0.6*t/0.55)|(random(1)*2-1)*pow(sin(PI*pow(t/0.55,0.7)),2)*(0.4+0.6*t/0.55)':s=48000:d=0.55,highpass=f=250,lowpass=f=5000,bandpass=f=1400:width_type=o:w=2.5,aphaser=type=t:speed=2"
    swoosh = "aevalsrc='(random(0)*2-1)*pow(sin(PI*pow(t/0.28,0.6)),2)|(random(1)*2-1)*pow(sin(PI*pow(t/0.28,0.6)),2)':s=48000:d=0.28,highpass=f=500,lowpass=f=7000,bandpass=f=2500:width_type=o:w=2"
    impacto= "aevalsrc='0.9*sin(2*PI*(42*t+30*(1-exp(-7*t))/7))*exp(-3.0*t)+0.35*(random(0)*2-1)*exp(-35*t)':s=48000:d=1.6,lowpass=f=2500,aecho=0.8:0.6:70|140:0.25|0.15,pan=stereo|c0=c0|c1=c0"
    pop    = "aevalsrc='0.8*sin(2*PI*(520*t+2600*t*t))*exp(-26*t)+0.2*sin(2*PI*1600*t)*exp(-90*t)':s=48000:d=0.18,highpass=f=200,pan=stereo|c0=c0|c1=c0"
  }
  # cada efeito sai com o pico em -3 dB, o volume de cada um fica na tabela abaixo
  foreach ($k in $sfx.Keys) {
    $raw = Join-Path $Trab "sfx-$k-cru.wav"
    & $ff -hide_banner -loglevel error -y -f lavfi -i $sfx[$k] -ac 2 -c:a pcm_f32le $raw
    $o = Saida2 @('-hide_banner','-i',$raw,'-af','volumedetect','-f','null','-')
    $pk = [double]::Parse([regex]::Match($o, 'max_volume: (-?[\d.]+)').Groups[1].Value, $inv)
    & $ff -hide_banner -loglevel error -y -i $raw -af "volume=$(N (-3 - $pk))dB" -c:a pcm_f32le (Join-Path $Trab "sfx-$k.wav")
  }
  & $ff -hide_banner -loglevel error -y -i (Join-Path $Trab 'sfx-whoosh.wav') -af areverse -c:a pcm_f32le (Join-Path $Trab 'sfx-sobe.wav')
  # onde cada efeito entra (tempo do vídeo) e volume (relativo ao pico de -3 dB)
  $ev = @()
  $ev += @{f='sobe'; t=2.80-0.55; v=0.30}; $ev += @{f='impacto'; t=2.80; v=0.55}
  foreach ($t in 5.52,7.04,8.32,9.68,15.36,25.20,28.40,31.92,38.48,39.28) { $ev += @{f='swoosh'; t=$t-0.12; v=0.20} }
  foreach ($t in 13.52,17.52,29.12,30.40,34.16,37.04,40.00) { $ev += @{f='whoosh'; t=$t-0.33; v=0.26} }
  foreach ($t in 11.20,23.28,27.28,42.48) { $ev += @{f='impacto'; t=$t; v=0.40} }
  $ev += @{f='impacto'; t=44.72; v=0.30}; $ev += @{f='impacto'; t=58.16; v=0.45}
  foreach ($t in 11.25,17.52,18.24,19.20,19.76,42.75,43.22,43.69,44.16,58.86,61.40) { $ev += @{f='pop'; t=$t; v=0.22} }
  $tipos = @('whoosh','swoosh','impacto','pop','sobe')
  $ins = @(); foreach ($k in $tipos) { $ins += '-i'; $ins += (Join-Path $Trab "sfx-$k.wav") }
  $g = ""; $rot = @()
  for ($k = 0; $k -lt $tipos.Count; $k++) {
    $us = @($ev | Where-Object { $_.f -eq $tipos[$k] })
    if ($us.Count -eq 0) { continue }
    $g += "[$($k):a]asplit=$($us.Count)" + ((0..($us.Count-1) | ForEach-Object { "[$($tipos[$k])$_]" }) -join '') + ";"
    for ($j = 0; $j -lt $us.Count; $j++) { $ms = [int]([math]::Max(0, $us[$j].t) * 1000); $g += "[$($tipos[$k])$j]adelay=$ms|$ms,volume=$(N $us[$j].v)[e$($tipos[$k])$j];"; $rot += "[e$($tipos[$k])$j]" }
  }
  $iV = $tipos.Count; $iM = $tipos.Count + 1
  $g += ($rot -join '') + "amix=inputs=$($rot.Count):normalize=0,apad,atrim=0:$(N $total)[fx];"
  # música: sobe um pouco onde não tem voz (começo e fim), abaixa suave quando a voz entra
  $g += "[$($iV):a]apad,atrim=0:$(N $total),asplit[vz][sc];" +
        "[$($iM):a]atrim=0:$(N $total),volume='1.0*(1+0.5*(min(max((0.6-t)/0.3,0),1)+min(max((t-68.3)/0.6,0),1)))':eval=frame[m0];" +
        "[m0][sc]sidechaincompress=threshold=0.04:ratio=3:attack=60:release=700:knee=4:makeup=1[md];" +
        "[md]afade=t=out:st=$(N ($total-1.6)):d=1.6[mf];" +
        "[vz][mf][fx]amix=inputs=3:normalize=0"
  $preMix = Join-Path $Trab 'mix-pre.wav'
  & $ff -hide_banner -loglevel error -y @ins -i $voz -i $mus -filter_complex $g -ar 48000 -c:a pcm_f32le $preMix
  if ($LASTEXITCODE -ne 0) { throw "falhou a mixagem" }
  $gF = -14 - (MedirI $preMix 'anull')
  & $ff -hide_banner -loglevel error -y -i $preMix -af "volume=$(N $gF)dB,alimiter=limit=0.84:attack=2:release=50:level=false" -ar 48000 -c:a pcm_s24le $mix
  Write-Output ("áudio: voz {0} dB, música {1} dB, final {2} dB, {3} efeitos" -f (N $gV), (N $gM), (N $gF), $ev.Count)
}
if ($SoAudio) { Write-Output "áudio pronto: $mix"; return }

# ---------- emenda ----------
$ins = @(); for ($i = 0; $i -lt $n; $i++) { $ins += '-i'; $ins += (Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))) }
$g = ""; $prev = "[0:v]"; $acc = $dur[0]; $luzes = @()
for ($i = 1; $i -lt $n; $i++) {
  $d = $trans[$planos[$i].entra]
  $g += "$prev[$($i):v]xfade=transition=$($tipoX[$planos[$i].entra]):duration=$(N $d):offset=$(N ($acc - $d))[x$i];"
  if ($planos[$i].entra -eq 'L') { $luzes += $planos[$i].ini }
  $prev = "[x$i]"; $acc = $acc + $dur[$i] - $d
}
$iF = $n; $iA = $n + 1
$g += "color=c=black:s=1080x1920:r=$($fps):d=$(N $total),format=gbrp[lz0];[$($iF):v]format=gbrp,split=$($luzes.Count)" + ((0..($luzes.Count-1) | ForEach-Object { "[f$_]" }) -join '') + ";"
for ($j = 0; $j -lt $luzes.Count; $j++) {
  $g += "[f$j]setpts=PTS-STARTPTS+$(N ($luzes[$j] - $feixeDur/2))/TB[fs$j];[lz$j][fs$j]overlay=eof_action=pass:format=gbrp,format=gbrp[lz$($j+1)];"
}
$g += "$($prev)format=gbrp[base];[base][lz$($luzes.Count)]blend=all_mode=screen:all_opacity=0.85,fade=t=in:st=0:d=0.25,trim=duration=$(N $total),scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
& $ff -hide_banner -loglevel error -y @ins -i $Feixe -i $mix -filter_complex $g -map "[v]" -map "$($iA):a" -c:v libx264 -preset slow -crf 17 -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t (N $total) -movflags +faststart $Saida
if ($LASTEXITCODE -ne 0) { throw "falhou a emenda" }
Write-Output "pronto: $Saida  ($(N $total) s, $n planos)"
