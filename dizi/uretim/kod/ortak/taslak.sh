#!/bin/bash
# taslak.sh (two drafts at once) "FILES TO SEND" "FILES TO FETCH" SCRIPT.py ARGS...   all paths relative to the scratchpad S; "" = none
S=/tmp/claude-0/s/112814600807/scratchpad; C=$S/colab; cd $S; SEND=$1; GET=$2; shift 2; P=$S/$1; shift
[ -n "$SEND" ] && { $C/gonder.sh $SEND >/dev/null || { echo GONDERME HATASI; exit 1; }; }
cd $C; $S/s1/slot.sh $S/s1/.lockgpu 2 v/bin/python gb.py $P "$@" 2>&1 | grep -vE 'DeprecationWarning|HIPEW|^\s*$'
for f in $GET; do v/bin/python uzak.py get tmp/claude-0/s/112814600807/scratchpad/$f $S/$f; done
