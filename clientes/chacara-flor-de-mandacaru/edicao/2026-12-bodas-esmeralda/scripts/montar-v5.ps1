# v5 · vídeo com música · Chácara Flor de Mandacaru · Bodas de Esmeralda
# Talyta (06/12/2026) gostou bem mais da v4, mas quer mais impacto. Liberou trocar a música por uma
# das inspirações. Duas versões para comparar:
#   A = música original (Download 4), agora cortada exatamente na batida (a v4 cortava 0,25 s antes:
#       os tempos fortes medidos caem em 0,34 + 3,55k, batida 0,8875 s).
#   B = música do Download (6): pulso de 0,785 s, quebra sem bumbo de 6,3 a 11,0 s e "drop" em 11,0 s.
# Regras mantidas da v4: só trechos firmes do bruto (medidos), sem estabilização, sem zoom, sem desfoque,
# sem efeito sonoro; cor no tom das fotos; corte seco na batida, fusão curta só nas viradas de seção.
param(
  [Parameter(Mandatory)] [ValidateSet('A','B')] [string]$Versao,
  [Parameter(Mandatory)] [string]$Bruto,
  [Parameter(Mandatory)] [string]$Musica,
  [Parameter(Mandatory)] [string]$Saida,
  [string]$Trab = "$env:TEMP\mandacaru-v5",
  [switch]$SoMontagem
)
$ErrorActionPreference = 'Stop'
$ff = "C:\Users\kumyt\AppData\Local\Programs\Edvid\ffmpeg.exe"
$inv = [Globalization.CultureInfo]::InvariantCulture
function N($x) { ([double]$x).ToString('0.####', $inv) }
$Trab = Join-Path $Trab $Versao
New-Item -ItemType Directory -Force $Trab | Out-Null
$utf8 = New-Object System.Text.UTF8Encoding($false)
$fps = 30; $quadro = 1.0 / $fps

# ---------- batidas e roteiro ----------
# cada plano: ate = índice da batida onde termina (-1 = fim) · src = início no bruto · entra = F (fusão) ou C (corte)
if ($Versao -eq 'A') {
  $total = 31.90
  $bat = @(); for ($k = 0; $k -le 36; $k++) { $bat += 0.34 + $k * 0.8875 }
  $planos = @(
    @{ nome='corredor-voal';    ate=2;  src=17.40; entra='' },
    @{ nome='corredor-voal-2';  ate=4;  src=20.40; entra='C' },
    @{ nome='cadeiras-altar';   ate=6;  src=23.40; entra='C' },
    @{ nome='salao-mesas';      ate=10; src=5.80;  entra='F' },
    @{ nome='flores-retrato';   ate=12; src=45.85; entra='C' },
    @{ nome='parede-samambaia'; ate=16; src=35.55; entra='C' },
    @{ nome='samambaia';        ate=18; src=40.00; entra='C' },
    @{ nome='lounge';           ate=20; src=66.20; entra='C' },
    # sequência rápida: um plano por batida
    @{ nome='m-mesa-flores';    ate=21; src=33.80; entra='C' },
    @{ nome='m-flores';         ate=22; src=47.70; entra='C' },
    @{ nome='m-lounge-flores';  ate=23; src=69.00; entra='C' },
    @{ nome='m-salao';          ate=24; src=10.60; entra='C' },
    @{ nome='m-samambaia';      ate=25; src=41.78; entra='C' },
    @{ nome='m-voal';           ate=26; src=21.70; entra='C' },
    # respiro
    @{ nome='rosas-mesa';       ate=28; src=50.95; entra='F' },
    @{ nome='lembrancinhas';    ate=30; src=53.85; entra='C' },
    @{ nome='lounge-flores';    ate=32; src=69.95; entra='C' },
    @{ nome='m-parede';         ate=33; src=34.75; entra='C' },
    @{ nome='corredor-altar';   ate=-1; src=26.45; entra='C' }
  )
  $tit = @{ salao=3; final=18 }   # índice do plano que recebe "40 anos" e o fechamento
} else {
  $total = 27.90
  $bat = @(); for ($k = 0; $k -le 13; $k++) { $bat += 0.73 + $k * 0.79 }
  for ($k = 14; $k -le 36; $k++) { $bat += 11.0 + ($k - 13) * 0.7786 }
  $planos = @(
    @{ nome='corredor-voal';    ate=2;  src=17.40; entra='' },
    @{ nome='corredor-voal-2';  ate=4;  src=20.40; entra='C' },
    @{ nome='cadeiras-altar';   ate=6;  src=23.40; entra='C' },
    @{ nome='salao-mesas';      ate=13; src=5.80;  entra='F' },   # quebra: plano longo até o drop
    # drop (11,0 s): um plano por batida
    @{ nome='m-flores';         ate=14; src=45.85; entra='C' },
    @{ nome='m-samambaia';      ate=15; src=40.00; entra='C' },
    @{ nome='m-rosas';          ate=16; src=51.00; entra='C' },
    @{ nome='m-mesa-flores';    ate=17; src=33.80; entra='C' },
    @{ nome='m-lembrancinhas';  ate=18; src=53.90; entra='C' },
    @{ nome='m-lounge-flores';  ate=19; src=69.00; entra='C' },
    @{ nome='m-voal';           ate=20; src=21.80; entra='C' },
    @{ nome='m-salao';          ate=21; src=11.50; entra='C' },
    # duas batidas por plano
    @{ nome='parede-samambaia'; ate=23; src=37.40; entra='C' },
    @{ nome='samambaia';        ate=25; src=40.95; entra='C' },
    @{ nome='flores-retrato';   ate=27; src=46.80; entra='C' },
    @{ nome='lounge-flores';    ate=29; src=69.95; entra='C' },
    @{ nome='lounge';           ate=32; src=66.15; entra='F' },
    @{ nome='corredor-altar';   ate=-1; src=26.40; entra='C' }
  )
  $tit = @{ salao=3; final=17 }
}
$durTrans = @{ 'F' = 0.25; 'C' = $quadro }
$lounge = @{ z=1.10; ax=0.25 }   # enquadramento fixo mais fechado no lounge aberto (tira o canto da parede)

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
$cortes = @(0); foreach ($p in $planos[0..($n-2)]) { $cortes += $bat[$p.ate] }; $cortes += $total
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
  $fixo = if ($p.nome -eq 'lounge') { ",crop=w='trunc(iw/$(N $lounge.z)/2)*2':h='trunc(ih/$(N $lounge.z)/2)*2':x='(iw-ow)*$(N $lounge.ax)':y='(ih-oh)/2'" } else { "" }
  $vf = "[0:v]setpts=PTS-STARTPTS$fixo,scale=1080:1920:flags=lanczos,$grade,split[a][b];" +
        "[b]gblur=sigma=14[bl];[a][bl]blend=all_mode=softlight:all_opacity=0.22,format=gbrp[g];" +
        "[1:v]format=gbrp[vg];[g][vg]blend=all_mode=multiply:all_opacity=0.35,format=gbrp," +
        "noise=alls=2:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
  $dst = Join-Path $Trab ("{0:D2}.mp4" -f ($i+1))
  & $ff -hide_banner -loglevel error -y -ss (N $ini) -t (N ($len + 0.02)) -i $Bruto -loop 1 -i $vinheta -an -filter_complex $vf -frames:v $frames -c:v libx264 -preset medium -crf 12 -r $fps -colorspace bt709 -color_primaries bt709 -color_trc bt709 $dst
  Write-Output ("plano {0:D2} {1,-17} bruto {2}-{3}s  tela {4}-{5}s" -f ($i+1), $p.nome, (N $ini), (N ($ini+$len)), (N $cortes[$i]), (N $cortes[$i+1]))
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
$a1 = $bat[0]; $b1 = $cortes[3] - 0.1                         # abre no primeiro tempo forte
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
