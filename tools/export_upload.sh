#!/bin/bash
# Make the copy to POST on TikTok / Instagram from a finished master (any size, usually the 4K render).
#
# Why: both apps play Reels/TikToks at 1080x1920 and re-compress every upload. A 4K file squeezed to ~55 MB
# (5 Mbps for 4x the pixels) is already starved before they re-compress it, and the apps also scale it down,
# so it comes out soft and blocky. A 1080x1920 file at ~9 Mbps carries about 4x the detail per pixel, needs no
# rescaling on their side, and stays under ~95 MB so the Claude app can still download it.
# Colour: converted to BT.709 and tagged, so the apps don't guess the colours wrong.
#
# usage: tools/export_upload.sh MASTER.mp4 OUT.mp4 [video_kbps=8500] [in_matrix=bt709]
#        in_matrix=bt601 for masters rendered before tools/editor.py tagged BT.709 (ep18 and earlier)
set -euo pipefail
in=$1; out=$2; kbps=${3:-8500}; inm=${4:-bt709}
log=$(mktemp -d)/pass
vf="scale=1080:1920:flags=lanczos:in_color_matrix=$inm:out_color_matrix=bt709:out_range=tv"
common=(-c:v libx264 -preset slow -profile:v high -level 4.2 -b:v ${kbps}k -maxrate $((kbps * 3 / 2))k -bufsize $((kbps * 2))k
        -r 30 -g 60 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv)
ffmpeg -y -v error -i "$in" -vf "$vf" "${common[@]}" -pass 1 -passlogfile "$log" -an -f mp4 /dev/null
ffmpeg -y -v error -i "$in" -vf "$vf" "${common[@]}" -pass 2 -passlogfile "$log" \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -movflags +faststart "$out"
rm -rf "$(dirname "$log")"
ls -la "$out"
