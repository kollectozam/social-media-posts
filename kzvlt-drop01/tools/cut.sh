#!/bin/bash
# name src start speed dur [rev]
cut(){ n=$1; s=$2; st=$3; sp=$4; d=$5; rev=$6; frames=$(python3 -c "print(round($d*30))"); srcd=$(python3 -c "print($d*$sp+0.2)")
 if [ "$rev" = rev ]; then VF="reverse,setpts=PTS/$sp"; else VF="setpts=(PTS-STARTPTS)/$sp"; fi
 if [ "$sp" != "1.0" ]; then VF="$VF,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"; else VF="$VF,fps=30"; fi
 ffmpeg -v error -y -ss $st -t $srcd -i clips/${s}_sdr.mp4 -vf "$VF" -frames:v $frames -c:v libx264 -crf 14 -preset fast clips/scene_$n.mp4 && echo "done $n $(ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 clips/scene_$n.mp4)/$frames"; }
cut hook B 2.0 0.75 4.6 &
cut brand A 0.0 0.8 4.1 &
cut inside B 6.0 0.75 5.6 &
cut tag B 0.6 0.7 2.3 &
cut rip A 0.3 1.0 3.2 rev &
cut price A 0.0 0.75 5.8 &
cut cta B 5.0 0.75 5.4 &
wait
