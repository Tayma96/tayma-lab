import subprocess
print(subprocess.run("nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader; ps -eo pid,etimes,pcpu,args | grep -E '[b]lender/|[f]x_t' | cut -c1-140; for l in $(ls -t /content/log_*.txt | head -4); do echo == $l; tail -c 500 $l; done",shell=True,capture_output=True,text=True).stdout)
