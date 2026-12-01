#!/bin/bash
# Видео первого экрана: петля ~20 с из чистых планов ролика Multifunctional.mp4
# (без вшитых подписей и логотипов VR/VALOR). Обработка как в The Reef:
# без звука, 24 к/с, HEVC (Safari/iPhone) + H.264 (остальные), постер WebP.
# ПК 1920x1080, телефон 1280x720 — те же 16:9, без кропа.
# Запуск: bash work/encode_hero.sh <папка_для_мастера>   (результат кладётся в video/)
set -e
cd "$(dirname "$0")/.."
TMP="${1:-/tmp}"
V="../Video VR Holding/Multifunctional.mp4"
D=0.5
# начало и длительность каждого плана (с отступом от склеек оригинала)
SEG=(
  "2.80 2.00"   # MFB с улицы, день
  "4.96 2.05"   # вид с террасы на посёлок
  "7.14 1.12"   # крытый падел
  "14.28 2.36"  # крытый бассейн
  "21.84 1.78"  # MFB фасад, день
  "23.76 1.20"  # бассейн ночью (до логотипов)
  "26.80 4.70"  # пролёт над посёлком ночью
  "31.70 3.55"  # посёлок и город ночью (до логотипа)
  "2.80 0.50"   # голова первого плана: шов петли
)
IN=(); FC=""; n=${#SEG[@]}
for i in "${!SEG[@]}"; do
  set -- ${SEG[$i]}
  IN+=(-ss "$1" -t "$2" -i "$V")
  FC+="[$i:v]scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p,setpts=PTS-STARTPTS,fps=24,settb=1/24[s$i];"
done
prev="s0"; acc=$(echo "${SEG[0]}" | awk '{print $2}')
for ((i=1;i<n;i++)); do
  len=$(echo "${SEG[$i]}" | awk '{print $2}')
  off=$(python3 -c "print(round($acc-$D,3))")
  FC+="[$prev][s$i]xfade=transition=fade:duration=$D:offset=$off[x$i];"
  prev="x$i"; acc=$(python3 -c "print(round($acc+$len-$D,3))")
done
FC+="[$prev]trim=start=$D,setpts=PTS-STARTPTS[v]"
echo "длина петли: $(python3 -c "print(round($acc-$D,2))") с"
ffmpeg -v error -y "${IN[@]}" -filter_complex "$FC" -map "[v]" -an -c:v libx264 -preset fast -crf 12 -pix_fmt yuv420p "$TMP/hero-master.mp4"
C=(-an -r 24 -pix_fmt yuv420p -movflags +faststart)
enc() { # name scale hevc_crf h264_crf
  ffmpeg -v error -y -i "$TMP/hero-master.mp4" -vf "scale=$2:flags=lanczos" "${C[@]}" -c:v libx265 -preset slow -crf $3 -tag:v hvc1 -x265-params log-level=error "video/$1.hevc.mp4"
  ffmpeg -v error -y -i "$TMP/hero-master.mp4" -vf "scale=$2:flags=lanczos" "${C[@]}" -c:v libx264 -preset veryslow -profile:v high -level 4.1 -crf $4 "video/$1.mp4"
  ffmpeg -v error -y -ss 0.2 -i "video/$1.mp4" -frames:v 1 -c:v libwebp -quality 74 "video/$1.webp"
}
enc hero-desktop 1920:1080 36 31
enc hero-mobile 1280:720 34 30
for f in video/hero-*; do printf "%s %s KB\n" "$(basename "$f")" $(( $(stat -f%z "$f") / 1024 )); done
