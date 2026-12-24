#!/bin/bash
set -eu
if (( $# == 0 )); then echo "Supply at least one GPU index" >&2; exit 2; fi
gpus=("$@")
scenes=(build/*@2)
for i in "${!gpus[@]}"; do
 (
 export CUDA_VISIBLE_DEVICES=${gpus[i]}
 for ((j=i;j<${#scenes[@]};j+=${#gpus[@]})); do
    src=${scenes[j]}
    blender -b -t 5 --python-exit-code 1 -P light.py -- "$src" >"$src-light.log" 2>&1
    echo "$src"
 done
 ) &
 pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
