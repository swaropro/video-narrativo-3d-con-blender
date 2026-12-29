#!/bin/bash
# foglio.sh out shot... (primo png di ogni cartella provini, con post)
cd /home/user/video-narrativo-3d-con-blender/due_soli; o=$1; shift; rm -f /tmp/fg_*.png; i=0
for q in "$@"; do for f in $(ls provini/$q/*.png); do python3 post.py $f ${f%.png}.json /tmp/fg_$(printf %02d $i).png; i=$((i+1)); done; done
ffmpeg -y -v error -framerate 1 -i /tmp/fg_%02d.png -vf "scale=300:-2,tile=${C:-6}x$(( (i+${C:-6}-1)/${C:-6} ))" -frames:v 1 $o
