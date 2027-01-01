# final frames, detached (started through son.sh, which writes BLOK above this line).  A killed block is started again; finished pictures are skipped.  logs /content/bsk_1.txt, bsk_2.txt
import subprocess
S='/tmp/claude-0/s/112814600807/scratchpad'; SPP='64'
for k,L in BLOK.items():
    if not L: continue
    sh='; '.join(f"for d in 1 2 3; do /content/blender/blender -b --factory-startup --python-exit-code 3 -P {S}/s1/baskin/ciz.py -- video {b} 960 480 {SPP} >> /content/bsk_{k}.txt 2>&1 && break; echo TEKRAR {b} >> /content/bsk_{k}.txt; sleep 5; done" for b in L)
    open(f'/content/bsk_{k}.txt','w').close(); p=subprocess.Popen(['bash','-c',sh+f'; echo ISCI {k} BITTI >> /content/bsk_{k}.txt'],start_new_session=True); open(f'/content/bsk_{k}.pid','w').write(str(p.pid))
print('BASLADI')
