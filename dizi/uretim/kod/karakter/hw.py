import os,subprocess
print(subprocess.run('free -m; nproc; nvidia-smi --query-gpu=memory.used,memory.total --format=csv; dmesg 2>/dev/null | tail -3; ls -la /tmp/claude-0/s/112814600807/scratchpad/s1/gokturk',shell=True,capture_output=True,text=True).stdout)
