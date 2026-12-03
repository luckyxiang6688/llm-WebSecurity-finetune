# 交付物索引

| 目录 | 内容 | 大小 |
|---|---|---|
| `qwen3-4b-lora-777/` | Qwen3-4B Web 安全 LoRA adapter + 训练指标 | 约 64MB |
| `qwen3-1.7b-lora-777/` | Qwen3-1.7B 容量对照 LoRA adapter + 训练指标 | 约 34MB |

说明：

- 只包含 **LoRA adapter** 与训练指标，不包含基座模型；
- 训练配置、曲线、15 题/三模型对照页统一在 `../configs/` 与 `../logs/`，本目录不重复打包；
- 每个子目录内都有独立 `README.md`、`SHA256SUMS`；
- 仓库为 private，本机无 git-lfs，adapter 以普通文件提交（单文件均低于 100MB）。
