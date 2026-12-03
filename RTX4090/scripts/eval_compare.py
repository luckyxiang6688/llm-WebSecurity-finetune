"""基座 vs LoRA 微调：同一批题批量生成对照。

用法：
  eval_compare.py --model /root/models/Qwen3-4B \
    --adapter /root/.../train_xxx --prompts prompts.jsonl \
    --out compare.jsonl [--max-new 3072] [--batch-size 4] [--limit 1]
"""
import argparse, json, time, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

def render(tok, question):
    msgs = [{"role": "user", "content": question}]
    try:
        return tok.apply_chat_template(
            msgs, add_generation_prompt=True, tokenize=False, enable_thinking=True
        )
    except TypeError:
        return tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)

def generate_batch(model, tok, questions, max_new, batch_size):
    tok.padding_side = "left"
    outs = []
    total = (len(questions) + batch_size - 1) // batch_size
    for bi in range(total):
        chunk = questions[bi * batch_size:(bi + 1) * batch_size]
        texts = [render(tok, q) for q in chunk]
        inputs = tok(texts, return_tensors="pt", padding=True).to(model.device)
        pos = inputs["attention_mask"].cumsum(-1) - 1
        pos = pos.masked_fill(inputs["attention_mask"] == 0, 1)
        prompt_len = inputs["input_ids"].shape[1]
        t0 = time.time()
        with torch.inference_mode():
            gen = model.generate(
                **inputs,
                position_ids=pos,
                max_new_tokens=max_new,
                do_sample=False,
                pad_token_id=tok.pad_token_id,
                eos_token_id=tok.eos_token_id,
            )
        for j in range(len(chunk)):
            outs.append(tok.decode(gen[j][prompt_len:], skip_special_tokens=True))
        print(f"  batch {bi + 1}/{total} · {len(chunk)} prompts · {time.time() - t0:.0f}s", flush=True)
    return outs

def split_think(s):
    return s.split("</think>", 1)[1].strip() if "</think>" in s else s.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--prompts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-new", type=int, default=3072)
    ap.add_argument("--batch-size", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(args.model, trust_remote_code=True)
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id

    rows = [json.loads(l) for l in open(args.prompts, encoding="utf-8") if l.strip()]
    if args.limit:
        rows = rows[: args.limit]
    questions = [r["question"] for r in rows]

    model = AutoModelForCausalLM.from_pretrained(
        args.model, dtype=torch.bfloat16, device_map="auto", trust_remote_code=True
    )
    model.eval()

    print(f"base: {len(rows)} prompts, batch={args.batch_size}", flush=True)
    base = generate_batch(model, tok, questions, args.max_new, args.batch_size)

    tuned = PeftModel.from_pretrained(model, args.adapter)
    tuned.eval()
    print(f"tuned: {len(rows)} prompts, batch={args.batch_size}", flush=True)
    tuned_outs = generate_batch(tuned, tok, questions, args.max_new, args.batch_size)

    with open(args.out, "w", encoding="utf-8") as f:
        for r, b, t in zip(rows, base, tuned_outs):
            f.write(json.dumps({
                **r,
                "base_output": b,
                "base_answer": split_think(b),
                "tuned_output": t,
                "tuned_answer": split_think(t),
            }, ensure_ascii=False) + "\n")
            f.flush()

    print("DONE", args.out, flush=True)

if __name__ == "__main__":
    main()
