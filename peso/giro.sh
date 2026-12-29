#!/bin/bash
# giro.sh pct spp nomi...
P=$1; N=$2; shift 2; cd /home/user/video-narrativo-3d-con-blender/peso
for f in "$@"; do (timeout 580 python3 f_$f.py prove/$f.png $P $N > prove/$f.log 2>&1; grep -A8 Traceback prove/$f.log | tail -6; echo $f fatto) & done; wait
python3 - "$@" <<'Q'
import sys
from PIL import Image
a=[Image.open(f'prove/{f}.png').convert('RGB').resize((540,960)) for f in sys.argv[1:]]
o=Image.new('RGB',(540*len(a),960));[o.paste(x,(i*540,0)) for i,x in enumerate(a)];o.save('prove/v.png')
Q
