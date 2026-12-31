#!/bin/bash
# HDR (HLG) do iPhone -> SDR bt709 fiel a gravacao (o tonemap por canal alaranjava pele e amarelo). Uso: sdr.sh <ffmpeg> <entrada> <saida>
"$1" -v error -y -threads 4 -i "$2" -vf "zscale=tin=bt709:pin=bt2020:min=bt2020nc:rin=tv:t=bt709:p=bt709:m=bt709:r=tv,format=yuv420p,lutyuv=y='16+219*.97*pow(clip((val-16)/219,0,1),1.25)'" -map 0:v:0 -map 0:a:0 -c:v libx264 -preset veryfast -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k "$3" && echo ok "$3"
