#!/bin/bash
# studio/shoot.sh [scale] [samples] [folder]: renders every photo not already in the folder.
cd "$(dirname "$0")" || exit 1
scale=${1:-1} samples=${2:-160} out=${3:-$PWD/renders}
mkdir -p "$out" screens
todo=()
for n in plinth-1 plinth-2 plinth-3 tern-1 tern-2 tern-3 moonless-1 moonless-2 moonless-3 grist-1 grist-2 grist-3 studio; do [ -s "$out/$n.png" ] || todo+=("$n"); done
[ ${#todo[@]} -eq 0 ] || nice -n 10 blender -b --factory-startup -P scenes.py -- "$out" "$scale" "$samples" "${todo[@]}" 2>&1 | grep --line-buffered -E '^SHOT|FAIL|Error|Traceback|line [0-9]+'
echo "photos: $(ls "$out"/*.png | wc -l) of 13"
