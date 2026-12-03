#!/bin/bash
set -euo pipefail
PY=/usr/local/miniconda3/envs/py312/bin/python
cd /root/websec

$PY scripts/merge_lora.py \
  --base /root/models/Qwen3-4B \
  --adapter /root/LlamaFactory/saves/Qwen3-4B-Base/lora/train_2026-12-03-09-39-49 \
  --out /root/merged/Qwen3-4B-websec

$PY scripts/merge_lora.py \
  --base /root/models/Qwen3-1.7B \
  --adapter /root/LlamaFactory/saves/Qwen3-1.7B-Base/lora/run01 \
  --out /root/merged/Qwen3-1.7B-websec

echo MERGE_ALL_DONE
