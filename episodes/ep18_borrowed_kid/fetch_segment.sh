#!/bin/bash
# usage: tc18.sh CLIPNUM SS DUR  -> /home/user/footage_kid6h/clips/IMG_<n>.mp4 (segment from SS, 1080 wide)
# reads the newest copy of the clip listed in episodes/ep18_borrowed_kid/drive_copies.txt through the proxy (Drive API key), only the used seconds
n=$1; ss=$2; dur=$3; out=/home/user/footage_kid6h/clips/IMG_$n.mp4
[ -s "$out" ] && exit 0
id=$(grep "IMG_${n}_" episodes/ep18_borrowed_kid/drive_copies.txt | grep -i 'mov$' | tail -1 | cut -d' ' -f1)
ffmpeg -y -v error -ss $ss -t $dur -http_proxy "${HTTPS_PROXY:-$https_proxy}" -ca_file /root/.ccr/ca-bundle.crt \
  -i "https://www.googleapis.com/drive/v3/files/$id?alt=media" -vf "scale=1080:-2" -c:v libx264 -crf 17 -preset veryfast \
  -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$out.part.mp4" && mv "$out.part.mp4" "$out" && echo "done $n $ss" || echo "FAIL $n"
