export OMP_NUM_THREADS=1
for v in 52 53 54 55 56 57 58 59 60; do
 n=$(python3 -c "import json;print(len(json.load(open('cuts.json'))['$v']['face']))")
 while [ $(ls k/$v/face 2>/dev/null | grep -c done) -lt $n ]; do sleep 5; done
 [ -s out/qc$v.txt ] || python3 qc.py $v > out/qc$v.txt 2>&1; python3 export.py $v >> watch.log 2>&1 && { [ $v -gt 55 ] || python3 clean.py $v >> watch.log 2>&1; } && bash ship.sh $v >> watch.log 2>&1
 python3 asr.py pk out/$v/face-joined-raw.wav asr/f$v.json 1 >/dev/null 2>&1; echo READY $v $(date +%T) >> watch.log
done
