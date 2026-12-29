#!/bin/bash
# prova.sh PCT SPP nome tempi [nome tempi...]: ogni coppia in parallelo, poi un foglio unico
cd /home/user/video-narrativo-3d-con-blender/peso; P=$1; N=$2; shift 2; n=$(( $#/2 )); T=$(( 4/n )); [ $T -lt 1 ] && T=1; a=("$@"); L=""
for ((i=0;i<$#;i+=2)); do s=${a[i]}; t=${a[i+1]}; (timeout 570 python3 rendi.py $s $P $N $T $t > prove/$s.$i.log 2>&1; grep -A14 Traceback prove/$s.$i.log | tail -6; grep TOPO prove/$s.$i.log | sort | uniq -c | head -5; grep "FATTO $s" prove/$s.$i.log | tr '\n' ' ') & done; wait
python3 foglio.py "$@"
