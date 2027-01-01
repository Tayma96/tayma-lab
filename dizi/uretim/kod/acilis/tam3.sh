cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; SEND=$A/ciz.py; mkdir -p $A/o3
for r in "1 54" "55 108" "109 162" "163 216"; do set -- $r; G=""; for f in $(seq -f %04g $1 $2); do G="$G $A/o3/f_$f.png"; done
date +%T; s1/gpu_ana.sh "$SEND" "$G" $A/ciz.py -- sahne3.blend o3 $1 $2 1 960 480 64 0 | grep -E "KARE|Error|DURUM|line " | tail -5 | cut -c1-200; SEND=""; done; ls $A/o3/*.png | wc -l; date +%T
