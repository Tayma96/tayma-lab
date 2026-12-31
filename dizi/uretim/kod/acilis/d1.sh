#!/bin/bash
# cupboard shot on Colab: character, then pictures. d1.sh "FRAMES" W H SPP
cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; date +%T
s1/colab.sh "$A/g1/oyun.py $A/g1/kur.py $A/birles1.py $A/sozler1.json" "" $A/g1/kur.py | grep -E "DURUM|REACH|TISORT|Error|line " | cut -c1-200
G=""; X=""; for f in $1; do G="$G $A/d_$f.png"; X="$X $((10#$f)):$2:$3:$4"; done
s1/gpu.sh "" "$G" $A/birles1.py -- $X | grep -E "DURUM|Error|line " | cut -c1-300; date +%T; echo BITTI
