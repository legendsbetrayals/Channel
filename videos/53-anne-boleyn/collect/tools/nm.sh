# nm.sh name=filepart ... : give provider-named downloads their clip names
U="/mnt/user-data/uploads/L&B/Downloads"
for a in "$@"; do cp "$U"/0217*"${a#*=}".mp4 "$U/lb52_v3_${a%%=*}.mp4"; done
