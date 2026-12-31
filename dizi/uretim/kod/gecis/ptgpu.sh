#!/bin/bash
# ptgpu.sh "SEND" "GET" SCRIPT.py ARGS : python (not Blender) on the Colab card, same slots as gpu.sh
S=/tmp/claude-0/s/112814600807/scratchpad; C=$S/colab; cd $S; SEND=$1; GET=$2; shift 2; P=$S/$1; shift
[ -n "$SEND" ] && { $C/gonder.sh $SEND >/dev/null || { echo GONDERME HATASI; exit 1; }; }
cd $C; PYTHONPATH=$C $S/s1/slot.sh $S/s1/.lockgpu 1 v/bin/python $S/s1/gecis/src/gp.py $P "$@" 2>&1 | grep -vE 'DeprecationWarning|^\s*$'
for f in $GET; do v/bin/python uzak.py get tmp/claude-0/s/112814600807/scratchpad/$f $S/$f; done
