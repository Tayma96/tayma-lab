# gb.py SCRIPT ARGS... : run a Blender script on the GPU machine (paths as in the scratchpad), wait, print its log
import sys,time,uuid,shlex,requests; from uzak import run,info,hd
S='/tmp/claude-0/s/112814600807/scratchpad'; n=uuid.uuid4().hex[:8]; L=f'content/log_{n}.txt'; t0=time.time()
cmd=shlex.join(['python3','-u']+sys.argv[1:])
run(f"import subprocess\nsubprocess.Popen(['bash','-c',{cmd+f' > /{L} 2>&1; echo $? > /{L}.son'!r}],cwd={S!r},start_new_session=True)")
e,u,t=info(); ti=time.time(); kod=None          # the end is seen through a small file, not through the shared kernel
while time.time()-t0<1500:
    time.sleep(2)
    try:
        if time.time()-ti>240: e,u,t=info(); ti=time.time()
        r=requests.get(f'{u}/files/{L}.son',headers=hd(t),timeout=20)
        if r.status_code==200 and r.text.strip(): kod=int(r.text); break
        if r.status_code in(401,403): e,u,t=info(); ti=time.time()
    except (requests.RequestException,ValueError): pass
print('DURUM',kod if kod is not None else 'ZAMAN ASIMI',round(time.time()-t0,1),'s')
try: print(requests.get(f'{u}/files/{L}',headers=hd(t),timeout=30).text[-2500:])
except requests.RequestException as x: print('log okunamadi',type(x).__name__)
sys.exit(kod if kod is not None else 75)
