#!/bin/bash
# provini.sh u shot...  : un fotogramma basso per inquadratura
cd /home/user/video-narrativo-3d-con-blender/due_soli; u=$1; shift; mkdir -p provini log
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c "timeout 400 python3 film.py {} provini/{} 22 8 $u > log/p_{}.log 2>&1"
for q in "$@"; do grep -vE CUEW log/p_$q.log | grep -E "Error|line .*in <module>" | tail -n 3 | sed "s/^/$q /"; done; ls provini/*/ | wc -l
