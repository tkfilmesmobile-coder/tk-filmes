# v3 · vídeo com música · Chácara Flor de Mandacaru · Bodas de Esmeralda
# Talyta reprovou a v2 (06/12/2026): cor sem cara de cinema, cortes amadores com erros, fonte feia.
# O que muda:
#  - o bruto IMG_2668.MOV é uma emenda de 26 tomadas (cortes secos em 2.90, 5.61, 12.71, 14.51, 17.14 ...):
#    cada plano agora sai só de dentro de uma tomada, com folga, nunca pegando quadro da vizinha;
#  - todo plano é estabilizado (vidstab, 2 passadas);
#  - transições pelo movimento da câmera: "Z" = zoom de passagem (tomadas que andam pra frente),
#    "W" = deslize lateral com desfoque, "C" = corte seco no tempo da música;
#  - cor cinematográfica saturada, toda em RGB e convertida no fim com matriz explícita
#    (vinheta aplicada em gbrp escurecia só o verde e deixava tudo roxo);
#  - fonte: Perpetua (título) + Gill Sans em maiúsculas espaçadas (apoio). TTF do Windows: o ffmpeg do Edvid não lê woff2.
param(
  [Parameter(Mandatory)] [string]$Bruto,
  [Parameter(Mandatory)] [string]$Musica,
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Trab = "$env:TEMP\mandacaru-v3",
  [switch]$SoMontagem   # pula o render dos planos (reaproveita os que existem)
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($x) { ([double]$x).ToString('0.####', $inv) }
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$fps = 30; $quadro = 1.0 / $fps

# ---------- linha do tempo (compasso da música = 3,55 s a partir de 0,10) ----------
$cortes = @(0, 1.87, 3.65, 5.42, 7.20, 8.97, 10.75, 14.30, 16.07, 17.85, 19.62, 20.54, 21.40, 23.17, 24.95, 26.72, 28.50, 31.90)
# transição que ENTRA em cada plano (índice 1..n-1): Z, W ou C
$juncoes = @{ 1='C'; 2='Z'; 3='C'; 4='Z'; 5='C'; 6='W'; 7='C'; 8='C'; 9='Z'; 10='C'; 11='C'; 12='W'; 13='C'; 14='Z'; 15='C'; 16='Z' }
# src = início no bruto (s) · vel = velocidade · z = zoom fixo extra · ax/ay = âncora do zoom fixo
$planos = @(
  @{ nome='fachada';         src=0.40;  vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T01 0.00-2.90
  @{ nome='portao-ceu';      src=3.10;  vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T02 2.90-5.61
  @{ nome='corredor-voal';   src=17.40; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T06 17.14-20.15
  @{ nome='corredor-voal-2'; src=20.35; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T07 20.15-23.15
  @{ nome='cadeiras-altar';  src=23.35; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T08 23.15-25.82
  @{ nome='altar';           src=29.16; vel=0.93;  z=1.06; ax=0.5; ay=0.6 },  # T10 29.12-31.02
  @{ nome='salao-mesas';     src=5.80;  vel=1.25; z=1.00; ax=0.5; ay=0.5 },  # T03 5.61-12.71
  @{ nome='card-esmeralda';  src=14.65; vel=1.0;  z=1.04; ax=0.5; ay=0.55 }, # T05 14.51-17.14
  @{ nome='flores-retrato';  src=45.80; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T16 45.66-48.76
  @{ nome='parede-verde';    src=33.70; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T13 33.52-39.39
  @{ nome='rosas-espelho';   src=49.30; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T18 49.06-53.39
  @{ nome='samambaia-close'; src=42.95; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T15 42.79-45.66
  @{ nome='coracoes';        src=57.30; vel=1.0;  z=1.04; ax=0.5; ay=0.5 },  # T21 57.10-60.20
  @{ nome='parede-samambaia';src=37.35; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T13 (fim, desce pra samambaia)
  @{ nome='lounge';          src=66.00; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T25 65.87-68.77
  @{ nome='lounge-flores';   src=68.90; vel=1.0;  z=1.00; ax=0.5; ay=0.5 },  # T26 68.77-71.90
  @{ nome='altar-final';     src=25.95; vel=0.9;  z=1.00; ax=0.5; ay=0.5 }   # T09 25.82-29.12
)
$durTrans = @{ 'C' = $quadro; 'Z' = $quadro; 'W' = 0.24 }

# ---------- cor ----------
$grade = "format=gbrp," +
  "curves=master='0/0.025 0.15/0.115 0.5/0.475 0.85/0.865 1/0.955'," +
  "eq=saturation=1.12,vibrance=intensity=0.30," +
  "colorbalance=rs=-0.05:gs=0.01:bs=0.045:rm=0.012:bm=-0.01:rh=0.035:gh=0.010:bh=-0.035," +
  "selectivecolor=reds='0.10 0 0 0':yellows='0.06 0 -0.04 0':greens='0.12 0 -0.06 0.04',format=gbrp"
$vinheta = Join-Path $Trab 'vinheta.png'
& $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=white:s=1080x1920,format=yuv444p,vignette=angle=PI/5,format=gbrp" -frames:v 1 -update 1 $vinheta

# ---------- planos ----------
$n = $planos.Count
if ($cortes.Count -ne $n + 1) { throw "cortes ($($cortes.Count)) e planos ($n) não batem" }
$dur = @()
Push-Location $Trab
try {
for ($i = 0; $i -lt $n; $i++) {
  $p = $planos[$i]
  $jIn  = if ($i -gt 0) { $juncoes[$i] } else { '' }
  $jOut = if ($i -lt $n-1) { $juncoes[$i+1] } else { '' }
  $dIn  = if ($jIn)  { $durTrans[$jIn] }  else { 0 }
  $dOut = if ($jOut) { $durTrans[$jOut] } else { 0 }
  $len  = ($cortes[$i+1] - $cortes[$i]) + $dIn/2 + $dOut/2
  $dur += $len
  if ($SoMontagem) { continue }
  $frames = [int][math]::Ceiling($len * $fps)
  $ini = [double]$p.src - ($dIn/2) * $p.vel
  $tSrc = $len * $p.vel + 0.04   # sem folga grande: não pode entrar na tomada vizinha
  $nome = "{0:D2}" -f ($i+1)
  # 1) recorte + velocidade, em 1080x1920
  $vel = ""
  if ($p.vel -gt 1.0) { $vel = ",setpts=(PTS-STARTPTS)/$(N $p.vel),fps=$fps" }
  elseif ($p.vel -lt 1.0) { $vel = ",setpts=(PTS-STARTPTS)/$(N $p.vel),minterpolate=fps=$($fps):mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1" }
  & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N $tSrc) -i $Bruto -an -vf "scale=1080:1920:flags=lanczos$vel" -c:v libx264 -preset fast -crf 10 "$nome-a.mp4"
  # 2) estabilização
  & $ff -hide_banner -loglevel error -y -i "$nome-a.mp4" -vf "vidstabdetect=shakiness=6:accuracy=12:result=$nome.trf" -f null -
  # 3) estabiliza + transições de zoom/desfoque + cor
  $zi = if ($jIn -eq 'Z') { "if(lt(on,9),0.32*pow(1-on/9,2),0)" } else { "0" }
  $zo = if ($jOut -eq 'Z') { "if(gt(on,$($frames-7)),0.42*pow((on-$($frames-7))/7,2),0)" } else { "0" }
  $blur = @()
  if ($jIn -eq 'Z')  { $blur += "gblur=sigma=10:enable='lt(t,0.20)',gblur=sigma=10:enable='lt(t,0.10)'" }
  if ($jOut -eq 'Z') { $blur += "gblur=sigma=10:enable='gt(t,$(N ($len-0.20)))',gblur=sigma=10:enable='gt(t,$(N ($len-0.10)))'" }
  if ($jIn -eq 'W')  { $blur += "dblur=angle=0:radius=40:enable='lt(t,$(N ($dIn+0.06)))'" }
  if ($jOut -eq 'W') { $blur += "dblur=angle=0:radius=40:enable='gt(t,$(N ($len-$dOut-0.06)))'" }
  $blurTxt = if ($blur.Count) { "," + ($blur -join ',') } else { "" }
  $fixo = if ($p.z -ne 1.0) { ",scale=w='trunc(1080*$(N $p.z)/2)*2':h='trunc(1920*$(N $p.z)/2)*2',crop=1080:1920:'(in_w-1080)*$(N $p.ax)':'(in_h-1920)*$(N $p.ay)'" } else { "" }
  $vf = "[0:v]vidstabtransform=input=$nome.trf:smoothing=22:optzoom=1:interpol=bicubic$fixo," +
        "scale=2160:3840:flags=lanczos," +
        "zoompan=z='1+$zi+$zo':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=$fps" +
        "$blurTxt,$grade,split[x][y];[y]curves=all='0/0 0.72/0 1/1',gblur=sigma=32[h];" +
        "[x][h]blend=all_mode=screen:all_opacity=0.26,format=gbrp[bl];[1:v]format=gbrp[vg];" +
        "[bl][vg]blend=all_mode=multiply:all_opacity=0.50,format=gbrp,noise=alls=3:allf=t," +
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
  & $ff -hide_banner -loglevel error -y -i "$nome-a.mp4" -loop 1 -i $vinheta -filter_complex $vf -frames:v $frames -c:v libx264 -preset medium -crf 12 -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 "$nome.mp4"
  Write-Output ("plano {0} {1,-17} origem {2,6}s vel {3}  {4}s  entra {5} sai {6}" -f $nome, $p.nome, (N $ini), (N $p.vel), (N $len), $jIn, $jOut)
}
} finally { Pop-Location }

# ---------- emenda ----------
$ins = @(); for ($i = 0; $i -lt $n; $i++) { $ins += '-i'; $ins += (Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))) }
$g = ""; $prev = "[0:v]"; $acc = $dur[0]
for ($i = 1; $i -lt $n; $i++) {
  $j = $juncoes[$i]; $d = $durTrans[$j]
  $tr = if ($j -eq 'W') { 'slideleft' } else { 'fade' }
  $off = $acc - $d
  $g += "$prev[$($i):v]xfade=transition=$($tr):duration=$(N $d):offset=$(N $off)[x$i];"
  $prev = "[x$i]"; $acc = $acc + $dur[$i] - $d
}
$total = $cortes[-1]

# ---------- títulos ----------
function Texto($nome, $txt) { $f = Join-Path $Trab $nome; [IO.File]::WriteAllText($f, $txt, $utf8); return $f.Replace('\','/').Replace(':','\:') }
function Alfa($a, $b, $f = 0.5) { "alpha='if(lt(t,$a),0,if(lt(t,$a+$f),(t-$a)/$f,if(lt(t,$b-$f),1,if(lt(t,$b),($b-t)/$f,0))))'" }
function Sobe($y, $a) { "y='$y+26*pow(max(0,1-(t-$a)/0.9),2)'" }
$serif = 'C\:/Windows/Fonts/PER_____.TTF'
$sans  = 'C\:/Windows/Fonts/GIL_____.TTF'
$sombra = "shadowcolor=black@0.45:shadowx=0:shadowy=2"
$t1 = Texto 't1.txt' 'C H Á C A R A'
$t2 = Texto 't2.txt' 'Flor de Mandacaru'
$t3 = Texto 't3.txt' 'B O D A S   D E   E S M E R A L D A'
$t4 = Texto 't4.txt' '40 anos'
$t5 = Texto 't5.txt' 'Seu evento começa aqui'
$t6 = Texto 't6.txt' 'C H Á C A R A   F L O R   D E   M A N D A C A R U'
$txt = "drawtext=fontfile='$serif':textfile='$t2':fontsize=128:fontcolor=white:x=(w-tw)/2:$(Sobe 880 0.45):${sombra}:$(Alfa 0.45 3.45)," +
       "drawtext=fontfile='$sans':textfile='$t1':fontsize=30:fontcolor=white:x=(w-tw)/2:$(Sobe 830 0.30):${sombra}:$(Alfa 0.30 3.45)," +
       "drawtext=fontfile='$serif':textfile='$t4':fontsize=150:fontcolor=white:x=(w-tw)/2:$(Sobe 880 7.55):${sombra}:$(Alfa 7.55 10.55)," +
       "drawtext=fontfile='$sans':textfile='$t3':fontsize=28:fontcolor=white:x=(w-tw)/2:$(Sobe 830 7.40):${sombra}:$(Alfa 7.40 10.55)," +
       "drawtext=fontfile='$serif':textfile='$t5':fontsize=110:fontcolor=white:x=(w-tw)/2:$(Sobe 880 28.85):${sombra}:$(Alfa 28.85 $total 0.6)," +
       "drawtext=fontfile='$sans':textfile='$t6':fontsize=26:fontcolor=white:x=(w-tw)/2:$(Sobe 1020 29.15):${sombra}:$(Alfa 29.15 $total 0.6)," +
       "fade=t=in:st=0:d=0.20,fade=t=out:st=$(N ($total-0.8)):d=0.8"
$g += "$($prev)$txt[v];[$n`:a]atrim=0:$(N $total),asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=$(N ($total-1.0)):d=1.0[a]"
$script = Join-Path $Trab 'grafo.txt'; [IO.File]::WriteAllText($script, $g, $utf8)
& $ff -hide_banner -loglevel error -y @ins -i $Musica -filter_complex_script $script -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t (N $total) $Saida
Write-Output "pronto: $Saida ($total s)"
