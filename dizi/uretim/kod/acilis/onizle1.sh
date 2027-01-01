cd /tmp/claude-0/s/112814600807/scratchpad; A=s1/acilis; G=""; X=""
for f in 001 006 011 016 021 026 031 036 041 046 051 056 061 066 071 076 081 086 091 096 101 106 111 116 121 126 131 136 141 146 151 156 ; do G="$G $A/d_$f.png"; X="$X $((10#$f)):480:240:12"; done
s1/gpu.sh "$A/birles1.py" "$G" $A/birles1.py -- $X | grep -E "Error|DURUM|line " | cut -c1-300
cd $A; ls d_*.png | wc -l; I=""; for f in 001 006 011 016 021 026 031 036 041 046 051 056 061 066 071 076 081 086 091 096 101 106 111 116 121 126 131 136 141 146 151 156 ; do I="$I -i d_$f.png"; done
rm -f o1_*.png; n=1; for f in 001 006 011 016 021 026 031 036 041 046 051 056 061 066 071 076 081 086 091 096 101 106 111 116 121 126 131 136 141 146 151 156 ; do ln -sf d_$f.png o1_$(printf %03d $n).png; n=$((n+1)); done
ffmpeg -v error -y -framerate 5 -start_number 1 -i o1_%03d.png -vf "scale=384:192:force_original_aspect_ratio=disable,setsar=1,tile=6x6" -frames:v 1 o1_serit.jpg && echo SERIT
