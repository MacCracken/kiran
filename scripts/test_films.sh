#!/usr/bin/env bash
# Makes the films in tests/media with ffmpeg: its own test picture, sines and noise. They are in the repository, so this is
# only needed to change them; another version of ffmpeg writes other bytes.
set -euo pipefail
cd "$(dirname "$0")/../tests/media"
picture=(-f lavfi -i testsrc=size=32x32:rate=10)
video=(-pix_fmt yuv420p -c:v libx264 -preset veryslow -crf 40)
plain=(-fflags +bitexact -flags:v +bitexact -flags:a +bitexact -map_metadata -1)
stereo='aevalsrc=0.25*sin(2*PI*440*t)|0.25*sin(2*PI*1000*t+1)'
film() { ffmpeg -v error -y "$@" </dev/null; }
# Without noise bands (PNS), so that the sound can be held against what shravan makes of a film as a whole.
aac=(-c:a aac -aac_pns 0)

film "${picture[@]}" -f lavfi -i "$stereo:s=48000" -t 1.5 "${video[@]}" "${aac[@]}" -b:a 64k "${plain[@]}" film.mp4
# Another rate, and its table in front.
film "${picture[@]}" -f lavfi -i "$stereo:s=44100" -t 1 "${video[@]}" "${aac[@]}" -b:a 64k "${plain[@]}" -movflags +faststart film_44100.mp4
film "${picture[@]}" -f lavfi -i "aevalsrc=0.25*sin(2*PI*440*t):s=48000" -t 0.5 "${video[@]}" -c:a alac "${plain[@]}" film_alac.mov
# Sound that begins a quarter of a second after the picture.
film "${picture[@]}" -itsoffset 0.25 -f lavfi -i "aevalsrc=0.25*sin(2*PI*440*t):s=48000:d=0.5" -t 1 "${video[@]}" "${aac[@]}" -b:a 48k "${plain[@]}" film_late.mp4
film "${picture[@]}" -f lavfi -i "aevalsrc=0.3*sin(2*PI*300*t)|0.3*sin(2*PI*500*t)|0.3*sin(2*PI*700*t)|0.3*sin(2*PI*60*t)|0.3*sin(2*PI*900*t)|0.3*sin(2*PI*1100*t):c=5.1:s=48000" \
    -t 0.4 "${video[@]}" "${aac[@]}" -b:a 160k "${plain[@]}" film_six.mp4
# With noise bands.
film "${picture[@]}" -f lavfi -i "anoisesrc=r=48000:a=0.2:seed=1:d=1" -t 1 "${video[@]}" -c:a aac -b:a 24k "${plain[@]}" film_noise.mp4
# No sound, sound that shravan doesn't read in a film, and a film of a kind that nobody here reads.
film "${picture[@]}" -t 0.5 "${video[@]}" "${plain[@]}" film_silent.mp4
film "${picture[@]}" -f lavfi -i "$stereo:s=48000" -t 0.5 "${video[@]}" -c:a libopus -b:a 32k "${plain[@]}" film_opus.mp4
film "${picture[@]}" -f lavfi -i "$stereo:s=48000" -t 0.3 -pix_fmt yuv420p -c:v libvpx-vp9 -c:a libopus -b:a 32k "${plain[@]}" film.webm
