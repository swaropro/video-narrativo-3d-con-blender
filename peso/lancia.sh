#!/bin/bash
# due lavoratori da 2 thread; riprende dai fotogrammi mancanti. uso: lancia.sh scene...
cd /home/user/video-narrativo-3d-con-blender/peso; mkdir -p log; for f in $(find fot -name '*.png' -size 0); do rm -f $f; done
for w in tutto tutto-; do (for s in "$@"; do python3 rendi.py $s 50 9 2 $w >> log/$s$w.log 2>&1; done) & done; wait; echo FINITO
