"""把 web_security ShareGPT 数据注册进 LLaMA-Factory 的 data/ 目录。

WebUI 的数据集下拉只扫描 LlamaFactory/data/dataset_info.json，所以要把数据
复制进去并合并条目，而不是只放在 /root/websec/data。
"""
import json, os, shutil

SRC = "/root/websec/data"
DST = "/root/LlamaFactory/data/web_security"
INFO = "/root/LlamaFactory/data/dataset_info.json"

os.makedirs(DST, exist_ok=True)
for f in ("train.jsonl", "valid.jsonl", "test.jsonl"):
    shutil.copy(os.path.join(SRC, f), os.path.join(DST, f))

with open(INFO, encoding="utf-8") as fp:
    info = json.load(fp)

for name, fn in (
    ("web_security", "train.jsonl"),
    ("web_security_valid", "valid.jsonl"),
    ("web_security_test", "test.jsonl"),
):
    info[name] = {
        "file_name": f"web_security/{fn}",
        "formatting": "sharegpt",
        "columns": {"messages": "conversations"},
    }

with open(INFO, "w", encoding="utf-8") as fp:
    json.dump(info, fp, ensure_ascii=False, indent=2)

print("installed:", [k for k in info if k.startswith("web_security")])
print("dst:", DST)
