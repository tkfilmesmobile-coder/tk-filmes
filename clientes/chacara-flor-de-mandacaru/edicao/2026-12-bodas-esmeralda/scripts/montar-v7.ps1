# v7 · vídeo com música · Chácara Flor de Mandacaru · Bodas de Esmeralda
# Talyta (06/12/2026), sobre a v6: câmera lenta suave em todas as imagens, transições com feixe de luz,
# blur e fade, e o vídeo pode ficar mais longo.
#  - câmera lenta: interpolação de movimento (minterpolate mci) a 0,45-0,6x; a mistura de quadros deixava fantasma
#  - transições: L = fusão + feixe de luz quente; B = fusão com desfoque; F = fusão; C = corte seco na batida
#  - música do Download (6) estendida: [0-23,458] + [11,0-fim] (4 compassos repetidos = segundo drop), ~40 s
#  - mantido: só trechos firmes, sem estabilização, cor das fotos, telas divididas, sem efeito sonoro
param(
  [Parameter(Mandatory)] [string]$Bruto,
  [Parameter(Mandatory)] [string]$Musica,     # musica6-longa.wav
  [Parameter(Mandatory)] [string]$Feixe,      # feixe.mp4 (1,2 s, luz quente sobre preto)
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Trab = "$env:TEMP\mandacaru-v7",
  [switch]$SoMontagem
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($x) { ([double]$x).ToString('0.####', $inv) }
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$fps = 30; $quadro = 1.0 / $fps
$total = 40.30
$fundo = '0x0F1813'; $gap = 12
$feixeDur = 1.2

# batidas: 0,79 s até 11,0 s; depois 0,7786 s (segue igual depois da emenda, que tem 16 batidas exatas)
$bat = @(); for ($k = 0; $k -le 13; $k++) { $bat += 0.73 + $k * 0.79 }
for ($k = 14; $k -le 52; $k++) { $bat += 11.0 + ($k - 13) * 0.7786 }

$trans = @{ 'C' = $quadro; 'F' = 0.40; 'B' = 0.40; 'L' = 0.40; 'F6' = 0.60 }
# vel = velocidade (0,6 = 60%) · src = início no bruto · ate = batida final (-1 = fim)
$planos = @(
  @{ nome='corredor-voal';    ate=3;  src=17.40; vel=0.60; entra='' },
  @{ nome='cadeiras-altar';   ate=6;  src=23.40; vel=0.60; entra='B' },
  @{ nome='salao-mesas';      ate=13; src=5.80;  vel=0.60; entra='L' },
  # drop 1: um plano por batida
  @{ nome='m-flores';         ate=14; src=45.85; vel=0.60; entra='C' },
  @{ nome='m-samambaia';      ate=15; src=40.00; vel=0.60; entra='C' },
  @{ nome='m-rosas';          ate=16; src=51.00; vel=0.60; entra='C' },
  @{ nome='m-mesa-flores';    ate=17; src=33.80; vel=0.60; entra='C' },
  @{ nome='m-lembrancinhas';  ate=18; src=53.90; vel=0.60; entra='C' },
  @{ nome='m-lounge-flores';  ate=19; src=69.00; vel=0.60; entra='C' },
  @{ nome='m-voal';           ate=20; src=20.40; vel=0.60; entra='C' },
  @{ nome='m-salao';          ate=21; src=12.00; vel=0.60; entra='C' },
  @{ nome='tela-3';           ate=24; entra='C'; tipo='3'; paineis=@(
      @{ src=35.00; vel=0.60; bat=0; cx=0.58; cy=0.5 },
      @{ src=46.80; vel=0.60; bat=1; cx=0.68; cy=0.5 },
      @{ src=54.80; vel=0.60; bat=2; cx=0.47; cy=0.5 } ) },
  @{ nome='tela-2';           ate=27; entra='C'; tipo='2'; paineis=@(
      @{ src=66.10; vel=0.60; bat=0; cx=0.44; cy=0.62; w=0.88 },
      @{ src=40.95; vel=0.60; bat=1; cx=0.50; cy=0.68; w=1.00 } ) },
  @{ nome='parede-samambaia'; ate=29; src=37.45; vel=0.50; entra='B' },
  # drop 2: duas batidas por plano, mais fluido
  @{ nome='lounge';           ate=31; src=67.60; vel=0.60; entra='L' },
  @{ nome='voal-2';           ate=33; src=21.00; vel=0.60; entra='B' },
  @{ nome='rosas-mesa';       ate=35; src=51.60; vel=0.60; entra='F' },
  @{ nome='lounge-flores';    ate=37; src=69.60; vel=0.60; entra='B' },
  @{ nome='flores-retrato';   ate=39; src=47.70; vel=0.55; entra='F' },
  @{ nome='samambaia-perto';  ate=41; src=38.50; vel=0.45; entra='B' },
  @{ nome='salao-volta';      ate=45; src=9.20;  vel=0.50; entra='L' },
  @{ nome='corredor-altar';   ate=-1; src=26.50; vel=0.55; entra='F6' }
)
$tit = @{ salao=2; final=($planos.Count - 1) }

# ---------- cor (mesma das fotos) ----------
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
& $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=white:s=1080x1920,format=yuv444p,vignette=angle=PI/5,format=gbrp" -frames:v 1 -update 1 $vinheta

# desfoque em degraus na entrada/saída de uma fusão B (t = tempo do clipe)
function DesfoqueB($ini, $fim) {
  $f = @()
  if ($ini -gt 0) { $f += "gblur=sigma=4:enable='lt(t,$(N $ini))'"; $f += "gblur=sigma=6:enable='lt(t,$(N ($ini*0.66)))'"; $f += "gblur=sigma=9:enable='lt(t,$(N ($ini*0.33)))'" }
  if ($fim -gt 0) { $f += "gblur=sigma=4:enable='gt(t,$(N $fim))'" }
  return $f
}

function Recorte($pn, $pw, $ph) {
  $w = if ($pn.w) { [double]$pn.w * 1080 } else { [double]$pw }
  $h = $w * $ph / $pw
  if ($h -gt 1920) { $h = 1920; $w = $h * $pw / $ph }
  $w = [math]::Floor($w / 2) * 2; $h = [math]::Floor($h / 2) * 2
  $x = [math]::Min([math]::Max(0, [double]$pn.cx * 1080 - $w / 2), 1080 - $w)
  $y = [math]::Min([math]::Max(0, [double]$pn.cy * 1920 - $h / 2), 1920 - $h)
  "crop=$($w):$($h):$([int]$x):$([int]$y),scale=$($pw):$($ph):flags=lanczos"
}

# ---------- linha do tempo ----------
$n = $planos.Count
$cortes = @(0); foreach ($p in $planos[0..($n-2)]) { $cortes += $bat[$p.ate] }; $cortes += $total
$dur = @()
for ($i = 0; $i -lt $n; $i++) {
  $p = $planos[$i]
  $jIn  = if ($i -gt 0) { $p.entra } else { '' }
  $jOut = if ($i -lt $n-1) { $planos[$i+1].entra } else { '' }
  $dIn  = if ($jIn)  { $trans[$jIn] }  else { 0 }
  $dOut = if ($jOut) { $trans[$jOut] } else { 0 }
  $len  = ($cortes[$i+1] - $cortes[$i]) + $dIn/2 + $dOut/2
  $dur += $len
  if ($SoMontagem) { continue }
  $frames = [int][math]::Ceiling($len * $fps)
  $dst = Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))
  if (-not $p.tipo) {
    $ini = [double]$p.src - ($dIn/2) * $p.vel
    $raw = $len * $p.vel + 0.12
    $fixo = if ($p.nome -eq 'lounge') { ",crop=w='trunc(iw/1.1/2)*2':h='trunc(ih/1.1/2)*2':x='(iw-ow)*0.25':y='(ih-oh)/2'" } else { "" }
    $bl = @(); if ($jIn -eq 'B') { $bl += DesfoqueB $dIn 0 }; if ($jOut -eq 'B') { $bl += "gblur=sigma=4:enable='gt(t,$(N ($len-$dOut)))'"; $bl += "gblur=sigma=6:enable='gt(t,$(N ($len-$dOut*0.66)))'"; $bl += "gblur=sigma=9:enable='gt(t,$(N ($len-$dOut*0.33)))'" }
    $blTxt = if ($bl.Count) { "," + ($bl -join ',') } else { "" }
    $vf = "[0:v]setpts=PTS-STARTPTS$fixo,scale=1080:1920:flags=lanczos,$(Lento $p.vel)$blTxt,$grade,$(Brilho 'u')[g];" +
          "[1:v]format=gbrp[vg];[g][vg]blend=all_mode=multiply:all_opacity=0.35,format=gbrp,$fim"
    & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N $raw) -i $Bruto -loop 1 -i $vinheta -an -filter_complex $vf -frames:v $frames @enc $dst
    Write-Output ("plano {0:D2} {1,-17} bruto {2}-{3}s vel {4}  tela {5}-{6}s  entra {7}" -f ($i+1), $p.nome, (N $ini), (N ($ini+$len*$p.vel)), (N $p.vel), (N $cortes[$i]), (N $cortes[$i+1]), $jIn)
    continue
  }
  # ----- tela dividida -----
  $ini0 = $cortes[$i] - $dIn/2
  $ins = @(); $g = "color=c=$($fundo):s=1080x1920:r=$($fps):d=$(N $len),format=gbrp[base0];"
  $k = 0
  foreach ($pn in $p.paineis) {
    $off = if ($pn.bat -eq 0) { 0 } else { $bat[$planos[$i-1].ate + $pn.bat] - $ini0 }
    if ($p.tipo -eq '3') { $pw = [int]((1080 - 2*$gap) / 3); $ph = 1920 } else { $pw = 1080; $ph = [int]((1920 - $gap) / 2) }
    $plen = $len - $off
    $ins += '-ss'; $ins += (N $pn.src); $ins += '-t'; $ins += (N ($plen * $pn.vel + 0.12)); $ins += '-i'; $ins += $Bruto
    $g += "[$($k):v]setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,$(Lento $pn.vel),$grade,$(Brilho $k),$(Recorte $pn $pw $ph),setpts=PTS-STARTPTS+$(N $off)/TB[p$k];"
    $e = "(1-pow(1-min(max((t-$(N $off))/0.28,0),1),3))"
    if ($p.tipo -eq '3') { $x = "$($k * ($pw + $gap))"; $y = "1920*(1-$e)" }
    elseif ($k -eq 0)    { $x = "-1080*(1-$e)"; $y = "0" }
    else                 { $x = "1080*(1-$e)";  $y = "$($ph + $gap)" }
    $g += "[base$k][p$k]overlay=x='$x':y='$y':eval=frame:eof_action=repeat:format=gbrp,format=gbrp[base$($k+1)];"
    Write-Output ("plano {0:D2} {1} painel {2}  bruto {3}s  entra em +{4}s" -f ($i+1), $p.nome, ($k+1), (N $pn.src), (N $off))
    $k++
  }
  $g += "[base$k]$fim[v]"
  & $ff -hide_banner -loglevel error -y @ins -an -filter_complex $g -map "[v]" -frames:v $frames @enc $dst
}

# ---------- emenda ----------
$ins = @(); for ($i = 0; $i -lt $n; $i++) { $ins += '-i'; $ins += (Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))) }
$g = ""; $prev = "[0:v]"; $acc = $dur[0]; $luzes = @()
for ($i = 1; $i -lt $n; $i++) {
  $d = $trans[$planos[$i].entra]
  $g += "$prev[$($i):v]xfade=transition=fade:duration=$(N $d):offset=$(N ($acc - $d))[x$i];"
  if ($planos[$i].entra -eq 'L') { $luzes += $cortes[$i] }
  $prev = "[x$i]"; $acc = $acc + $dur[$i] - $d
}
# feixes de luz centrados nos cortes L
$iFeixe = $n; $iMus = $n + 1
$g += "color=c=black:s=1080x1920:r=$($fps):d=$(N $total),format=gbrp[lz0];[$($iFeixe):v]format=gbrp,split=$($luzes.Count)" + (($luzes | ForEach-Object -Begin { $j = 0 } -Process { "[f$j]"; $j++ }) -join '') + ";"
for ($j = 0; $j -lt $luzes.Count; $j++) {
  $g += "[f$j]setpts=PTS-STARTPTS+$(N ($luzes[$j] - $feixeDur/2))/TB[fs$j];[lz$j][fs$j]overlay=eof_action=pass:format=gbrp,format=gbrp[lz$($j+1)];"
}
$g += "$($prev)format=gbrp[mv];[mv][lz$($luzes.Count)]blend=all_mode=screen:all_opacity=0.85,format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[vl];"
$prev = "[vl]"

# ---------- títulos ----------
function Texto($nome, $txt) { $f = Join-Path $Trab $nome; [IO.File]::WriteAllText($f, $txt, $utf8); return $f.Replace('\','/').Replace(':','\:') }
function Alfa($a, $b, $f = 0.5) { "alpha='if(lt(t,$a),0,if(lt(t,$a+$f),(t-$a)/$f,if(lt(t,$b-$f),1,if(lt(t,$b),($b-t)/$f,0))))'" }
function Sobe($y, $a) { "y='$y+18*pow(max(0,1-(t-$a)/0.9),2)'" }
$serif = 'C\:/Windows/Fonts/PER_____.TTF'
$sans  = 'C\:/Windows/Fonts/GIL_____.TTF'
$sombra = "shadowcolor=black@0.40:shadowx=0:shadowy=2"
$t1 = Texto 't1.txt' 'C H Á C A R A'
$t2 = Texto 't2.txt' 'Flor de Mandacaru'
$t3 = Texto 't3.txt' 'B O D A S   D E   E S M E R A L D A'
$t4 = Texto 't4.txt' '40 anos'
$t5 = Texto 't5.txt' 'Seu evento começa aqui'
$t6 = Texto 't6.txt' 'C H Á C A R A   F L O R   D E   M A N D A C A R U'
$a1 = $bat[0]; $b1 = $cortes[1] - 0.15
$a2 = $cortes[$tit.salao] + 0.5; $b2 = $cortes[$tit.salao + 1] - 0.3
$a3 = $cortes[$tit.final] + 0.4
$txt = "drawtext=fontfile='$sans':textfile='$t1':fontsize=30:fontcolor=white:x=(w-tw)/2:$(Sobe 830 $(N $a1)):${sombra}:$(Alfa (N $a1) (N $b1) 0.5)," +
       "drawtext=fontfile='$serif':textfile='$t2':fontsize=128:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N ($a1+0.1))):${sombra}:$(Alfa (N ($a1+0.1)) (N $b1) 0.5)," +
       "drawtext=fontfile='$sans':textfile='$t3':fontsize=28:fontcolor=white:x=(w-tw)/2:$(Sobe 830 $(N $a2)):${sombra}:$(Alfa (N $a2) (N $b2) 0.6)," +
       "drawtext=fontfile='$serif':textfile='$t4':fontsize=150:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N ($a2+0.2))):${sombra}:$(Alfa (N ($a2+0.2)) (N $b2) 0.6)," +
       "drawtext=fontfile='$serif':textfile='$t5':fontsize=110:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N $a3)):${sombra}:$(Alfa (N $a3) (N ($total-0.2)) 0.7)," +
       "drawtext=fontfile='$sans':textfile='$t6':fontsize=26:fontcolor=white:x=(w-tw)/2:$(Sobe 1020 $(N ($a3+0.4))):${sombra}:$(Alfa (N ($a3+0.4)) (N ($total-0.2)) 0.7)," +
       "fade=t=in:st=0:d=0.6,fade=t=out:st=$(N ($total-1.2)):d=1.2"
$g += "$($prev)$txt[v];[$($iMus):a]atrim=0:$(N $total),asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=$(N ($total-1.5)):d=1.5[a]"
$script = Join-Path $Trab 'grafo.txt'; [IO.File]::WriteAllText($script, $g, $utf8)
& $ff -hide_banner -loglevel error -y @ins -i $Feixe -i $Musica -filter_complex_script $script -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t (N $total) $Saida
Write-Output "pronto: $Saida ($total s) · feixes em: $(($luzes | ForEach-Object { N $_ }) -join ', ')"
