# usage: mkswap.sh <portrait original> <landscape render> <offset L-P sec> <out>
P="$1"; L="$2"; OFF="$3"; OUT="$4"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$P")
FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$P")
HASA=$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$P")
if [ -n "$HASA" ]; then AMAP="-map 1:a -c:a copy"; else AMAP=""; fi
ffmpeg -v error -y -ss "$OFF" -i "$L" -i "$P" -map 0:v $AMAP -vf "tpad=stop_mode=clone:stop_duration=30" -t "$DUR" -r "$FPS" -c:v libx264 -crf 16 -preset medium -pix_fmt yuv420p "$OUT"
ffprobe -v error -show_entries stream=codec_type,width,height,duration,nb_frames -of compact "$OUT"
ffprobe -v error -show_entries stream=codec_type,nb_frames -of compact "$P"
