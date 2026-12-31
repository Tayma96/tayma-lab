cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; SEND="$A/sahne2.blend $A/ciz2.py"; mkdir -p $A/o2
for r in "1 60" "61 118" "119 187" "188 256" "257 340"; do set -- $r; G=""; for f in $(seq -f %04g $1 $2); do G="$G $A/o2/f_$f.png"; done
date +%T; s1/gpu_ana.sh "$SEND" "$G" $A/ciz2.py -- sahne2.blend o2 $1 $2 1 960 480 64 0 | grep -E "KARE|Error|DURUM|line " | tail -3 | cut -c1-200; SEND=""; done; ls $A/o2/*.png | wc -l; date +%T
