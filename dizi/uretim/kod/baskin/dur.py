import subprocess,os,signal
for i in (1,2):
    try: os.killpg(int(open(f'/content/bsk_{i}.pid').read()),signal.SIGTERM); print('durdu',i)      # only my own two workers
    except Exception as e: print(e)
