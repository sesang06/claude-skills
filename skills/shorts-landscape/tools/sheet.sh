# usage: sheet.sh <video> <out.jpg>  -- 8 evenly spaced frames (alpha over dark gray), 4x2
dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); args=()
for k in 0 1 2 3 4 5 6 7; do t=$(python -c "print(round($dur*($k+0.5)/8,3))"); ffmpeg -v error -y -ss $t -i "$1" -frames:v 1 -vf "scale=480:270,format=rgba,geq=r='r(X,Y)*alpha(X,Y)/255+64*(1-alpha(X,Y)/255)':g='g(X,Y)*alpha(X,Y)/255+64*(1-alpha(X,Y)/255)':b='b(X,Y)*alpha(X,Y)/255+64*(1-alpha(X,Y)/255)':a=255,format=rgb24,drawbox=0:0:480:270:white:1" _s$k.png; args+=(-i _s$k.png); done
ffmpeg -v error -y "${args[@]}" -filter_complex "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[a][b]vstack" "$2"
