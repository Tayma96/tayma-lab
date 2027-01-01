#!/bin/bash
# tear only: rebuild the height field, then pictures. y3.sh "FRAMES"
cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; date +%T
s1/colab.sh "$A/yas.py $A/birles3.py" "" $A/yas.py | grep -E "YAS|Error|DURUM" | cut -c1-250
G=""; X=""; for f in $1; do G="$G $A/k_$f.png"; X="$X $((10#$f)):960:480:64"; done
s1/gpu.sh "" "$G" $A/birles3.py -- $X | grep -E "Error|DURUM|line " | cut -c1-300; date +%T; echo BITTI
