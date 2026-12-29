#!/bin/bash
# uso: lancia.sh pct spp A B C...   (2 in parallelo)
cd /home/user/video-narrativo-3d-con-blender/due_soli; p=$1; s=$2; shift 2
printf '%s\n' "$@" | xargs -P 2 -I{} bash -c "( time timeout 1500 python3 prove.py {} $p $s ) > /tmp/{}.log 2>&1"
for q in "$@"; do echo "== $q"; grep -E "Error|error:|FATTO|real|File .*due_soli" /tmp/$q.log | tail -n 5; done
