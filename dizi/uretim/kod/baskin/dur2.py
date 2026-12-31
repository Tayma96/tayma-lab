import subprocess
print(subprocess.run("dmesg | tail -5; cat /sys/fs/cgroup/memory.events; ls -t /content/*.son | head -3; ls /content/*.txt | head -40",shell=True,capture_output=True,text=True).stdout)
