# Qwen3-4B Web 安全 LoRA — 777 步

> 交付物：LoRA adapter + 训练指标 + 15 题对照
> 基座模型**不包含**在本目录；Adapter 约 63MB。
> 生成日期：2026-12-03

## 概要

| 项 | 值 |
|---|---|
| 基座 | `Qwen/Qwen3-4B`（4.02B 参数） |
| 方法 | LoRA，rank 8 / alpha 16 / dropout 0 |
| target | q/k/v/o/gate/up/down（全层） |
| 训练数据 | `web_security` ShareGPT，2,069 条（原 2,299 × 0.9） |
| 轮数 / 步数 | 3 epochs / **777 步** |
| lr / cutoff | 5e-5 / 4096 |
| 精度 / 加速 | bf16 / `sdpa` |
| 最终 eval loss | **0.9821** |
| best checkpoint | 750（0.9820）与 777 并列，差异在噪声内 |
| 耗时 | 1 小时 45 分 56 秒 |
| 显存峰值 | 18.1GB |
| 训练 token | 13,934,856 |

## 文件

| 文件 | 说明 | 大小 |
|---|---|---|
| `adapter_model.safetensors` | LoRA 权重 | 63MB |
| `adapter_config.json` | PEFT 配置（base 已改成 `Qwen/Qwen3-4B`） | 1KB |
| `train_results.json` / `eval_results.json` | 训练/评估结果 | <1KB |
| `trainer_log.jsonl` / `trainer_state.json` | 逐步 loss / 训练状态 | 42KB / 51KB |
| `running_log.txt` | 训练器日志 | 71KB |
| `SHA256SUMS` | 本目录文件校验和 | 1KB |

共享文件（仓库内只保留一份，本目录不重复打包）：

| 文件 | 位置 |
|---|---|
| 实际训练参数 | `../../configs/run02_training_args.yaml` |
| train + eval 曲线 | `../../logs/training_4b_combined.png` |
| 单独曲线 | `../../logs/training_4b_loss.png`、`../../logs/training_4b_eval_loss.png` |
| 15 题对照页 / 原始输出 / 截图 | `../../logs/compare_15.html`、`../../logs/compare_15.jsonl`、`../../logs/compare_15_ui.png` |

## 使用

### PEFT（推荐）

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

base_id = "Qwen/Qwen3-4B"
tok = AutoTokenizer.from_pretrained(base_id, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    base_id, dtype="bfloat16", device_map="auto", trust_remote_code=True
)
model = PeftModel.from_pretrained(model, "RTX4090/artifacts/qwen3-4b-lora-777")
model.eval()
```

- `adapter_config.json` 的 `base_model_name_or_path` 已改成 `Qwen/Qwen3-4B`，方便移植；
  如果你本地基座路径不同，直接把它传给 `from_pretrained` 即可。
- 生成时用 Qwen3 chat template，`enable_thinking=True`，`max_new_tokens` 建议 3072；
  贪心解码（`do_sample=False`）可复现。

### LLaMA-Factory

```bash
llamafactory-cli chat \
  --model_name_or_path Qwen/Qwen3-4B \
  --adapter_name_or_path RTX4090/artifacts/qwen3-4b-lora-777 \
  --template qwen3
```

## 评估结论

- eval loss 从 1.0792（step 50）降到 0.9821（step 777）；
- 600 后基本走平，train 继续降、eval 不降，属早期过拟合趋势；
- 15 题对照：
  - 基座平均原始输出 2,566 字 / 最终回答 1,510 字；
  - 微调平均 2,920 / 1,822 字；
  - 15/15 都闭合 `</think>`；
  - 领域题更结构化、术语更密；5 道通用题均正确，没有明显退化。

## 不包含

- **基座模型**（8GB，需自行下载 `Qwen/Qwen3-4B`）；
- `optimizer.pt` / `scheduler.pt` / 各 step checkpoint（续训需要，留在云端）；
- 原始数据集（在 `../../data/`）；
- checkpoint-750（与 777 并列；如需可另行导出）。

## Git

- 仓库：<https://github.com/luckyxiang6688/llm-WebSecurity-finetune>（private）；
- 本机没有 git-lfs，63MB 的 `adapter_model.safetensors` 按普通文件提交，低于 GitHub 100MB 单文件硬限；
- 基座模型、`mlx-env/`、`runs/`、optimizer/checkpoint 不入库；
- 配置、曲线、对照页统一放在 `../../configs/` 与 `../../logs/`，本目录不再重复。

## 相关记录

- [04-训练记录.md](../../04-训练记录.md)
- [07-评估对照.md](../../07-评估对照.md)
- [09-参数核实.md](../../09-参数核实.md)
