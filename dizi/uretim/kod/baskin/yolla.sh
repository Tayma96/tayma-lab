#!/bin/bash
# yolla.sh : send all sources, build baskin.blend on the GPU machine
cd /tmp/claude-0/s/112814600807/scratchpad; F=""; for x in s1/baskin/{kemik,hareket,yuz,yuz4,gor,kur,ciz,kumas_ekle,gozyasi}.py s1/baskin/{_rig,_p240,_hareket,_kumas_A,_kumas_B}.npz s1/baskin/{_k240,_fener}.json; do [ -f $x ] && F="$F $x"; done
[ "$1" = polis ] && F="$F s1/baskin/polis.blend"
s1/colab.sh "$F" "" s1/baskin/kur.py 2>&1 | grep -E "Error|error|KURULDU|KUMAS|YAKA|GORUNMEZ|gozyasi|GLARE|assert|File" 
