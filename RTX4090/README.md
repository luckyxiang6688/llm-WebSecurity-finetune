# RTX 4090 云端微调记录

> 开始：2026-12-03
> 目的：在 RTX 4090 24GB 云实例上用 PyTorch + LLaMA-Factory 做 Web 安全领域 LoRA/QLoRA，替代 Mac 上受容量和速度限制的 mlx-lm 训练。
> 仓库：<https://github.com/luckyxiang6688/llm-WebSecurity-finetune>（private）。`06-讨论记录.md` 只留本地；基座/合并模型不入库。

## 实例

| 项 | 值 |
|---|---|
| 平台 | Compshare（compshare.cn） |
| GPU | NVIDIA RTX 4090，24,564 MiB，compute 8.9 |
| 驱动 / 系统 CUDA | 610.57.04 / CUDA 13.2 |
| CPU / 内存 | 16C / 64GB |
| 系统盘 | 50GB overlay，约 49GB 可用 |
| 镜像 | `cuda132_torch2130_py312`（Ubuntu 22.04） |
| 计费 | 按量 ¥2.35/h，关机不收费 |

## 连接

本机 `~/.ssh/config` 已配置别名，密钥登录 + 连接复用：

```bash
ssh compshare
```

- 私钥：`~/.ssh/id_ed25519_compshare`
- ControlMaster：`~/.ssh/cm-%r@%h:%p`，`ControlPersist 30m`
- 密码不写入任何文件；只用过一次装公钥。

## WebUI

云端 WebUI 已启动在 `0.0.0.0:7860`（Gradio，内部 `127.0.0.1:7860` 返回 200）。平台外网映射不可用时，用本机隧道：

```bash
ssh -fN -L 7860:127.0.0.1:7860 compshare
```

浏览器打开 <http://127.0.0.1:7860>。隧道挂在 SSH master 上，master 重连后转发会丢；恢复用：

```bash
bash RTX4090/scripts/tunnel.sh
```

它会优先复用现有 master 加转发，没有 master 就新建，并检查本地 7860 是否返回 200。

## 当前环境事实

| 项 | 值 |
|---|---|
| conda | `/usr/local/miniconda3`，base Python 3.13.5 |
| 业务环境 | `/usr/local/miniconda3/envs/py312`，Python 3.12.11 |
| PyTorch | **2.13.0+cu132**，CUDA 可用，识别 4090 |
| pip 源 | 清华镜像 |
| git | 已安装 2.34.1（镜像原本没有） |
| LLaMA-Factory | ✅ 0.9.6.dev0（py312） |
| 模型 | 未下载 |

> 非交互 SSH 不加载 conda，`python` 不在 PATH。统一用绝对路径
> `/usr/local/miniconda3/envs/py312/bin/python`，或先
> `source /usr/local/miniconda3/etc/profile.d/conda.sh && conda activate py312`。

## 方案

- 框架：LLaMA-Factory（PyTorch + PEFT/TRL）
- **当前唯一目标**：Qwen3-4B + LoRA bf16（不量化），3 epochs，WebUI 操作
- 8B：未决定，等 4B 结果后再议；不提前准备 QLoRA/8B 配置
- 数据：本地 `data/*.jsonl` → ShareGPT（CoT 放进 `<think>…</think>`）
- 训练：cutoff 4096，bf16，gradient checkpointing

## 目录

| 路径 | 内容 |
|---|---|
| `00-阶段总览.md` | **先看这里**：前/中/后/评估材料、git 上传清单、缺口 |
| `01-环境配置.md` | SSH、Python/torch、LLaMA-Factory 安装、坑 |
| `02-数据转换.md` | messages → ShareGPT、dataset_info |
| `03-训练配置.md` | 4B bf16 LoRA 参数、模板选择、实际命令 |
| `04-训练记录.md` | 尝试 1 OOM、尝试 2 配置、加速方式、结果 |
| `05-显存分析.md` | 当前显存分布、激活值估算、liger_kernel 评估 |
| `06-讨论记录.md` | 本轮咨询 Q&A：模型/数据/模板/显存/加速/评估/停止（**本地保留，不入库**） |
| `07-评估对照.md` | 15 题基座 vs 微调：统计、观察、多模型对照界面 |
| `08-1.7B训练记录.md` | 1.7B 容量对照：配置、与 4B 对齐、OOM 处理、结果 |
| `09-参数核实.md` | 4B vs 1.7B 实际参数逐项核对（含 GC/enable_thinking 陷阱） |
| `10-模型交付.md` | 2 个基座 + 2 个合并模型的路径、大小、合并方法、传输 |
| `11-模型对比结论.md` | 4B vs 1.7B 微调：指标、通用题、领域题例子、结论 |
| `artifacts/` | 交付物：4B/1.7B LoRA adapter、训练指标（配置/曲线/对照页不重复打包） |
| `scripts/` | 转换/安装/监控/补丁/对照页脚本 |
| `data/` | 转换后的 ShareGPT 数据 |
| `configs/` | dataset_info.json、4B/1.7B 训练配置（唯一副本） |
| `logs/` | 云端训练日志、曲线、15 题/三模型对照页（唯一副本） |

## 与 Mac run 的关系

Mac 上的 run02（0.6B 全层，3 epochs）在 step 390 左右被手动停止，检查点保留在
`runs/2026-12-03_run02/adapter/`（step 200）。云端这一轮是独立实验，不继承 Mac 的
adapter；结果也不与 MLX 逐位可比，但数据与超参可对照。
