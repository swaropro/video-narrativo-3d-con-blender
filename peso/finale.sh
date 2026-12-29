#!/bin/bash
# compone i 768 fotogrammi (4 processi) e chiude il video con l'audio
cd /home/user/video-narrativo-3d-con-blender/peso; for i in 0 1 2 3; do python3 film.py $i 4 & done; wait
n=$(ls out/*.jpg | wc -l); [ $n = 768 ] || { echo "MANCANO: $n/768"; exit 1; }
ffmpeg -y -v error -framerate 24 -i out/%05d.jpg -i mix.wav -t 32 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -c:a aac -b:a 224k -movflags +faststart PESO_DOPPIO.mp4
ffprobe -v error -show_entries stream=codec_type,duration,nb_frames,width,height -of csv PESO_DOPPIO.mp4
