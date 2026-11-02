#!/usr/bin/env bash
# Namuna videoni o'rganish: texnik ma'lumot, kesimlar, loudness, kontakt-varaq.
# Ishlatish: analyze_reference.sh <video> [chiqish_papkasi] [fps_varaq]
set -euo pipefail
IN="${1:?video fayl kerak}"
OUT="${2:-./tahlil_$(basename "${IN%.*}")}"
FPS="${3:-1}"
mkdir -p "$OUT"

echo "== Texnik ma'lumot"
ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate -of compact "$IN"

DUR=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$IN")

echo "== Kesimlar (scene > 0.3), soniya"
ffmpeg -hide_banner -i "$IN" -vf "select='gt(scene,0.3)',showinfo" -an -f null - 2>&1 \
  | grep -oE 'pts_time:[0-9.]+' | cut -d: -f2 | tee "$OUT/kesimlar.txt" | tr '\n' ' '; echo
N=$(wc -l < "$OUT/kesimlar.txt")
python3 -c "d=$DUR;n=$N;print(f'Kesimlar: {n}, o\'rtacha kadr uzunligi: {d/(n+1):.2f} s')"

echo "== Loudness"
ffmpeg -hide_banner -i "$IN" -af ebur128 -f null - 2>&1 | grep -E '^\s+(I|LRA|Peak):' | tr -s ' '

echo "== Kontakt-varaq ($FPS fps)"
COLS=10
ROWS=$(python3 -c "import math;print(max(1,math.ceil($DUR*$FPS/$COLS)))")
ffmpeg -v error -y -i "$IN" -vf "fps=$FPS,scale=180:-1,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=16:fontcolor=yellow:box=1:boxcolor=black,tile=${COLS}x${ROWS}" -frames:v 1 "$OUT/varaq.jpg"
echo "Saqlandi: $OUT/varaq.jpg, $OUT/kesimlar.txt"
echo "Keyingi qadam: varaq.jpg ni ko'rib, references/video-tahlillari.md ga yangi bo'lim va SKILL.md jadvallariga yangi texnikalarni qo'sh."
