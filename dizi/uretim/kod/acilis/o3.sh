#!/bin/bash
# close-up: build character, tear, scene and test pictures, all on Colab
cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; date +%T
s1/colab.sh "$(ls $A/g/*.py $A/g/*.npz $A/g/*.pkl $A/g/*.json | tr '\n' ' ') $A/g/_1.blend $A/konus.py $A/sozler.json $A/yas.py $A/birles3.py" "" $A/g/kur.py | tail -3 | cut -c1-300; date +%T
s1/colab.sh "" "$A/yas.npz" $A/yas.py | tail -4 | cut -c1-400; date +%T
G=""; X=""; for f in $1; do G="$G $A/k_$f.png"; X="$X $((10#$f)):960:480:64"; done
s1/gpu.sh "" "$G" $A/birles3.py -- $X | grep -E "TEARMAT|RENDER|Error|indi" | cut -c1-700; date +%T; echo BITTI
