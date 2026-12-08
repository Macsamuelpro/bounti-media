#!/bin/bash
# small.sh V : backup copy under 50 MB (two-pass, 1080x1920)
set -e; O=/tmp/claude-0/s/749624265718/scratchpad/bday/out; V=$1; cd $O
ffmpeg -y -v error -i MacSamuel_BirthdayFilm_$V.mp4 -c:v libx264 -preset slow -b:v 1850k -pass 1 -passlogfile p_$V -an -f null /dev/null
ffmpeg -y -v error -i MacSamuel_BirthdayFilm_$V.mp4 -c:v libx264 -preset slow -b:v 1850k -pass 2 -passlogfile p_$V -c:a aac -b:a 128k -movflags +faststart MacSamuel_BirthdayFilm_${V}_small.mp4
ls -la MacSamuel_BirthdayFilm_${V}_small.mp4
