#!/bin/bash
# converte os brutos e monta. Rodar da pasta do projeto.
FF=$(python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"); FF=$(cygpath -u "$FF")
for n in 6453 6454 6455 6456 6458 6463; do bash scripts/sdr.sh "$FF" "$HOME/Downloads/IMG_$n.MOV" public/midia/$n.mp4 || exit 1; done
python scripts/montar.py out/v2.mp4 || exit 1
"$FF" -hide_banner -i out/v2.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:|Duration|Stream"
rm -f out/mix.f32; echo FIM
