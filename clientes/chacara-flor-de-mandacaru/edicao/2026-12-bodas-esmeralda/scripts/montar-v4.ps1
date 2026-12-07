# v4 · vídeo com música · Chácara Flor de Mandacaru · Bodas de Esmeralda
# Talyta reprovou a v3 (06/12/2026): cor saturada demais, takes que tremem, edição sem fluidez,
# e pediu para NÃO estabilizar (a imagem fica ruim).
# O que muda:
#  - takes escolhidos pela medição de tremor do bruto inteiro (vidstabdetect só como análise):
#    só trechos firmes (tremor <= ~0,4); saíram card, samambaia de perto, corações, fachada, portão e altar de perto;
#  - imagem original, velocidade normal, sem estabilização, sem zoom, sem desfoque de transição;
#  - 12 planos longos cortados na batida (0,8875 s) com fusões curtas;
#  - cor cinematográfica contida, igual à das fotos (variante B), com brilho difuso leve e vinheta.
param(
  [Parameter(Mandatory)] [string]$Bruto,
  [Parameter(Mandatory)] [string]$Musica,
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Trab = "$env:TEMP\mandacaru-v4",
  [switch]$SoMontagem
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($x) { ([double]$x).ToString('0.####', $inv) }
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$fps = 30; $quadro = 1.0 / $fps
$batida = 0.8875; $inicio = 0.10; $total = 31.90

# batidas = duração em batidas (o último vai até o fim) · src = início no bruto
# entra = transição que entra no plano: F = fusão curta, C = corte seco
# z/ax/ay = enquadramento fixo mais fechado (sem movimento), para tirar canto de parede
$planos = @(
  @{ nome='corredor-voal';   batidas=2; src=17.35; entra='';  z=1.00; ax=0.5; ay=0.5 },  # T06 tremor 0,14-0,25
  @{ nome='corredor-voal-2'; batidas=2; src=20.40; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T07 0,15-0,32
  @{ nome='cadeiras-altar';  batidas=2; src=23.35; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T08 0,23-0,31
  @{ nome='salao-mesas';     batidas=7; src=5.80;  entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T03 0,20-0,36 (plano longo)
  @{ nome='flores-retrato';  batidas=3; src=45.85; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T16 0,04-0,14
  @{ nome='parede-samambaia';batidas=6; src=33.75; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T13 0,12-0,41 (desce até a samambaia)
  @{ nome='samambaia';       batidas=2; src=40.00; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T14 0,04-0,18
  @{ nome='rosas-mesa';      batidas=2; src=50.95; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T18 (parte firme) 0,25-0,37
  @{ nome='lembrancinhas';   batidas=2; src=53.85; entra='C'; z=1.00; ax=0.5; ay=0.5 },  # T19 0,25-0,40
  @{ nome='lounge';          batidas=2; src=66.10; entra='C'; z=1.10; ax=0.25; ay=0.5 }, # T25 0,07-0,24
  @{ nome='lounge-flores';   batidas=3; src=69.00; entra='F'; z=1.00; ax=0.5; ay=0.5 },  # T26 0,33-0,48
  @{ nome='corredor-altar';  batidas=0; src=26.33; entra='C'; z=1.00; ax=0.5; ay=0.5 }   # T09 0,11-0,14 (final)
)
$durTrans = @{ 'F' = 0.25; 'C' = $quadro }

# ---------- cor (mesma das fotos) ----------
$grade = "format=gbrp," +
  "curves=master='0/0.045 0.2/0.16 0.5/0.48 0.8/0.83 1/0.95'," +
  "eq=saturation=0.94,vibrance=intensity=0.15," +
  "colorbalance=rs=-0.05:gs=0.005:bs=0.05:rm=0.01:bm=-0.01:rh=0.04:gh=0.012:bh=-0.04," +
  "selectivecolor=reds='0.05 0 0 0':yellows='0.04 0 -0.04 0':greens='0.06 0 -0.03 0.03',format=gbrp"
$vinheta = Join-Path $Trab 'vinheta.png'
& $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=white:s=1080x1920,format=yuv444p,vignette=angle=PI/5,format=gbrp" -frames:v 1 -update 1 $vinheta

# ---------- linha do tempo ----------
$n = $planos.Count
$cortes = @(0); $t = $inicio
for ($i = 0; $i -lt $n - 1; $i++) { $t += $planos[$i].batidas * $batida; $cortes += $t }
$cortes += $total

$dur = @()
for ($i = 0; $i -lt $n; $i++) {
  $p = $planos[$i]
  $dIn  = if ($i -gt 0) { $durTrans[$p.entra] } else { 0 }
  $dOut = if ($i -lt $n-1) { $durTrans[$planos[$i+1].entra] } else { 0 }
  $len  = ($cortes[$i+1] - $cortes[$i]) + $dIn/2 + $dOut/2
  $dur += $len
  if ($SoMontagem) { continue }
  $ini = [double]$p.src - $dIn/2
  $frames = [int][math]::Ceiling($len * $fps)
  $fixo = if ($p.z -ne 1.0) { ",crop=w='trunc(iw/$(N $p.z)/2)*2':h='trunc(ih/$(N $p.z)/2)*2':x='(iw-ow)*$(N $p.ax)':y='(ih-oh)*$(N $p.ay)'" } else { "" }
  $vf = "[0:v]setpts=PTS-STARTPTS$fixo,scale=1080:1920:flags=lanczos,$grade,split[a][b];" +
        "[b]gblur=sigma=14[bl];[a][bl]blend=all_mode=softlight:all_opacity=0.22,format=gbrp[g];" +
        "[1:v]format=gbrp[vg];[g][vg]blend=all_mode=multiply:all_opacity=0.35,format=gbrp," +
        "noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
  $dst = Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))
  & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N ($len + 0.02)) -i $Bruto -loop 1 -i $vinheta -an -filter_complex $vf -frames:v $frames -c:v libx264 -preset medium -crf 12 -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 $dst
  Write-Output ("plano {0:D2} {1,-17} bruto {2}-{3}s  na tela {4}-{5}s" -f ($i+1), $p.nome, (N $ini), (N ($ini+$len)), (N $cortes[$i]), (N $cortes[$i+1]))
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
function Alfa($a, $b, $f = 0.6) { "alpha='if(lt(t,$a),0,if(lt(t,$a+$f),(t-$a)/$f,if(lt(t,$b-$f),1,if(lt(t,$b),($b-t)/$f,0))))'" }
function Sobe($y, $a) { "y='$y+18*pow(max(0,1-(t-$a)/1.0),2)'" }
$serif = 'C\:/Windows/Fonts/PER_____.TTF'
$sans  = 'C\:/Windows/Fonts/GIL_____.TTF'
$sombra = "shadowcolor=black@0.40:shadowx=0:shadowy=2"
$t1 = Texto 't1.txt' 'C H Á C A R A'
$t2 = Texto 't2.txt' 'Flor de Mandacaru'
$t3 = Texto 't3.txt' 'B O D A S   D E   E S M E R A L D A'
$t4 = Texto 't4.txt' '40 anos'
$t5 = Texto 't5.txt' 'Seu evento começa aqui'
$t6 = Texto 't6.txt' 'C H Á C A R A   F L O R   D E   M A N D A C A R U'
$a2 = $cortes[3] + 0.35; $b2 = $cortes[4] - 0.35          # sobre o salão
$a3 = $cortes[$n-1] + 0.25                                 # sobre o plano final
$txt = "drawtext=fontfile='$sans':textfile='$t1':fontsize=30:fontcolor=white:x=(w-tw)/2:$(Sobe 830 0.30):${sombra}:$(Alfa 0.30 3.40)," +
       "drawtext=fontfile='$serif':textfile='$t2':fontsize=128:fontcolor=white:x=(w-tw)/2:$(Sobe 880 0.45):${sombra}:$(Alfa 0.45 3.40)," +
       "drawtext=fontfile='$sans':textfile='$t3':fontsize=28:fontcolor=white:x=(w-tw)/2:$(Sobe 830 $(N $a2)):${sombra}:$(Alfa (N $a2) (N $b2))," +
       "drawtext=fontfile='$serif':textfile='$t4':fontsize=150:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N ($a2+0.15))):${sombra}:$(Alfa (N ($a2+0.15)) (N $b2))," +
       "drawtext=fontfile='$serif':textfile='$t5':fontsize=110:fontcolor=white:x=(w-tw)/2:$(Sobe 880 $(N $a3)):${sombra}:$(Alfa (N $a3) $total 0.6)," +
       "drawtext=fontfile='$sans':textfile='$t6':fontsize=26:fontcolor=white:x=(w-tw)/2:$(Sobe 1020 $(N ($a3+0.3))):${sombra}:$(Alfa (N ($a3+0.3)) $total 0.6)," +
       "fade=t=in:st=0:d=0.30,fade=t=out:st=$(N ($total-0.8)):d=0.8"
$g += "$($prev)$txt[v];[$n`:a]atrim=0:$(N $total),asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=$(N ($total-1.0)):d=1.0[a]"
$script = Join-Path $Trab 'grafo.txt'; [IO.File]::WriteAllText($script, $g, $utf8)
& $ff -hide_banner -loglevel error -y @ins -i $Musica -filter_complex_script $script -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t (N $total) $Saida
Write-Output "pronto: $Saida ($total s)"
