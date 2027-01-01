import subprocess
print(subprocess.run("nvidia-smi --query-gpu=name,utilization.gpu,memory.used,memory.total --format=csv,noheader; nproc; free -g|head -2; ps -eo pid,etimes,pcpu,args | grep [b]lender | cut -c1-150; cd /tmp/claude-0/s/112814600807/scratchpad; find . -size +2M | grep -v video | xargs ls -la | cut -c20-; ls s1 s1/*/ | head -60",shell=True,capture_output=True,text=True).stdout)
