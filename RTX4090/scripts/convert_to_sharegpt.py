"""把 mlx 的 messages JSONL 转成 LLaMA-Factory ShareGPT。

CoT 写成 qwen3 ReasoningTemplate 能识别的 `<think>\\n...\\n</think>\\n\\n`。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # Projects/LLM
SRC = ROOT / "data"
OUT = ROOT / "RTX4090" / "data"
OUT.mkdir(parents=True, exist_ok=True)

for name in ("train", "valid", "test"):
    rows = []
    for line in open(SRC / f"{name}.jsonl", encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        msgs = json.loads(line)["messages"]
        q = msgs[0]["content"].strip()
        a = next(m for m in msgs if m["role"] == "assistant")
        cot = (a.get("reasoning_content") or "").strip()
        ans = (a.get("content") or "").strip()
        gpt = f"<think>\n{cot}\n</think>\n\n{ans}" if cot else ans
        rows.append({"conversations": [
            {"from": "human", "value": q},
            {"from": "gpt", "value": gpt},
        ]})
    with open(OUT / f"{name}.jsonl", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{name}: {len(rows)} 条 -> {OUT / (name + '.jsonl')}")
