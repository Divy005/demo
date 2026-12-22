#!/bin/sh
# 88 s reel re-cut of delimitation_v3.mp4 (review fixes, 22 Dec 2026):
# starts at 47.22 s on "Uttar Pradesh na 1 MP ~25 lakh" (drops dates/bills intro + rooms analogy),
# adds hook / open-loop / comment-question cards (reel_cards.ass) and a fresh progress bar.
# Usage: sh recut_reel.sh delimitation_v3.mp4 delimitation_reel_v4.mp4
T0=47.22; D=88.013; HERE=$(dirname "$0")
ffmpeg -v error -y -ss $T0 -i "$1" -f lavfi -i "color=c=0xFFD700:s=1080x14:r=30" -t $D -filter_complex \
 "[0:v]setpts=PTS-STARTPTS,ass=$HERE/reel_cards.ass,drawbox=x=0:y=ih-14:w=iw:h=14:color=0x1e1e1e:t=fill[b];[b][1:v]overlay=x='(t/$D-1)*W':y=H-14:shortest=1[v];[0:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.04[a]" \
 -map "[v]" -map "[a]" -t $D -c:v libx264 -preset slow -crf 17 -maxrate 12M -bufsize 24M -pix_fmt yuv420p \
 -c:a aac -b:a 192k -movflags +faststart "$2"
