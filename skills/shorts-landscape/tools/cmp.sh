# usage: cmp.sh <portrait> <new landscape> <out.jpg> t1 t2 ...
P="$1"; L="$2"; O="$3"; shift 3; ins=(); i=0
for t in "$@"; do ffmpeg -v error -y -ss $t -i "$P" -frames:v 1 -vf scale=-1:360 _p.png; ffmpeg -v error -y -ss $t -i "$L" -frames:v 1 -vf scale=-1:360 _l.png; ffmpeg -v error -y -i _p.png -i _l.png -filter_complex hstack _r$i.png; ins+=(-i _r$i.png); i=$((i+1)); done
ffmpeg -v error -y "${ins[@]}" -filter_complex vstack=$i "$O"
