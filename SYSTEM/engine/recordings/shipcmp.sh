v=$1; T=$2; bad=0
h(){ ffmpeg -v error -threads 1 -i "$1" -map 0 -c copy -f streamhash -hash md5 - 2>&1; }
export -f h
(cd out/$v; find . -type f \( -name '*.wav' -o -name '*.mp4' \)) | sort > /tmp/l$v
xargs -P3 -I{} bash -c '[ "$(h "out/'$v'/{}")" = "$(h "'$T'/{}")" ] || echo DIFF {}' < /tmp/l$v
ls k/$v/face | grep mp4 | xargs -P3 -I{} bash -c '[ "$(h "k/'$v'/face/{}")" = "$(h "'$T'/face/{}")" ] || echo DIFF {}'
echo compared $(wc -l < /tmp/l$v) + $(ls k/$v/face | grep -c mp4)
