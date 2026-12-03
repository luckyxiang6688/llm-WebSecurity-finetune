"""把 1.7B 的对照结果并入 4B 的 JSONL，生成三模型对照数据。

用法：
  merge_compare.py --base4b compare_15.jsonl --model17 compare_15_1.7b.jsonl \
    --out compare_15_3models.jsonl
"""
import argparse, json

def load(path):
    return {r["id"]: r for r in (json.loads(l) for l in open(path, encoding="utf-8") if l.strip())}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base4b", required=True)
    ap.add_argument("--model17", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    rows4 = load(args.base4b)
    rows17 = load(args.model17)
    out = []
    missing = []
    for rid, r in rows4.items():
        m = rows17.get(rid)
        if not m:
            missing.append(rid)
            continue
        out.append({
            "id": r["id"],
            "type": r["type"],
            "question": r["question"],
            "base_output": r["base_output"],
            "base_answer": r["base_answer"],
            "tuned_output": r["tuned_output"],
            "tuned_answer": r["tuned_answer"],
            "tuned17_output": m["tuned_output"],
            "tuned17_answer": m["tuned_answer"],
        })

    with open(args.out, "w", encoding="utf-8") as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"{args.out}: {len(out)} 行；缺失 {len(missing)}：{missing}")

if __name__ == "__main__":
    main()
