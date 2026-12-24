#!/bin/bash
set -eu
mkdir -p build/materials
while read -r digest path; do
    if echo "$digest  $path" | sha256sum --check --status 2>/dev/null; then continue; fi
    id=$(basename "$path" .jpg)
    curl -fsSL --retry 2 --max-time 60 -A NewRL-Archviz/1.0 "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/$id/${id}_diff_1k.jpg" -o "$path.part"
    echo "$digest  $path.part" | sha256sum --check
    mv "$path.part" "$path"
done < materials.sha256
sha256sum --check materials.sha256
