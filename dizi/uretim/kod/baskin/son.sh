#!/bin/bash
# son.sh [deneme] : final frames of "Baskin" (240 pictures, 960x480, 64 samples).  Needs an open GPU session (it never opens one).
# sends the finished scene (357 MB, nothing external), starts two workers there, one Blender per block.  Only frames missing in baskin/video are asked for, so it can be started again after a lost session.
# fetch what is ready at any time:  s1/baskin/getir.sh video       state:  colab/v/bin/python colab/uzak.py run s1/baskin/durum.py   (from the scratchpad)
S=/tmp/claude-0/s/112814600807/scratchpad; B=$S/s1/baskin; cd $S; mkdir -p $B/video
python3 - > $B/_son_vm.py <<P
import os
B='$B'; order=[(159,186),(187,214),(215,240),(1,22),(23,44),(45,72),(73,100),(101,130),(131,158)]; L=[]      # the most important shot first
for a,b in order:
    run=[]
    for f in range(a,b+2):
        if f<=b and not os.path.exists(f'{B}/video/f_{f:04d}.png'): run.append(f)
        elif run: L.append(f'{run[0]}-{run[-1]}'); run=[]
BL={1:L[0::2],2:L[1::2]}
print('BLOK=',BL,sep=''); print(open(B+'/son.py').read())
P
head -1 $B/_son_vm.py; [ "$1" = deneme ] && exit
colab/gonder.sh s1/common.py s1/baskin/ciz.py s1/baskin/baskin.blend | grep -q acildi || { echo "GONDERME HATASI (no open session?)"; exit 1; }
colab/v/bin/python colab/uzak.py run $B/_son_vm.py
