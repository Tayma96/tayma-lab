#!/bin/bash
# pv.sh OUT FRAMES W H SPP COLS : preview through the shared queue, then contact sheet OUT.jpg
cd /tmp/claude-0/s/112814600807/scratchpad; rm -f s1/baskin/$1.jpg; s1/gpu.sh "" "" s1/baskin/ciz.py -- $1 $2 $3 $4 $5 > s1/baskin/$1.log 2>&1; s1/baskin/getir.sh $1; cd s1/baskin; python3 kontak.py $1 $6 $1.jpg 640; grep -E "KARE|DURUM|Error" $1.log | tail -30
