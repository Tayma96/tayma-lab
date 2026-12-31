import sys; sys.path[:0]=['/tmp/claude-0/s/112814600807/scratchpad/s1/acilis','/tmp/claude-0/s/112814600807/scratchpad/s1/acilis/g']
from yuz import *; from konus import *
T=Track(); konus(T,[('Otuz',.5,1.7),('Hayatım',2.4,3.1),('düzene',3.5,3.9),('girsin',3.95,4.6)])
for ch in ('jawOpen','mouthPucker','mouthPressLeft','mouthStretchLeft'): print(ch,[round(T.at(ch,f),2) for f in range(8,46,2)])
