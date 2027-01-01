cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; date +%T
G=""; for f in 0120 0150 0180 0210; do G="$G $A/o1y/f_$f.png"; done; mkdir -p $A/o1y
s1/gpu_ana.sh "$A/ciz2.py" "$G" $A/ciz2.py -- sahne1.blend o1y 120 234 30 480 240 16 0 | grep -E "DURUM|Error|line " | cut -c1-200
(cd $A; ffmpeg -v error -y -framerate 1 -pattern_type glob -i "o1y/f_*.png" -vf "scale=640:320,tile=2x2" -frames:v 1 o1y.jpg && echo SERIT1); date +%T
mkdir -p $A/o2on; G=""; for f in $(seq -f %04g 1 10 340); do G="$G $A/o2on/f_$f.png"; done
s1/gpu_ana.sh "" "$G" $A/ciz2.py -- sahne2.blend o2on 1 340 10 480 240 16 0 | grep -E "DURUM|Error|line |KARE" | tail -3 | cut -c1-200
(cd $A; ffmpeg -v error -y -framerate 1 -pattern_type glob -i "o2on/f_*.png" -vf "scale=384:192,tile=6x6" -frames:v 1 o2_serit.jpg && echo SERIT2); date +%T
