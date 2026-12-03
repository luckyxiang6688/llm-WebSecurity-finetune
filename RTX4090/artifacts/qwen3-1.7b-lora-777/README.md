# Qwen3-1.7B Web 安全 LoRA — 777 步（容量对照）

> 交付物：LoRA adapter + 训练指标
> 基座模型**不包含**；Adapter 约 33MB。
> 生成日期：2026-12-03

## 概要

| 项 | 值 |
|---|---|
| 基座 | `Qwen/Qwen3-1.7B`（1.73B 参数） |
| 方法 | LoRA，rank 8 / alpha 16 / dropout 0 |
| target | q/k/v/o/gate/up/down（全层） |
| 训练数据 | `web_security` ShareGPT，2,069 条 |
| 轮数 / 步数 | 3 epochs / **777 步** |
| lr / cutoff | 5e-5 / 4096 |
| 精度 / 加速 | bf16 / `sdpa` |
| 最终 eval loss | **1.23054** |
| best checkpoint | 777（1.23054） |
| 耗时 | 48 分 45 秒 |
| 显存峰值 | 约 13.2GB |
| 训练 token | 约 13.9M |

## 与 4B 对照

| 项 | 4B | 1.7B |
|---|---|---|
| 最终 eval | **0.9821** | 1.2305 |
| 训练 loss | 0.9975 | 1.2599 |
| 耗时 | 1h45m56s | **48m45s** |
| 显存 | 18.1GB | **13.2GB** |
| adapter | 64MB | 33MB |

- 4B 的 eval 低 **0.248**（相对低约 25%），容量优势明显；
- 1.7B 到 777 步仍在缓慢下降，没有走平，更像**欠拟合**；
- 同配方、同数据、同有效 batch，差异可归因于模型容量。

## 文件

| 文件 | 说明 | 大小 |
|---|---|---|
| `adapter_model.safetensors` | LoRA 权重 | 33MB |
| `adapter_config.json` | PEFT 配置（base 已改成 `Qwen/Qwen3-1.7B`） | 1KB |
| `train_results.json` / `eval_results.json` | 训练/评估结果 | <1KB |
| `train.log` | 训练日志 | 425KB |
| `trainer_log.jsonl` / `trainer_state.json` | 逐步 loss / 训练状态 | 34KB / 32KB |
| `SHA256SUMS` | 本目录文件校验和 | 1KB |

共享文件（仓库内只保留一份，本目录不重复打包）：

| 文件 | 位置 |
|---|---|
| CLI 训练配置 | `../../configs/train_qwen3_1.7b_lora.yaml` |
| train + eval 曲线 | `../../logs/training_1.7b_combined.png` |
| 单独曲线 | `../../logs/training_1.7b_loss.png`、`../../logs/training_1.7b_eval_loss.png` |
| 1.7B 15 题对照原始输出 | `../../logs/compare_15_1.7b.jsonl` |
| 三模型对照页 / 原始输出 / 截图 | `../../logs/compare_15_3models.html`、`../../logs/compare_15_3models.jsonl`、`../../logs/compare_15_3models_ui.png` |

## 生成对照

15 题（10 领域 + 5 通用），贪心，`max_new=3072`：

| 列 | 平均原始输出 | 平均最终回答 |
|---|---|---|
| 1.7B 基座 | 2,417 字 | 1,501 字 |
| 1.7B 微调 | 2,814 字 | 1,779 字 |

- 15/15 都闭合 `</think>`；
- 1.7B 微调比 1.7B 基座更长、更结构化；
- 三模型对照页：`../../logs/compare_15_3models.html`（4B 基座 / 4B 微调 / 1.7B 微调）。

## 使用

### PEFT

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

base_id = "Qwen/Qwen3-1.7B"
tok = AutoTokenizer.from_pretrained(base_id, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    base_id, dtype="bfloat16", device_map="auto", trust_remote_code=True
)
model = PeftModel.from_pretrained(model, "RTX4090/artifacts/qwen3-1.7b-lora-777")
model.eval()
```

### LLaMA-Factory

```bash
llamafactory-cli chat \
  --model_name_or_path Qwen/Qwen3-1.7B \
  --adapter_name_or_path RTX4090/artifacts/qwen3-1.7b-lora-777 \
  --template qwen3
```

生成参数：`enable_thinking=True`，`max_new_tokens` 建议 3072，贪心解码。

## 不包含

- **基座模型**（约 3.4GB）；
- optimizer / scheduler / 各 step checkpoint（续训留在云端）；
- 原始数据集（在 `../../data/`）。

## Git

- 仓库：<https://github.com/luckyxiang6688/llm-WebSecurity-finetune>（private）；
- 本机没有 git-lfs，33MB 的 `adapter_model.safetensors` 按普通文件提交；
- 基座模型、`mlx-env/`、`runs/`、optimizer/checkpoint 不入库；
- 配置、曲线、对照页统一放在 `../../configs/` 与 `../../logs/`，本目录不再重复。

## 相关记录

- [08-1.7B训练记录.md](../../08-1.7B训练记录.md)
- [09-参数核实.md](../../09-参数核实.md)
