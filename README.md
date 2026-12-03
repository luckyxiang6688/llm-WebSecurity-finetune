# llm-WebSecurity-finetune

Qwen3 Web 安全领域 LoRA 微调实验：Qwen3-4B 与 Qwen3-1.7B 使用同一份数据、同一套配方做容量对照。

> 私有仓库，只存放材料与 LoRA adapter；基座模型、合并模型、optimizer/checkpoint 不入库。

## 结果

| 模型 | 步数 | eval loss | train loss | 耗时 | 显存峰值 |
|---|---|---|---|---|---|
| Qwen3-4B | 777 | **0.9821** | 0.9975 | 1h45m56s | 18.1GB |
| Qwen3-1.7B | 777 | 1.2305 | 1.2599 | 48m45s | 13.2GB |

结论：4B 明显更好，答案更贴训练数据、少臆造；1.7B 到 777 步仍在下降，偏欠拟合。裁判为 **DeepSeek-v4.1-flash-1007**（AI 评审，非人工专家）；15 题对照与三模型对照页在 [`RTX4090/logs/`](RTX4090/logs/)，详细判断见 [`11-模型对比结论.md`](RTX4090/11-模型对比结论.md)。

## 训练曲线

| Qwen3-4B（777 步） | Qwen3-1.7B（777 步） |
|---|---|
| ![Qwen3-4B train/eval loss](RTX4090/logs/training_4b_combined.png) | ![Qwen3-1.7B train/eval loss](RTX4090/logs/training_1.7b_combined.png) |
| 最终 eval loss **0.9821** | 最终 eval loss **1.2305** |

## 15 题内容对照

### 4B 基座 vs 4B 微调

同一道 `test-01`（代码注入 + 供应链攻击），左侧基座、右侧微调：

![4B 基座 vs 4B 微调](RTX4090/logs/compare_15_ui.png)

### 三模型并排

4B 基座 / 4B 微调 / 1.7B 微调，同一题、同一输入：

![三模型对照](RTX4090/logs/compare_15_3models_ui.png)

## 仓库结构

```text
.
├── README.md                  # 本文件
└── RTX4090/
    ├── 00-阶段总览.md          # 先看这里：前/中/后/评估
    ├── 01-环境配置.md
    ├── 02-数据转换.md
    ├── 03-训练配置.md
    ├── 04-训练记录.md
    ├── 05-显存分析.md
    ├── 07-评估对照.md
    ├── 08-1.7B训练记录.md
    ├── 09-参数核实.md
    ├── 10-模型交付.md
    ├── 11-模型对比结论.md
    ├── configs/               # LLaMA-Factory 训练配置（唯一副本）
    ├── data/                  # ShareGPT train/valid/test
    ├── scripts/               # 转换/训练/评估/合并脚本
    ├── logs/                  # 训练日志、曲线、15 题/三模型对照页（唯一副本）
    └── artifacts/             # LoRA adapter + 训练指标
```

`06-讨论记录.md` 是本地讨论稿，不推送；因此不在上面的结构里。

## 数据与配方

- 数据：2,299 train / 287 valid / 288 test，ShareGPT；CoT 写在 `<think>...</think>`；
- 模板：`qwen3`；LoRA rank 8 / alpha 16 / all linear targets；bf16，不量化；
- 3 epochs，cutoff 4096，lr 5e-5 cosine，batch 1 × grad accum 8，`sdpa`；
- 4B 峰值 18.1GB，1.7B 约 13.2GB，均在 RTX 4090 24GB 上完成。

## 快速使用

Adapter 需要自行下载基座：

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel

base = "Qwen/Qwen3-4B"
tok = AutoTokenizer.from_pretrained(base, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    base, dtype="bfloat16", device_map="auto", trust_remote_code=True
)
model = PeftModel.from_pretrained(model, "RTX4090/artifacts/qwen3-4b-lora-777")
model.eval()
```

生成参数：`qwen3` chat template，`enable_thinking=True`，`max_new_tokens=3072`，贪心解码可复现。

LLaMA-Factory 复现：配置在 [`RTX4090/configs/`](RTX4090/configs/)，参数说明见 [`03-训练配置.md`](RTX4090/03-训练配置.md)。

## 文档

| 阶段 | 文档 |
|---|---|
| 总览 | [00-阶段总览](RTX4090/00-阶段总览.md) |
| 前：准备 | [01-环境配置](RTX4090/01-环境配置.md) · [02-数据转换](RTX4090/02-数据转换.md) · [03-训练配置](RTX4090/03-训练配置.md) |
| 中：训练 | [04-训练记录](RTX4090/04-训练记录.md) · [05-显存分析](RTX4090/05-显存分析.md) · [08-1.7B训练记录](RTX4090/08-1.7B训练记录.md) · [09-参数核实](RTX4090/09-参数核实.md) |
| 后：交付 | [10-模型交付](RTX4090/10-模型交付.md) |
| 评估 | [07-评估对照](RTX4090/07-评估对照.md) · [11-模型对比结论](RTX4090/11-模型对比结论.md) |

## 收录边界

- 入库：文档、配置、数据、脚本、日志、曲线、对照页、LoRA adapter；
- 不入库：`models/`（基座/合并模型）、`mlx-env/`、`runs/`、`adapters/`、optimizer/checkpoint；
- `RTX4090/06-讨论记录.md` 只留本地；
- 配置、曲线、对照页在 `configs/` 与 `logs/` 各保留一份，`artifacts/` 不重复打包；
- 本机无 git-lfs，adapter 以普通文件提交（63MB / 33MB，均低于 GitHub 100MB 单文件硬限）。

## 环境

RTX 4090 24GB，Ubuntu 22.04，Python 3.12，PyTorch 2.13，LLaMA-Factory 0.9.6.dev0。完整安装与踩坑见 [`01-环境配置.md`](RTX4090/01-环境配置.md)。
