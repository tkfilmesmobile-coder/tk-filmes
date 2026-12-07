# Vídeo de impacto com música · Chácara Flor de Mandacaru · decoração Bodas de Esmeralda (40 anos)
# Bruto: IMG_2668.MOV (Drive HELENA, 72 s, 4K vertical). Música: Download (4).mp4 (Talyta, 06/12/2026),
# usada só até 31,9 s (depois vem a vinheta do TikTok). Inspirações: Download (5) e (6).
# Cortes na marcação da música: compasso a cada ~3,55 s a partir de 0,10 s (meio compasso 1,775 s).
# Sem efeito sonoro (regra de peça elegante); cortes secos no ritmo e fusões curtas nas viradas de bloco.
param(
  [Parameter(Mandatory)] [string]$Bruto,      # caminho do IMG_2668.MOV
  [Parameter(Mandatory)] [string]$Musica,     # wav/mp4 da música
  [Parameter(Mandatory)] [string]$Saida,      # mp4 final
  [string]$Trab = "$env:TEMP\mandacaru-trab"
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)

# ---------- linha do tempo ----------
$cortes = @(0, 1.87, 3.65, 7.20, 8.97, 10.75, 12.52, 14.30, 16.07, 17.85, 19.62, 20.51, 21.40, 22.29, 23.17, 24.95, 26.72, 28.50, 31.90)
# um plano por intervalo: origem (s), zoom inicial e final, ancora x/y (0 = esquerda/topo, 1 = direita/base)
$planos = @(
  @{ nome='fachada';          src=0.30; z0=1.10; z1=1.18; ax=0.50; ay=0.45 },
  @{ nome='portao-ceu-sol';   src=3.00; z0=1.00; z1=1.08; ax=0.50; ay=0.40 },
  @{ nome='corredor-voal';    src=17.00; z0=1.00; z1=1.07; ax=0.50; ay=0.50 },
  @{ nome='corredor-altar';   src=23.00; z0=1.04; z1=1.10; ax=0.50; ay=0.55 },
  @{ nome='altar';            src=29.00; z0=1.06; z1=1.13; ax=0.50; ay=0.55 },
  @{ nome='card-esmeralda';   src=13.00; z0=1.10; z1=1.16; ax=0.45; ay=0.55 },
  @{ nome='salao-mesas';      src=6.00;  z0=1.00; z1=1.06; ax=0.50; ay=0.60 },
  @{ nome='salao-mesas-2';    src=9.50;  z0=1.06; z1=1.00; ax=0.50; ay=0.60 },
  @{ nome='salao-interno';    src=31.00; z0=1.04; z1=1.10; ax=0.50; ay=0.50 },
  @{ nome='parede-verde';     src=34.20; z0=1.00; z1=1.06; ax=0.55; ay=0.55 },
  @{ nome='flores-retrato';   src=46.00; z0=1.05; z1=1.08; ax=0.50; ay=0.50 },
  @{ nome='rosas-espelho';    src=49.00; z0=1.05; z1=1.08; ax=0.40; ay=0.50 },
  @{ nome='samambaia';        src=40.00; z0=1.05; z1=1.10; ax=0.50; ay=0.50 },
  @{ nome='painel-40-anos';   src=33.00; z0=1.08; z1=1.12; ax=0.45; ay=0.40 },
  @{ nome='caixas-acrilico';  src=60.00; z0=1.22; z1=1.28; ax=0.40; ay=0.35 },
  @{ nome='coracoes';         src=57.20; z0=1.06; z1=1.12; ax=0.45; ay=0.50 },
  @{ nome='lounge';           src=66.00; z0=1.00; z1=1.06; ax=0.50; ay=0.55 },
  @{ nome='lounge-flores';    src=68.20; z0=1.04; z1=1.12; ax=0.55; ay=0.50 }
)
# duração da transição que ENTRA em cada plano (0 = primeiro; 0.067 ≈ corte seco; 0.4 = fusão)
$fusoesEm = @{ 2=0.40; 5=0.40; 9=0.40; 16=0.40 }
$corte = 0.067
$fps = 30

# ---------- luz de sol (mesma do tratamento das fotos) ----------
$sol = Join-Path $Trab 'sol.png'
& $ff -hide_banner -loglevel error -y -f lavfi -i "color=c=black:s=270x480,format=rgb24" -vf ("geq=" +
  "r='255*exp(-(pow(X-W*0.92,2)+pow(Y+H*0.06,2))/(2*pow(W*0.55,2)))':" +
  "g='178*exp(-(pow(X-W*0.92,2)+pow(Y+H*0.06,2))/(2*pow(W*0.55,2)))':" +
  "b='96*exp(-(pow(X-W*0.92,2)+pow(Y+H*0.06,2))/(2*pow(W*0.55,2)))',scale=1080:1920:flags=bicubic") -frames:v 1 -update 1 $sol

$grade = "vibrance=intensity=0.25,eq=contrast=1.08:saturation=1.10:gamma=0.99," +
         "colorbalance=rm=0.03:bm=-0.025:rh=0.04:gh=0.012:bh=-0.04,colortemperature=temperature=5600:mix=0.25"

# ---------- render de cada plano ----------
$n = $planos.Count
$dur = @()
for ($i = 0; $i -lt $n; $i++) {
  $p = $planos[$i]
  $dIn  = if ($i -eq 0) { 0 } elseif ($fusoesEm.ContainsKey($i)) { $fusoesEm[$i] } else { $corte }
  $dOut = if ($i -eq $n-1) { 0 } elseif ($fusoesEm.ContainsKey($i+1)) { $fusoesEm[$i+1] } else { $corte }
  $len = ($cortes[$i+1] - $cortes[$i]) + $dIn/2 + $dOut/2
  $ini = [math]::Max([double]0, [double]$p.src - $dIn/2)
  $dur += $len
  $frames = [math]::Ceiling($len * $fps)
  $zf = "$($p.z0)+($($p.z1)-$($p.z0))*on/$frames"
  $vf = "fps=$fps,scale=2160:3840," +
        "zoompan=z='$zf':x='(iw-iw/zoom)*$($p.ax)':y='(ih-ih/zoom)*$($p.ay)':d=1:s=1080x1920:fps=$fps," +
        "format=gbrp,$grade,split[a][b];[b]gblur=sigma=12[bl];[a][bl]blend=all_mode=softlight:all_opacity=0.35[g];" +
        "[1:v]format=gbrp[s];[g][s]blend=all_mode=screen:all_opacity=0.20:shortest=1," +
        "vignette=angle=PI/7,format=yuv420p,setsar=1"
  $dst = Join-Path $Trab ("{0:D2}-{1}.mp4" -f ($i+1), $p.nome)
  & $ff -hide_banner -loglevel error -y -ss $ini -t ([math]::Round($len,3)) -i $Bruto -loop 1 -framerate $fps -i $sol -an -filter_complex "[0:v]$vf" -frames:v $frames -c:v libx264 -preset medium -crf 14 -r $fps $dst
  Write-Output ("plano {0:D2} {1,-16} origem {2,6:N2}s  {3,5:N2}s" -f ($i+1), $p.nome, $ini, $len)
}

# ---------- emenda (xfade) ----------
$ins = @(); for ($i = 0; $i -lt $n; $i++) { $ins += '-i'; $ins += (Join-Path $Trab ("{0:D2}-{1}.mp4" -f ($i+1), $planos[$i].nome)) }
$g = ""; $prev = "[0:v]"; $acc = $dur[0]
for ($i = 1; $i -lt $n; $i++) {
  $d = if ($fusoesEm.ContainsKey($i)) { $fusoesEm[$i] } else { $corte }
  $off = [math]::Round($acc - $d, 3)
  $lbl = "[x$i]"
  $g += "$prev[$($i):v]xfade=transition=fade:duration=$($d):offset=$off$lbl;"
  $prev = $lbl; $acc = $acc + $dur[$i] - $d
}
$total = $cortes[-1]

# ---------- títulos ----------
function Escrever-Texto($nome, $txt) { $f = Join-Path $Trab $nome; [IO.File]::WriteAllText($f, $txt, $utf8); return $f.Replace('\','/').Replace(':','\:') }
function Alfa($a, $b, $f = 0.6) { "alpha='if(lt(t,$a),0,if(lt(t,$a+$f),(t-$a)/$f,if(lt(t,$b-$f),1,if(lt(t,$b),($b-t)/$f,0))))'" }
$georgia = 'C\:/Windows/Fonts/georgia.ttf'; $gabriola = 'C\:/Windows/Fonts/Gabriola.ttf'
$sombra = "shadowcolor=black@0.55:shadowx=0:shadowy=3:borderw=2:bordercolor=black@0.18"
$t1 = Escrever-Texto 't1.txt' 'C H Á C A R A'
$t2 = Escrever-Texto 't2.txt' 'Flor de Mandacaru'
$t3 = Escrever-Texto 't3.txt' 'Bodas de Esmeralda'
$t4 = Escrever-Texto 't4.txt' '4 0   A N O S'
$t5 = Escrever-Texto 't5.txt' 'Seu evento começa aqui'
$t6 = Escrever-Texto 't6.txt' 'C H Á C A R A   F L O R   D E   M A N D A C A R U'
$txt = "drawtext=fontfile='$georgia':textfile='$t1':fontsize=44:fontcolor=white:x=(w-tw)/2:y=860:${sombra}:$(Alfa 0.35 3.45)," +
       "drawtext=fontfile='$gabriola':textfile='$t2':fontsize=150:fontcolor=white:x=(w-tw)/2:y=905:${sombra}:$(Alfa 0.55 3.45)," +
       "drawtext=fontfile='$gabriola':textfile='$t3':fontsize=140:fontcolor=white:x=(w-tw)/2:y=880:${sombra}:$(Alfa 3.95 6.95)," +
       "drawtext=fontfile='$georgia':textfile='$t4':fontsize=44:fontcolor=white:x=(w-tw)/2:y=1050:${sombra}:$(Alfa 4.15 6.95)," +
       "drawtext=fontfile='$gabriola':textfile='$t5':fontsize=124:fontcolor=white:x=(w-tw)/2:y=880:${sombra}:$(Alfa 28.80 $total 0.7)," +
       "drawtext=fontfile='$georgia':textfile='$t6':fontsize=32:fontcolor=white:x=(w-tw)/2:y=1030:${sombra}:$(Alfa 29.10 $total 0.7)," +
       "fade=t=in:st=0:d=0.25,fade=t=out:st=$($total-0.9):d=0.9"
$g += "$($prev)$txt[v];[$n`:a]atrim=0:$total,asetpts=PTS-STARTPTS,afade=t=in:st=0:d=0.05,afade=t=out:st=$($total-1.0):d=1.0[a]"
$script = Join-Path $Trab 'grafo.txt'; [IO.File]::WriteAllText($script, $g, $utf8)
& $ff -hide_banner -loglevel error -y @ins -i $Musica -filter_complex_script $script -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r $fps -c:a aac -b:a 192k -movflags +faststart -t $total $Saida
Write-Output "pronto: $Saida ($total s)"
