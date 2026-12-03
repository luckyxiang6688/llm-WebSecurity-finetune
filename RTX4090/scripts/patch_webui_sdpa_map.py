"""让 WebUI 的 booster=sdpa 真正传到 flash_attn=sdpa。"""
from pathlib import Path

files = [
    Path("/root/LlamaFactory/src/llamafactory/webui/runner.py"),
    Path("/root/LlamaFactory/src/llamafactory/webui/chatter.py"),
]
old = 'flash_attn="fa2" if get("top.booster") == "flashattn2" else "auto",'
new = ('flash_attn=("fa2" if get("top.booster") == "flashattn2" '
       'else "sdpa" if get("top.booster") == "sdpa" else "auto"),')

for p in files:
    s = p.read_text(encoding="utf-8")
    n = s.count(old)
    if n:
        p.write_text(s.replace(old, new), encoding="utf-8")
        print(f"{p.name}: patched {n}")
    elif new in s:
        print(f"{p.name}: already patched")
    else:
        print(f"{p.name}: pattern not found")
