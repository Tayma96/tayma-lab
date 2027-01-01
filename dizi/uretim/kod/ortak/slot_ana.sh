#!/bin/bash
# slot_ana.sh CMD... : final renders; takes slot 2 (reserved for them) first, else slot 1
B=/tmp/claude-0/s/112814600807/scratchpad/s1/.lockgpu
while :; do for L in $B.2 $B; do exec 9>>"$L"; if flock -n 9; then "$@" 9>&-; exit $?; fi; exec 9>&-; done; sleep .2; done
