"""读 LLaMA-Factory 的 trainer_log.jsonl，每 N 步输出一行；训练进程退出时结束。

用法：watch_trainer_log.py <trainer_log.jsonl> <every> <train_pid> [start_after]
- eval 行没有 loss 字段，单独输出 eval_loss；
- start_after 用于重启监控时跳过已报过的步，避免重复。
"""
import json, os, sys, time

path = sys.argv[1]
every = int(sys.argv[2]) if len(sys.argv) > 2 else 50
pid = int(sys.argv[3]) if len(sys.argv) > 3 else 0
start_after = int(sys.argv[4]) if len(sys.argv) > 4 else -1
seen = 0

while True:
    try:
        lines = open(path, encoding="utf-8").read().splitlines()
    except FileNotFoundError:
        time.sleep(2)
        continue

    for line in lines[seen:]:
        seen += 1
        try:
            d = json.loads(line)
        except Exception:
            continue

        step = d.get("current_steps")
        total = d.get("total_steps")
        if not step or not total or step <= start_after:
            continue

        loss = d.get("loss")
        eval_loss = d.get("eval_loss")
        if loss is None and eval_loss is None:
            continue
        if step % every != 0 and step != total:
            continue

        if eval_loss is not None:
            print(
                f"step {step}/{total} · eval_loss {eval_loss:.4f} · "
                f"剩余 {d.get('remaining_time')}",
                flush=True,
            )
        else:
            lr = d.get("lr") or 0.0
            epoch = d.get("epoch") or 0.0
            print(
                f"step {step}/{total} · loss {loss:.4f} · lr {lr:.2e} · "
                f"epoch {epoch:.2f} · 剩余 {d.get('remaining_time')}",
                flush=True,
            )

    if pid and not os.path.exists(f"/proc/{pid}"):
        print("训练进程已退出", flush=True)
        sys.exit(0)

    time.sleep(5)
