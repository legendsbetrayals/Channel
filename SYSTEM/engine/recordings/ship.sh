# copy one video's recordings folder to the project files, then compare every sound and picture stream (the folder stamps its own label into media files, so whole-file checksums differ)
v=$1; D=$(python3 -c "import export;print(export.N['$v'])"); T=/mnt/project-files/$D/recordings; mkdir -p $T/face
rm -f out/$v/seg.json; cp -r out/$v/. $T/; cp k/$v/face/*.mp4 $T/face/; sleep 10; bash shipcmp.sh $v $T; echo shipped $v $(du -sLh $T | cut -f1)
