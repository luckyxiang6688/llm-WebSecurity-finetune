#!/bin/bash
# run02 实际启动命令（LLaMA-Factory WebUI 的「预览命令」）
# 云端工作目录：/root/LlamaFactory
# 开始时间：2026-12-03 09:46
cd /root/LlamaFactory

llamafactory-cli train \
  --stage sft \
  --do_train True \
  --model_name_or_path /root/models/Qwen3-4B \
  --preprocessing_num_workers 16 \
  --finetuning_type lora \
  --template qwen3 \
  --flash_attn sdpa \
  --dataset_dir data \
  --dataset web_security \
  --cutoff_len 4096 \
  --learning_rate 5e-05 \
  --num_train_epochs 3.0 \
  --max_samples 100000 \
  --seed 42 \
  --per_device_train_batch_size 1 \
  --gradient_accumulation_steps 8 \
  --lr_scheduler_type cosine \
  --max_grad_norm 1.0 \
  --logging_steps 5 \
  --save_steps 50 \
  --warmup_steps 0 \
  --packing False \
  --enable_thinking True \
  --report_to none \
  --output_dir saves/Qwen3-4B-Base/lora/train_2026-12-03-09-39-49 \
  --bf16 True \
  --plot_loss True \
  --trust_remote_code True \
  --ddp_timeout 180000000 \
  --include_num_input_tokens_seen True \
  --optim adamw_torch \
  --lora_rank 8 \
  --lora_alpha 16 \
  --lora_dropout 0 \
  --lora_target all \
  --val_size 0.1 \
  --eval_strategy steps \
  --eval_steps 50 \
  --per_device_eval_batch_size 1
