# usage: mkmov.sh <png dir> <total frames> <out.mov>   (30fps, holds last frame up to total)
ffmpeg -v error -y -framerate 30 -i "$1/%06d.png" -vf "tpad=stop_mode=clone:stop=$(( $2 ))" -frames:v "$2" -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le -alpha_bits 16 -vendor apl0 "$3"
echo "$(ffprobe -v error -show_entries stream=width,height,nb_frames,pix_fmt -of csv=p=0 "$3") $(du -h "$3" | cut -f1) $3"
