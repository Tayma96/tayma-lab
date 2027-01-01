"""Rebuilds s1/gokturk/gokturk.blend (collection GOKTURK). Run: python3 gokturk.py
hazirla.py skin+rig+keys | poz.py seated pose, hands (numpy) | giysi.py cloth simulation | kur.py = sac.py hair + giysi_ekle.py clothes + oyun.py acting (beats, helpers in yuz.py) | temas.py contact check"""
import subprocess,os
D=os.path.dirname(os.path.abspath(__file__)); R=D+'/../r.sh'
for c in ([R,D+'/hazirla.py'],['python3',D+'/poz.py'],[R,D+'/giysi.py','--','kazak'],[R,D+'/giysi.py','--','esofman'],[R,D+'/kur.py'],[R,D+'/temas.py','--','4']): subprocess.run(c,check=True)
