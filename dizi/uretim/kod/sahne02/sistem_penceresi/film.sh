#!/bin/bash
# film.sh: saydam kareler (kare/) + ışıklandırılmış pencere.mp4
cd $(dirname $0); export NODE_PATH=$(npm root -g); rm -rf kare; node ciz.cjs film durum kare 0 9.9 > d/film.log 2>&1; python3 kareler.py kare pencere.mp4 d/fon.png >> d/film.log 2>&1; echo BITTI >> d/film.log
