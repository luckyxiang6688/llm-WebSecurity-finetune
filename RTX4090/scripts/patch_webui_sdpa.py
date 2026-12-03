"""给 WebUI 的「加速方式」下拉加上 sdpa（后端 AttentionFunction 已支持）。"""
from pathlib import Path

p = Path("/root/LlamaFactory/src/llamafactory/webui/components/top.py")
s = p.read_text(encoding="utf-8")
old = 'choices=["auto", "flashattn2", "unsloth", "liger_kernel"]'
new = 'choices=["auto", "sdpa", "flashattn2", "unsloth", "liger_kernel"]'

if new in s:
    print("already patched")
elif old in s:
    p.write_text(s.replace(old, new, 1), encoding="utf-8")
    print("patched")
else:
    raise SystemExit("pattern not found")
