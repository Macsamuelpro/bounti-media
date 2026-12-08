#!/bin/bash
set -e; V=$1; C=/tmp/claude-0/s/749624265718/scratchpad/bday/code; O=$C/../out; cd $C
for r in 4194,4530 4998,5500; do
  ../../S/venv/bin/python film.py $V seg $r | tail -1
  ./splice.sh $V ${r%,*} ${r#*,}; mv $O/video_${V}_fixed.mp4 $O/video_${V}.mp4
done
./finish.sh $V; echo "FIX2 DONE $V"
