#!/bin/bash
# up to 3 Blender processes at a time on this machine (4 cores, 15 GB)
S1=/tmp/claude-0/s/112814600807/scratchpad/s1
exec $S1/slot.sh $S1/.lock 3 timeout 400 blender -b --factory-startup --python-exit-code 3 -P "$@"
