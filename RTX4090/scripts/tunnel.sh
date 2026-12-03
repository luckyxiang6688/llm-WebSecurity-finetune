#!/bin/bash
# 重新建立本机到云端 WebUI 的 7860 转发，并检查连通性
set -euo pipefail

# 优先复用现有 SSH master；没有 master 时新建一条后台连接
ssh -O forward -L 7860:127.0.0.1:7860 compshare 2>/dev/null \
  || ssh -fN -L 7860:127.0.0.1:7860 compshare

curl --noproxy '*' -sS -m 8 -o /dev/null \
  -w "local 7860 http %{http_code}\n" http://127.0.0.1:7860/ \
  || echo "隧道仍未通，检查 ssh compshare 是否可用"
