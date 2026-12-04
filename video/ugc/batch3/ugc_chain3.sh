#!/bin/bash
cd "$(dirname "$0")"; mkdir -p final/ugc3_lv
for u in "$@"; do
  venv/bin/python ugc_render3.py $u < /dev/null > ugc/$u/render3.log 2>&1 || { echo "FAIL $u"; continue; }
  f=$(ls final/ugc3/Bounti-$u-*.mp4 | head -1); o=final/ugc3_lv/$(basename "$f")
  J=$(ffmpeg -hide_banner -nostats -i "$f" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 < /dev/null | sed -n '/^{/,/^}/p')
  read mi mtp mlra mth off <<< $(echo "$J" | python3 -c "import json,sys;d=json.load(sys.stdin);print(d['input_i'],d['input_tp'],d['input_lra'],d['input_thresh'],d['target_offset'])")
  ffmpeg -v error -y -i "$f" -c:v copy -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$mi:measured_TP=$mtp:measured_LRA=$mlra:measured_thresh=$mth:offset=$off:linear=true,aresample=48000" -c:a aac -b:a 256k -movflags +faststart "$o" < /dev/null
  echo "done $u"
done
echo ALLDONE
