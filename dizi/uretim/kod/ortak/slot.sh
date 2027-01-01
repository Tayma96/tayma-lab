#!/bin/bash
# slot.sh LOCKBASE COUNT CMD... : run CMD in the first free of COUNT slots (slot 1 = LOCKBASE itself); waits only when all are busy
B=$1; N=$2; shift 2
for t in $(seq 1 3000); do
  for i in $(seq 1 $N); do
    L=$B; [ $i -gt 1 ] && L=$B.$i
    exec 9>>"$L"; if flock -n 9; then "$@" 9>&-; exit $?; fi; exec 9>&-
  done; sleep .5
done; echo "SLOT YOK"; exit 75
