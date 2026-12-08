#!/bin/bash
# finish.sh V : two-pass loudnorm the mix and mux with the rendered video
set -e
B=/tmp/claude-0/s/749624265718/scratchpad/bday; V=$1
J=$(ffmpeg -hide_banner -i $B/aud/mix_$V.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -v error -i $B/out/video_$V.mp4 -i $B/aud/mix_$V.wav -map 0:v -map 1:a -c:v copy \
  -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" \
  -c:a aac -b:a 256k -movflags +faststart -shortest $B/out/MacSamuel_BirthdayFilm_$V.mp4
ffmpeg -hide_banner -i $B/out/MacSamuel_BirthdayFilm_$V.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
