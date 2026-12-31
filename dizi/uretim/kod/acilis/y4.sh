#!/bin/bash
cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; G=""; X=""; for f in $1; do G="$G $A/k_$f.png"; X="$X $((10#$f)):960:480:64"; done
s1/gpu.sh "$A/birles3.py" "$G" $A/birles3.py -- $X | grep -E "Error|DURUM|line " | cut -c1-300; cd $A; I=""; L=""; n=0
for f in $1; do I="$I -i k_$f.png"; L="$L[$n]crop=300:300:310:30,scale=800:-1:flags=lanczos[v$n];"; n=$((n+1)); done
M=""; for i in $(seq 0 $((n-1))); do M="$M[v$i]"; done; ffmpeg -v error -y $I -filter_complex "$L${M}hstack=$n" -frames:v 1 yas_yakin.png && echo SHEET; date +%T
