# Local models and companion assets

Sizes on disk, checked 2026-11-06 21:52 EET.

## Models

| Name | Size |
| --- | ---: |
| DeepSeek V4.1 Flash IQ2_XS + Engram/metadata | 247.57 GiB |
| Qwen3.8 Flash Next UD-Q5_K_XL | 147.42 GiB |
| Qwen3.8 Flash Next UD-Q4_K_XL | 103.69 GiB |
| GLM-5.3 Flash Maya-S24 IQ2_XXS_S | 88.20 GiB |
| Qwen3.8 Flash Next UD-IQ4_XS-v31 | 87.24 GiB |
| Qwen3.8 Flash Next UD-Q3_K_XL | 83.32 GiB |
| Swift 1.5 Flash Next IQ3_S | 77.99 GiB |
| Qwen3.8 Flash Next UD-IQ3_XXS | 77.88 GiB |
| Qwen3.8 Flash Next IQ3_S | 77.88 GiB |
| Gemma 4 31B INT8 | 32.68 GiB |
| Qwen3.8 27B INT8 | 28.65 GiB |
| Qwen3.8 27B INT8 DFlash2 target | 27.51 GiB |
| Ornith 1.5 35B INT4 | 24.33 GiB |
| Nemotron 3.5 Bolt IQ2 | 20.51 GiB |
| Gemma 4 31B INT4 | 19.47 GiB |
| Gemma 4 26B-A4B EXL3 | 18.86 GiB |
| Ornith 1.5 35B EXL3 | 18.40 GiB |
| Qwen3.6 35B-A3B INT4 | 17.98 GiB |
| qwen3.5:27b — Ollama | 16.22 GiB |
| qwen3.8:27b — Ollama | 15.66 GiB |
| qwen3.8:3090 — Ollama (shared) | 15.66 GiB |
| Qwen3.8-27B-W4A16-AutoRound | 14.99 GiB |
| Qwen3.8 27B INT4 | 14.96 GiB |
| Qwen3.8-27B-W4A16-AutoRound-fast | 14.40 GiB |
| Qwen Image 2.1 BF16 diffusion model | 13.25 GiB |
| Qwen3.8 27B EXL3 | 12.87 GiB |
| Ornith 1.5 9B EXL3 | 6.69 GiB |
| qwen3.5:9b — Ollama | 6.14 GiB |
| **Total — shared files counted once** | **1247.32 GiB** |

## MTP, drafts, heads and other companions

| Name | Size |
| --- | ---: |
| Qwen Image text encoder — Qwen3-VL 8B BF16 | 16.33 GiB |
| DeepSeek DSpark drafter | 7.43 GiB |
| Qwen Flash Next MTP/preparation assets | 6.45 GiB |
| qwen3.8-dflash2-draft | 3.58 GiB |
| qwen3.8-dflash2-draft-w8 | 2.02 GiB |
| Nemotron vision projector | 1.61 GiB |
| qwen3.6-35b-a3b.vllm.128k.2x — model-mtp.safetensors | 1.57 GiB |
| qwen3.8-27b-int4-mtp — model-lmhead-int8.safetensors | 1.20 GiB |
| Qwen3.8-27B-DFlash2-W4A16 | 1.19 GiB |
| Maya vision projector and vocabulary | 1.06 GiB |
| Nemotron LiLiCorr drafter | 0.93 GiB |
| Ollama Qwen3.8 shared vision projector | 0.87 GiB |
| Swift vision projector | 0.85 GiB |
| Qwen Flash Next shared vision projector | 0.85 GiB |
| qwen3.8-27b-int4-mtp — model_extra_tensors.safetensors | 0.79 GiB |
| qwen3.8-27b-int8 — model_mtp.safetensors | 0.79 GiB |
| GLM Flash DFlash2 Q4_K_M draft | 0.65 GiB |
| Qwen Image BF16 VAE | 0.63 GiB |
| Qwen3.8-27B-W4A16-AutoRound — model_extra_tensors.safetensors | 0.60 GiB |
| qwen3.6-35b-a3b.vllm.128k.2x — model-lmhead-int8.safetensors | 0.48 GiB |
| Qwen3.8-27B-W4A16-AutoRound-fast — model_extra_tensors.safetensors | 0.30 GiB |
| Qwen3.8-27B-W4A16-AutoRound — mtp_draft_vocab_ids.pt | 0.00 GiB |
| Qwen3.8-27B-W4A16-AutoRound-fast — mtp_draft_vocab_ids.pt | 0.00 GiB |
| **Total — shared files counted once** | **50.20 GiB** |

**Combined total: 1297.52 GiB.**

Shared HyperQwen files and Ollama weights count once in totals. Heads or MTP
weights embedded inside model shards remain included in the model size; only
separately stored companion files are split out. Incomplete downloads and the
Gemma 8bpw folder without weights are excluded.

## Incomplete downloads — excluded from totals

| Name | Size currently on disk |
| --- | ---: |
| Qwen3.8 Flash Next UD-IQ4_XS — older three-shard version | 67.35 GiB |
