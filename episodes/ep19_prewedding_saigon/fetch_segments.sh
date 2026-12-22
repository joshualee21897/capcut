#!/bin/bash
# Pull each used segment of the 4K originals from Drive (through the proxy, API key injected) as a 1080-wide file.
# usage: bash fetch_segments.sh            (skips files already on disk)
cd "$(dirname "$0")"; D=/home/user/footage_w3/clips
while read n ss dur; do
  out=$D/IMG_$n.mp4; [ -s "$out" ] && continue
  id=$(grep "IMG_$n\." drive_ids.txt | cut -d' ' -f1)
  ffmpeg -v error -y -ss $ss -t $dur -http_proxy "${HTTPS_PROXY:-$https_proxy}" -ca_file /root/.ccr/ca-bundle.crt \
    -i "https://www.googleapis.com/drive/v3/files/$id?alt=media" -vf "scale=1080:-2" -c:v libx264 -crf 17 -preset veryfast \
    -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart "$out.part.mp4" </dev/null \
    && mv "$out.part.mp4" "$out" && echo "got $n" || { rm -f "$out.part.mp4"; echo "FAIL $n"; }
done < segments.txt
echo DONE
