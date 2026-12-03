#!/bin/bash
# 启动 LLaMA-Factory WebUI，监听 0.0.0.0:7860（使用镜像自带 py312 环境）
set -euo pipefail
source /usr/local/miniconda3/etc/profile.d/conda.sh
conda activate py312
cd /root/LlamaFactory

export GRADIO_SERVER_NAME=0.0.0.0
export GRADIO_SERVER_PORT=7860
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True

nohup /usr/local/miniconda3/envs/py312/bin/llamafactory-cli webui \
  > /root/websec/logs/webui.log 2>&1 &
echo $! > /root/websec/webui.pid
sleep 6

echo "PID=$(cat /root/websec/webui.pid)"
ss -ltnp 2>/dev/null | grep 7860 || echo "7860 未监听"
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://127.0.0.1:7860 || true
tail -8 /root/websec/logs/webui.log
