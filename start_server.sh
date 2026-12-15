#!/usr/bin/env bash
# Cantonese ASR service via llama.cpp (Metal GPU, all layers offloaded)
cd "$(dirname "$0")"
exec llama-server \
  -m models/Qwen3-ASR-1.7B-Cantonese-HK.Q6_K_H.gguf \
  --mmproj models/Qwen3-ASR-1.7B-Cantonese-HK.mmproj-Q8_0.gguf \
  --host 127.0.0.1 --port 8180 -c 4096 -np 1 \
  -ngl 99 "$@"
