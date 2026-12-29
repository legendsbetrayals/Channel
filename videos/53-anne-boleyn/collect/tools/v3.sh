# v3.sh names... : Anne Boleyn clips (staged as lb52_v3_*), two strips per picture
U="/mnt/user-data/uploads/L&B/Downloads"
for n in "$@"; do cp "$U/lb52_v3_$n.mp4" "$U/lb52_$n.mp4"; done
V=53-anne-boleyn bash two.sh "$@"
