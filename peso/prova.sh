#!/bin/bash
# prova.sh PCT SPP nome tempi [nome tempi...]: ogni coppia in parallelo, poi un foglio unico
cd /home/user/video-narrativo-3d-con-blender/peso; P=$1; N=$2; shift 2; n=$(( $#/2 )); T=$(( 4/n )); [ $T -lt 1 ] && T=1; a=("$@"); L=""
for ((i=0;i<$#;i+=2)); do s=${a[i]}; t=${a[i+1]}; (timeout 570 python3 a_$s.py $P $N $T $t > prove/$s.$i.log 2>&1; grep -A14 Traceback prove/$s.$i.log | tail -6; grep TOPO prove/$s.$i.log | sort | uniq -c | head -5; grep "FATTO $s" prove/$s.$i.log | tr '\n' ' ') & done; wait
python3 - "$@" <<'Q'
import sys; from PIL import Image,ImageDraw
a=sys.argv[1:]; I=[]
for s,t in zip(a[::2],a[1::2]):
    for x in t.split(','):
        try: im=Image.open(f'prove/{s}/{round(float(x)*24)+1000:05d}.png').convert('RGB').resize((324,576)); ImageDraw.Draw(im).text((8,8),f'{s} {x}',fill=(255,255,0)); I.append(im)
        except Exception as e: print(e)
c=min(6,len(I)); r=-(-len(I)//c); o=Image.new('RGB',(324*c,576*r)); [o.paste(x,(i%c*324,i//c*576)) for i,x in enumerate(I)]; o.save('prove/foglio.png')
Q
