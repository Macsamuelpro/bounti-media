#!/bin/bash
# splice.sh V F0 F1 : replace frames [F0,F1) of video_V.mp4 with seg_V_F0_F1.mp4
set -e; B=/tmp/claude-0/s/749624265718/scratchpad/bday/out; V=$1; F0=$2; F1=$3
T0=$(python3 -c "print($F0/30)"); T1=$(python3 -c "print($F1/30)")
ffmpeg -y -v error -t $T0 -i $B/video_$V.mp4 -i $B/seg_${V}_${F0}_${F1}.mp4 -ss $T1 -i $B/video_$V.mp4 -filter_complex \
 "[0:v]setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS[c];[a][b][c]concat=n=3:v=1:a=0[v]" \
 -map "[v]" -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -r 30 $B/video_${V}_fixed.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 $B/video_${V}_fixed.mp4
