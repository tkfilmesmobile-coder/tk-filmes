# v6 · vídeo com música · Chácara Flor de Mandacaru · Bodas de Esmeralda
# Base: v5B (música do Download 6), a que a Talyta preferiu (06/12/2026). Ela pediu detalhes de edição
# como divisão de tela. O que entra:
#  - depois do drop, uma tela em 3 faixas verticais que sobem uma por batida (parede/flores/lembrancinhas)
#  - e uma tela dividida em 2 (lounge entra pela esquerda, samambaia pela direita)
#  - linhas finas verde-escuro entre os painéis.
# Mantido: só trechos firmes do bruto, sem estabilização, sem zoom, sem desfoque, sem efeito sonoro,
# cor no tom das fotos, cortes na batida.
param(
  [Parameter(Mandatory)] [string]$Bruto,
  [Parameter(Mandatory)] [string]$Musica,
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Trab = "$env:TEMP\mandacaru-v6",
  [switch]$SoMontagem
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($x) { ([double]$x).ToString('0.####', $inv) }
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$fps = 30; $quadro = 1.0 / $fps
$total = 27.90
$fundo = '0x0F1813'   # verde quase preto entre os painéis
$gap = 12

# batidas da música do Download (6): 0,79 s até o drop em 11,0 s, depois 0,7786 s
$bat = @(); for ($k = 0; $k -le 13; $k++) { $bat += 0.73 + $k * 0.79 }
for ($k = 14; $k -le 36; $k++) { $bat += 11.0 + ($k - 13) * 0.7786 }

# painel: src no bruto, bat = batida (relativa ao início da tela) em que entra,
# cx/cy = centro do recorte (fração do quadro), w = largura do recorte (fração do quadro)
$planos = @(
  @{ nome='corredor-voal';    ate=2;  src=17.40; entra='' },
  @{ nome='corredor-voal-2';  ate=4;  src=20.40; entra='C' },
  @{ nome='cadeiras-altar';   ate=6;  src=23.40; entra='C' },
  @{ nome='salao-mesas';      ate=13; src=5.80;  entra='F' },
  @{ nome='m-flores';         ate=14; src=45.85; entra='C' },
  @{ nome='m-samambaia';      ate=15; src=40.00; entra='C' },
  @{ nome='m-mesa-flores';    ate=16; src=33.80; entra='C' },
  @{ nome='m-lembrancinhas';  ate=17; src=53.90; entra='C' },
  @{ nome='m-lounge-flores';  ate=18; src=69.00; entra='C' },
  @{ nome='m-voal';           ate=19; src=22.00; entra='C' },
  @{ nome='tela-3';           ate=22; entra='C'; tipo='3'; paineis=@(
      @{ src=35.00; bat=0; cx=0.58; cy=0.5 },
      @{ src=46.80; bat=1; cx=0.68; cy=0.5 },
      @{ src=54.80; bat=2; cx=0.47; cy=0.5 } ) },
  @{ nome='tela-2';           ate=25; entra='C'; tipo='2'; paineis=@(
      @{ src=66.10; bat=0; cx=0.44; cy=0.62; w=0.88 },
      @{ src=40.95; bat=1; cx=0.50; cy=0.68; w=1.00 } ) },
  @{ nome='lounge-flores';    ate=27; src=69.90; entra='C' },
  @{ nome='parede-samambaia'; ate=29; src=37.45; entra='C' },
  @{ nome='rosas-mesa';       ate=32; src=50.88; entra='C' },
  @{ nome='corredor-altar';   ate=-1; src=26.40; entra='C' }
)
$tit = @{ salao=3; final=15 }
$durTrans = @{ 'F' = 0.25; 'C' = $quadro }

# ---------- cor (mesma das fotos) ----------
$grade = "format=gbrp," +
  "curves=master='0/0.045 0.2/0.16 0.5/0.48 0.8/0.83 1/0.95'," +
  "eq=saturation=0.94,vibrance=intensity=0.15," +
  "colorbalance=rs=-0.05:gs=0.005:bs=0.05:rm=0.01:bm=-0.01:rh=0.04:gh=0.012:bh=-0.04," +
  "selectivecolor=reds='0.05 0 0 0':yellows='0.04 0 -0.04 0':greens='0.06 0 -0.03 0.03',format=gbrp"
function Brilho($s) { "split[a$s][b$s];[b$s]gblur=sigma=14[bl$s];[a$s][bl$s]blend=all_mode=softlight:all_opacity=0.22,format=gbrp" }
$fim = "noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
$enc = @('-c:v','libx264','-preset','medium','-crf','12','-r',"$fps",'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709')
$vinheta = Join-Path $Trab 'vinheta.png'
& $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=white:s=1080x1920,format=yuv444p,vignette=angle=PI/5,format=gbrp" -frames:v 1 -update 1 $vinheta

# recorte de um painel a partir do quadro 1080x1920 tratado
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
  $dIn  = if ($i -gt 0) { $durTrans[$p.entra] } else { 0 }
  $dOut = if ($i -lt $n-1) { $durTrans[$planos[$i+1].entra] } else { 0 }
  $len  = ($cortes[$i+1] - $cortes[$i]) + $dIn/2 + $dOut/2
  $dur += $len
  if ($SoMontagem) { continue }
  $frames = [int][math]::Ceiling($len * $fps)
  $dst = Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))
  if (-not $p.tipo) {
    $ini = [double]$p.src - $dIn/2
    $fixo = if ($p.nome -eq 'lounge') { ",crop=w='trunc(iw/1.1/2)*2':h='trunc(ih/1.1/2)*2':x='(iw-ow)*0.25':y='(ih-oh)/2'" } else { "" }
    $vf = "[0:v]setpts=PTS-STARTPTS$fixo,scale=1080:1920:flags=lanczos,$grade,$(Brilho 'u')[g];" +
          "[1:v]format=gbrp[vg];[g][vg]blend=all_mode=multiply:all_opacity=0.35,format=gbrp,$fim"
    & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N ($len + 0.02)) -i $Bruto -loop 1 -i $vinheta -an -filter_complex $vf -frames:v $frames @enc $dst
    Write-Output ("plano {0:D2} {1,-17} bruto {2}-{3}s  tela {4}-{5}s" -f ($i+1), $p.nome, (N $ini), (N ($ini+$len)), (N $cortes[$i]), (N $cortes[$i+1]))
    continue
  }
  # ----- tela dividida -----
  $ini0 = $cortes[$i] - $dIn/2           # tempo de tela em que o clipe começa
  $ins = @(); $g = "color=c=$($fundo):s=1080x1920:r=$($fps):d=$(N $len),format=gbrp[base0];"
  $k = 0
  foreach ($pn in $p.paineis) {
    $off = if ($pn.bat -eq 0) { 0 } else { $bat[$planos[$i-1].ate + $pn.bat] - $ini0 }
    if ($p.tipo -eq '3') { $pw = [int]((1080 - 2*$gap) / 3); $ph = 1920 } else { $pw = 1080; $ph = [int]((1920 - $gap) / 2) }
    $plen = $len - $off
    $ins += '-ss'; $ins += (N $pn.src); $ins += '-t'; $ins += (N ($plen + 0.05)); $ins += '-i'; $ins += $Bruto
    $g += "[$($k):v]setpts=PTS-STARTPTS,scale=1080:1920:flags=lanczos,$grade,$(Brilho $k),$(Recorte $pn $pw $ph),setpts=PTS-STARTPTS+$(N $off)/TB[p$k];"
    # entrada animada: 0,28 s com desaceleração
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
$g = ""; $prev = "[0:v]"; $acc = $dur[0]
for ($i = 1; $i -lt $n; $i++) {
  $d = $durTrans[$planos[$i].entra]
  $g += "$prev[$($i):v]xfade=transition=fade:duration=$(N $d):offset=$(N ($acc - $d))[x$i];"
  $prev = "[x$i]"; $acc = $acc + $dur[$i] - $d
}

# ---------- títulos ----------
function Texto($nome, $txt) { $f = Join-Path $Trab $nome; [IO.File]::WriteAllText($f, $txt, $utf8); return $f.Replace('\','/').Replace(':','\:') }
function Alfa($a, $b, $f = 0.5) { "alpha='if(lt(t,$a),0,if(lt(t,$a+$f),(t-$a)/$f,if(lt(t,$b-$f),1,if(lt(t,$b),($b-t)/$f,0))))'" }
function Sobe($y, $a) { "y='$y+18*pow(max(0,1-(t-$a)/0.8),2)'" }
$serif = 'C\:/Windows/Fonts/PER_____.TTF'
$sans  = 'C\:/Windows/Fonts/GIL_____.TTF'
$sombra = "shadowcolor=black@0.40:shadowx=0:shadowy=2"
$t1 = Texto 't1.txt' 'C H Á C A R A'
$t2 = Texto 't2.txt' 'Flor de Mandacaru'
$t3 = Texto 't3.txt' 'B O D A S   D E   E S M E R A L D A'
$t4 = Texto 't4.txt' '40 anos'
$t5 = Texto 't5.txt' 'Seu evento começa aqui'
$t6 = Texto 't6.txt' 'C H Á C A R A   F L O R   D E   M A N D A C A R U'
$a1 = $bat[0]; $b1 = $cortes[3] - 0.1
$a2 = $cortes[$tit.salao] + 0.3; $b2 = $cortes[$tit.salao + 1] - 0.3
$a3 = $cortes[$tit.final] + 0.2
$txt = "drawtext=fontfile='$sans':textfile='$t1':fontsize=30:fontcolor=white:x=(w-tw)/2:$(Sobe 830 $(N $a1)):${sombra}:$(Alfa (N $a1) (N $b1) 0.35)," +
       "drawtext=fontfile='$serif':textfile='$t2':fontsize=128:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N $a1)):${sombra}:$(Alfa (N $a1) (N $b1) 0.35)," +
       "drawtext=fontfile='$sans':textfile='$t3':fontsize=28:fontcolor=white:x=(w-tw)/2:$(Sobe 830 $(N $a2)):${sombra}:$(Alfa (N $a2) (N $b2))," +
       "drawtext=fontfile='$serif':textfile='$t4':fontsize=150:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N ($a2+0.15))):${sombra}:$(Alfa (N ($a2+0.15)) (N $b2))," +
       "drawtext=fontfile='$serif':textfile='$t5':fontsize=110:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N $a3)):${sombra}:$(Alfa (N $a3) $total 0.5)," +
       "drawtext=fontfile='$sans':textfile='$t6':fontsize=26:fontcolor=white:x=(w-tw)/2:$(Sobe 1020 $(N ($a3+0.3))):${sombra}:$(Alfa (N ($a3+0.3)) $total 0.5)," +
       "fade=t=in:st=0:d=0.25,fade=t=out:st=$(N ($total-0.7)):d=0.7"
$g += "$($prev)$txt[v];[$n`:a]atrim=0:$(N $total),asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.03,afade=t=out:st=$(N ($total-0.9)):d=0.9[a]"
$script = Join-Path $Trab 'grafo.txt'; [IO.File]::WriteAllText($script, $g, $utf8)
& $ff -hide_banner -loglevel error -y @ins -i $Musica -filter_complex_script $script -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t (N $total) $Saida
Write-Output "pronto: $Saida ($total s)"
