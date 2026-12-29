#!/bin/bash
cd /home/user/video-narrativo-3d-con-blender/due_soli; mkdir -p clip log
printf '%s\n' s16 s15 s12 s14 s19 s18 s01 s10 s11 s05 s02 s04 s13 s03 s06 s07 s08 s09 s17 | xargs -P 2 -I{} bash -c "python3 film.py {} clip/{} 50 8 > log/{}.log 2>&1"
for q in log/s*.log; do grep -l Traceback $q; done; for d in clip/*; do echo $d $(ls $d/*.png | grep -vc tmp); done
