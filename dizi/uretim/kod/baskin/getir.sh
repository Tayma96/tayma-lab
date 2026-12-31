#!/bin/bash
# getir.sh DIR : fetch all pictures of baskin/DIR from the GPU machine
S=/tmp/claude-0/s/112814600807/scratchpad; B=$S/s1/baskin; cat > $B/_g_$1.py <<P
import tarfile,glob,os
D='$B/$1/'; F=sorted(glob.glob(D+'f_????.png')); t=tarfile.open('/content/bsk_$1.tar','w'); [t.add(p,os.path.basename(p)) for p in F]; t.close(); print(len(F))
P
cd $S/colab; v/bin/python uzak.py run $B/_g_$1.py; v/bin/python uzak.py get content/bsk_$1.tar $B/_$1.tar >/dev/null; mkdir -p $B/$1; tar xf $B/_$1.tar -C $B/$1; rm -f $B/_$1.tar $B/_g_$1.py
