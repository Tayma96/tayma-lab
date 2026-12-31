import subprocess,glob
F=glob.glob('/tmp/claude-0/s/112814600807/scratchpad/s1/baskin/video/f_????.png'); print('HAZIR',len(F))
print(subprocess.run("nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; free -m|sed -n 2p; ps -eo pid,etimes,pcpu,rss,args | grep '[b]lender/blender -b' | grep -v 'bash -c'| cut -c1-200; for i in 1 2; do grep -hE 'KARE|TEKRAR|ISCI|Error' /content/bsk_$i.txt | tail -3; done",shell=True,capture_output=True,text=True).stdout)
