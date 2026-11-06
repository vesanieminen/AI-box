# Local AI model inventory

Snapshot: **2026-11-06**, measured directly from the installed files.

## Machine and reading this inventory

- CPU: AMD Ryzen 7 5800X, 8 cores / 16 threads.
- RAM: 128 GB installed.
- GPUs: two NVIDIA RTX 3090 cards, 24 GiB VRAM each.
- Storage: two Samsung 970 EVO Plus 2 TB NVMe SSDs; second SSD mounted at `/mnt/data`.
- Model API and browser access are managed through llama-swap on port 8000.
- `~` means the owning user's home directory; paths omit the personal username for sharing.

Sizes are **logical model-file bytes**, with decimal GB and binary GiB shown.
1 GB = 1,000,000,000 bytes; 1 GiB = 1,073,741,824 bytes. These are disk sizes,
not RAM/VRAM requirements. Main tables include model weights and the companion
files explicitly named in each row. Small tokenizer/configuration files, runtime
binaries, Docker images, download caches and conversation state are excluded,
except the explicitly labelled MTP preparation directory. Therefore some figures
differ slightly from older inventories that measured entire directories.

File presence and size do not by themselves prove completeness, integrity,
runtime compatibility or inference quality. No full-file checksum sweep or model
load was performed for this report. Provenance records retain pinned hashes and
prior validation; configured routes below do not imply each model was retested.

## Text and multimodal models, companions and image-generation components

| Model / component | Purpose / format | Bytes | GB | GiB | Location |
| --- | --- | --- | --- | --- | --- |
| Qwen3.8 Flash Next IQ3_S | Strata GGUF | 83,617,662,656 | 83.618 | 77.875 | `~/.local/share/strata/models/IQ3_S` |
| Qwen Flash Next shared vision projector | Shared vision companion | 907,543,008 | 0.908 | 0.845 | `~/.local/share/strata/models` |
| Qwen3.8 Flash Next UD-Q4_K_XL | Strata GGUF | 111,334,654,784 | 111.335 | 103.688 | `~/.local/share/strata-unsloth/models/UD-Q4_K_XL` |
| Qwen3.8 Flash Next UD-Q5_K_XL | Strata GGUF | 158,286,406,650 | 158.286 | 147.416 | `~/.local/share/strata-unsloth/models/UD-Q5_K_XL` |
| Swift 1.5 Flash Next IQ3_S + vision | Strata GGUF | 84,651,280,640 | 84.651 | 78.838 | `~/.local/share/strata-swift/models/IQ3_S` |
| Qwen3.8 Flash Next UD-IQ3_XXS | Strata GGUF; second SSD | 83,626,438,426 | 83.626 | 77.883 | `/mnt/data/models/strata-unsloth/UD-IQ3_XXS` |
| Qwen3.8 Flash Next UD-Q3_K_XL | Strata GGUF; second SSD | 89,464,948,506 | 89.465 | 83.321 | `/mnt/data/models/strata-unsloth/UD-Q3_K_XL` |
| Qwen3.8 Flash Next UD-IQ4_XS-v31 | Strata GGUF; second SSD | 93,672,359,738 | 93.672 | 87.239 | `/mnt/data/models/strata-unsloth/UD-IQ4_XS-v31` |
| DeepSeek V4.1 Flash IQ2_XS main shards | Strata GGUF | 155,225,824,256 | 155.226 | 144.565 | `~/.local/share/strata-deepseek/models/deepseek-v4.1-flash-IST-DAS-2.25bpw` |
| DeepSeek Engram, DSpark and metadata | Shared model assets | 118,577,985,645 | 118.578 | 110.434 | `~/.local/share/strata-deepseek/models/deepseek-v4.1-flash-shared` |
| GLM-5.3 Flash Maya-S24 IQ2_XXS_S + vision/vocabulary | Project Maya GGUF | 95,839,150,048 | 95.839 | 89.257 | `~/.local/share/project-maya/models/Maya-S24` |
| Nemotron 3.5 Bolt IQ2 + vision/LiLiCorr | llama.cpp GGUF | 24,750,261,824 | 24.750 | 23.050 | `~/.local/share/llama.cpp/models/nemotron-bolt` |
| gemma-4-26b-a4b.tabbyapi.64k | vLLM / TabbyAPI / SGLang checkpoint | 20,246,616,439 | 20.247 | 18.856 | `~/.local/share/vllm/models/gemma-4-26b-a4b.tabbyapi.64k` |
| gemma-4-31b-int4-tp2 | vLLM / TabbyAPI / SGLang checkpoint | 20,904,437,816 | 20.904 | 19.469 | `~/.local/share/vllm/models/gemma-4-31b-int4-tp2` |
| gemma-4-31b-int8-tp2 | vLLM / TabbyAPI / SGLang checkpoint | 35,090,140,728 | 35.090 | 32.680 | `~/.local/share/vllm/models/gemma-4-31b-int8-tp2` |
| Qwen3.8-27B-DFlash2-W4A16 | Companion draft | 1,280,633,960 | 1.281 | 1.193 | `~/.local/share/vllm/models/hyperqwen/Qwen3.8-27B-DFlash2-W4A16` |
| Qwen3.8-27B-W4A16-AutoRound | HyperQwen prepared model | 16,745,000,738 | 16.745 | 15.595 | `~/.local/share/vllm/models/hyperqwen/Qwen3.8-27B-W4A16-AutoRound` |
| Qwen3.8-27B-W4A16-AutoRound-fast | HyperQwen prepared model | 15,792,107,205 | 15.792 | 14.708 | `~/.local/share/vllm/models/hyperqwen/Qwen3.8-27B-W4A16-AutoRound-fast` |
| ornith-1.5-35b-a3b.tabbyapi.128k | vLLM / TabbyAPI / SGLang checkpoint | 19,756,957,565 | 19.757 | 18.400 | `~/.local/share/vllm/models/ornith-1.5-35b-a3b.tabbyapi.128k` |
| ornith-1.5-35b-int4-tp2 | vLLM / TabbyAPI / SGLang checkpoint | 26,119,861,184 | 26.120 | 24.326 | `~/.local/share/vllm/models/ornith-1.5-35b-int4-tp2` |
| ornith-1.5-9b.tabbyapi.128k | vLLM / TabbyAPI / SGLang checkpoint | 7,185,596,558 | 7.186 | 6.692 | `~/.local/share/vllm/models/ornith-1.5-9b.tabbyapi.128k` |
| qwen3.6-35b-a3b.vllm.128k.2x | vLLM / TabbyAPI / SGLang checkpoint | 21,515,725,848 | 21.516 | 20.038 | `~/.local/share/vllm/models/qwen3.6-35b-a3b.vllm.128k.2x` |
| qwen3.8-27b-int4-mtp | vLLM / TabbyAPI / SGLang checkpoint | 18,201,247,440 | 18.201 | 16.951 | `~/.local/share/vllm/models/qwen3.8-27b-int4-mtp` |
| qwen3.8-27b-int8 | vLLM / TabbyAPI / SGLang checkpoint | 31,616,262,888 | 31.616 | 29.445 | `~/.local/share/vllm/models/qwen3.8-27b-int8` |
| qwen3.8-27b-int8-dflash2 | vLLM / TabbyAPI / SGLang checkpoint | 29,535,195,512 | 29.535 | 27.507 | `~/.local/share/vllm/models/qwen3.8-27b-int8-dflash2` |
| qwen3.8-27b.sglang.208k | vLLM / TabbyAPI / SGLang checkpoint | 13,819,939,309 | 13.820 | 12.871 | `~/.local/share/vllm/models/qwen3.8-27b.sglang.208k` |
| qwen3.8-dflash2-draft | Companion draft | 3,848,817,896 | 3.849 | 3.584 | `~/.local/share/vllm/models/qwen3.8-dflash2-draft` |
| qwen3.8-dflash2-draft-w8 | Companion draft | 2,172,742,656 | 2.173 | 2.024 | `~/.local/share/vllm/models/qwen3.8-dflash2-draft-w8` |
| GLM Flash DFlash2 Q4_K_M | Optional companion draft | 697,017,248 | 0.697 | 0.649 | `~/.local/share/project-maya/models/GLM-5.3-Flash-DFlash2` |
| Qwen Flash Next MTP and extraction assets | Companion / preparation assets (all retained files) | 6,927,659,014 | 6.928 | 6.452 | `~/.local/share/strata/mtp` |
| Qwen Image 2.1 BF16 diffusion model | Image-generation component | 14,230,280,616 | 14.230 | 13.253 | `~/.local/share/comfyui/models/diffusion_models` |
| Qwen3-VL 8B BF16 image-pipeline text encoder | Image-generation component | 17,534,334,616 | 17.534 | 16.330 | `~/.local/share/comfyui/models/text_encoders` |
| Qwen Image 2.1 BF16 VAE | Image-generation component | 675,509,688 | 0.676 | 0.629 | `~/.local/share/comfyui/models/vae` |

DeepSeek's main-shard and shared-assets rows together are **273,803,809,901 bytes
(255.000 GiB)**. The DSpark file being present does not mean it is active.
Swift's row includes its own vision projector; the original Qwen projector is
listed separately for reuse. Maya's generated pack is excluded from the weight
size; its GGUF vision and vocabulary files are included. The three image-generation
components form one **32,440,124,920-byte (30.212 GiB)** pipeline, not three
independent chat models.

## Ollama tags

These sizes include the configuration and all blobs referenced by each tag.
Qwen3.8 `27b` and `3090` share the same model and projector; do not add them twice.

| Tag | Referenced bytes | GB | GiB |
| --- | --- | --- | --- |
| `qwen3.5:27b` | 17,420,432,728 | 17.420 | 16.224 |
| `qwen3.5:9b` | 6,594,474,711 | 6.594 | 6.142 |
| `qwen3.8:27b` | 17,741,872,154 | 17.742 | 16.523 |
| `qwen3.8:3090` | 17,741,872,135 | 17.742 | 16.523 |

Storage location: `~/.local/share/ollama/models`. Unique referenced blobs: **41,756,768,483 bytes**.

## Incomplete or configuration-only assets

| Item | Current files | Bytes present | Status |
| --- | --- | --- | --- |
| Older Qwen UD-IQ4_XS download | `/mnt/data/models/strata-unsloth/UD-IQ4_XS` | 12,107,032,640 | One metadata GGUF and a partial shard; not usable as a complete model |
| Gemma 4 26B-A4B EXL3 8bpw | `~/.local/share/vllm/models/gemma-4-26b-a4b-exl3-8bpw.2x` | 419,817,899 | Configuration only; weights absent |

## Storage accounting

Cataloged complete-model/component assets plus unique referenced Ollama blobs:
**1,393,198,042,524 bytes (1393.198 GB / 1297.517 GiB)**, counting shared inodes once.
Incomplete downloads and configuration-only entries are excluded from this total.
This is not filesystem allocated space: compression, sparse allocation and Btrfs
reflink sharing are not measured. HyperQwen base/fast variants share hardlinked
files, so summing the table rows overcounts their storage.

## Configured llama-swap routes

These are the live selector's configured entries at the time of the scan. Multiple
Strata engine versions reuse the same original Qwen or DeepSeek model files;
route count is not a count of separately downloaded checkpoints. Downloaded
models without a listed route still require serving integration or selection.
Context figures are configuration limits, not fresh full-context validations.

| Model ID | Display name | Configured context tokens |
| --- | --- | --- |
| `qwen3.8-27b-int8` | Qwen3.8 27B INT8 MTP | 262,144 |
| `qwen3.8-27b-int4` | Qwen3.8 27B INT4 MTP | 262,144 |
| `qwen3.8-27b-int8-dflash2` | Qwen3.8 27B INT8 DFlash2 | 212,992 |
| `qwen3.6-35b-a3b-int4` | Qwen3.6 35B-A3B INT4 | 131,072 |
| `ornith-1.5-35b-int4` | Ornith 1.5 35B-A3B INT4 | 262,144 |
| `gemma-4-31b-int4` | Gemma 4 31B INT4 | 73,728 |
| `gemma-4-31b-int8` | Gemma 4 31B INT8 | 8,192 |
| `gemma-4-26b-a4b-exl3` | Gemma 4 26B-A4B EXL3 | 65,536 |
| `ornith-1.5-35b-exl3` | Ornith 1.5 35B-A3B EXL3 | 131,072 |
| `ornith-1.5-9b-exl3` | Ornith 1.5 9B EXL3 | 131,072 |
| `qwen3.8-27b-exl3` | Qwen3.8 27B EXL3 3bpw | 212,992 |
| `qwen3.8-27b-int8-dflash2-w8` | Qwen3.8 27B INT8 DFlash2 W8 (256K) | 262,144 |
| `qwen3.8-flash-next-iq3-s` | Qwen3.8 Flash Next IQ3_S (256K, Vision) | 262,144 |
| `nemotron-bolt` | Nemotron 3.5 Bolt 74B-A9B (256K, Vision, DFlash) | 262,144 |
| `glm-5.3-flash-maya-s24` | GLM-5.3 Flash Maya-S24 (256K, Vision) | 262,144 |
| `qwen3.8-flash-next-iq3-s-beta` | Qwen3.8 Flash Next IQ3_S Beta (256K, Vision) | 262,144 |
| `qwen3.8-flash-next-iq3-s-0242` | Qwen3.8 Flash Next IQ3_S Strata 0.2.4.2 (256K, Vision) | 262,144 |
| `deepseek-v4.1-flash-iq2-xs` | DeepSeek V4.1 Flash IQ2_XS (256K) | 262,144 |
| `qwen3.8-flash-next-iq3-s-027` | Qwen3.8 Flash Next IQ3_S Strata 0.2.7 (256K, Vision) | 262,144 |
| `deepseek-v4.1-flash-iq2-xs-027` | DeepSeek V4.1 Flash IQ2_XS Strata 0.2.7 (256K) | 262,144 |
| `comfyui_auto` | Qwen Image 2.1 BF16 (ComfyUI) | Not declared |
| `invokeai` | Qwen Image 2.1 BF16 (InvokeAI trial) | Not declared |
| `qwen3.8-flash-next-iq3-s-028` | Qwen3.8 Flash Next IQ3_S Strata 0.2.8 (256K, Vision) | 262,144 |
| `deepseek-v4.1-flash-iq2-xs-028` | DeepSeek V4.1 Flash IQ2_XS Strata 0.2.8 (256K) | 262,144 |
| `qwen3.8-flash-next-iq3-s-0211` | Qwen3.8 Flash Next IQ3_S Strata 0.2.11 (256K, Vision) | 262,144 |

Strata browser UI/monitor URLs use `/upstream/<model-id>/` through llama-swap.
This inventory does not change routes, start models or validate LAN access.

## Source repositories and pinned revisions

The following repository/revision pairs are taken from the retained model
provenance records. They are restoration references, not new remote checks.
HyperQwen prepared outputs also require their retained preparation/source records;
a source code revision alone does not reproduce the exact prepared weights.

| Source | Pinned revision |
| --- | --- |
| ISTA-DASLab/Qwen3.8-Flash-Next-GSQ-RCO-GGUF | `ed59f92082b1e93c0e96d60a8b11aab089b52f09` |
| Twu31/Qwen3.6-35B-A3B-GPTQ-INT4-W4A16-LowLatency | `d14fd7339b09364ea2aabc542ea20f7dccd97ca1` |
| Twu31/Qwen3.8-27B-AWQ-INT4-MTP-LowLatency | `75e632dd5cc71fa0ee3a000f99f6840afc0375e2` |
| UnstableLlama/gemma-4-26B-A4B-it-exl3-8.00bpw | `198e29717e14fbd92bb47c08ce593d4331f27141` |
| cyankiwi/Ornith-1.5-35B-A3B-AWQ-INT4 | `8cace5667cfc076c9f06b36854a1dbe255b79600` |
| cyankiwi/gemma-4-31B-it-AWQ-4bit | `6f1b616c64bca2a05d67fdd6437c5500a8509327` |
| cyankiwi/gemma-4-31B-it-AWQ-8bit | `34ca187d836de874b2c7e3edf48f439b9f583772` |
| dbirks/Qwen3.8-27B-W4A16-AutoRound | `1f05c441c4e64ae0549de44fa9ea5a6d43610314` |
| https://github.com/mw00/project-maya | `797819e20fd44dfeb4deeaa8a3b1f3f350407e78` |
| https://huggingface.co/Anbeeld/GLM-5.3-Flash-DFlash2-GGUF | `f3569acb7f9cee95e66d24442d75536eb00ab842` |
| https://huggingface.co/Comfy-Org/Qwen-Image-2.1 | `0217efd1d9c9452e84f6448903d6e21bfa171ffd` |
| https://huggingface.co/peasantsmith/GLM-5.3-Flash-Maya-GGUF | `f16ee4ba50d8fd2bb726ea1862ca6ca14ba188da` |
| lued/Qwen3.8-27B-DFlash2-W8 | `f454fa8e6a84387bf006f849584f72541cc29118` |
| lued/Qwen3.8-27B-INT8-W8A16-DFlash2 | `2971c64ba386dd3faa6884cc215f67b3b2477a3e` |
| lued/Qwen3.8-27B-INT8-W8A16-MTP | `7c12373712d1363e2b76655cb3332c9c124627d7` |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-GGUF | `724e3fee41becc4048998e2204748147876ed56b` |
| nvidia/NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-LiLiCorr-GGUF | `182d2987939e12f458298b5d5f6ef98912f4ad6c` |
| syvai/Qwen3.8-27B-DFlash2-W4A16 | `4d30ec736ffc6b8688dc2ae2b502d9b48bdec279` |
| turboderp/Qwen3.8-27B-exl3 | `6fe61ad620abfe97c5b49f9722c2bceeea4ccc28` |
| turboderp/gemma-4-26B-A4B-it-exl3 | `241bce8ff2259445258144a660678c47030867cf` |
| ukisai/Swift-1.5-Qwen3.8-Flash-Next-GSQ-RCO-GGUF | `99bb8f7f95c7aa7b24a36a7786a4f657b30f5d3d` |
| ultimatechris/Ornith-1.5-35B-A3B-EXL3-4bpw | `875ac67dae8e793770396908c575c507f4cd5f75` |
| ultimatechris/Ornith-1.5-9B-EXL3-4bpw | `8d1e89ef430f9ba3a12789b198abf1385670ceb0` |
| unsloth/Qwen3.8-Flash-Next-GGUF | `38bb39ee97821de2c9009abb7e93950eec396e66` |
| unsloth/Qwen3.8-Flash-Next-GGUF | `d96201194f103c906994f283f504209dc8d2a10c` |
| z-lab/Qwen3.8-27B-DFlash2 | `50307d4c4cde6860d4eee73e2547cd786fe8e8a4` |

## Individual model files

The appendix breaks down every complete-model/component row above. Ollama blobs
are represented by the tag table rather than repeated as opaque hash filenames.

### Qwen3.8 Flash Next IQ3_S

Directory: `~/.local/share/strata/models/IQ3_S`

| File | Bytes | GiB |
| --- | --- | --- |
| `Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S-00001-of-00002.gguf` | 54,817,524,224 | 51.052798 |
| `Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S-00002-of-00002.gguf` | 28,800,138,432 | 26.822219 |

### Qwen Flash Next shared vision projector

Directory: `~/.local/share/strata/models`

| File | Bytes | GiB |
| --- | --- | --- |
| `mmproj-Qwen3.8-Flash-Next-BF16.gguf` | 907,543,008 | 0.845215 |

### Qwen3.8 Flash Next UD-Q4_K_XL

Directory: `~/.local/share/strata-unsloth/models/UD-Q4_K_XL`

| File | Bytes | GiB |
| --- | --- | --- |
| `Qwen3.8-Flash-Next-UD-Q4_K_XL-00001-of-00004.gguf` | 10,946,624 | 0.010195 |
| `Qwen3.8-Flash-Next-UD-Q4_K_XL-00002-of-00004.gguf` | 49,859,583,136 | 46.435355 |
| `Qwen3.8-Flash-Next-UD-Q4_K_XL-00003-of-00004.gguf` | 49,376,141,504 | 45.985115 |
| `Qwen3.8-Flash-Next-UD-Q4_K_XL-00004-of-00004.gguf` | 12,087,983,520 | 11.257812 |

### Qwen3.8 Flash Next UD-Q5_K_XL

Directory: `~/.local/share/strata-unsloth/models/UD-Q5_K_XL`

| File | Bytes | GiB |
| --- | --- | --- |
| `Qwen3.8-Flash-Next-UD-Q5_K_XL-00001-of-00006.gguf` | 10,946,618 | 0.010195 |
| `Qwen3.8-Flash-Next-UD-Q5_K_XL-00002-of-00006.gguf` | 682,434,912 | 0.635567 |
| `Qwen3.8-Flash-Next-UD-Q5_K_XL-00003-of-00006.gguf` | 54,400,261,312 | 50.664191 |
| `Qwen3.8-Flash-Next-UD-Q5_K_XL-00004-of-00006.gguf` | 49,990,245,824 | 46.557044 |
| `Qwen3.8-Flash-Next-UD-Q5_K_XL-00005-of-00006.gguf` | 49,882,416,192 | 46.456620 |
| `Qwen3.8-Flash-Next-UD-Q5_K_XL-00006-of-00006.gguf` | 3,320,101,792 | 3.092086 |

### Swift 1.5 Flash Next IQ3_S + vision

Directory: `~/.local/share/strata-swift/models/IQ3_S`

| File | Bytes | GiB |
| --- | --- | --- |
| `Swift-Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S-00001-of-00002.gguf` | 44,900,816,736 | 41.817144 |
| `Swift-Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S-00002-of-00002.gguf` | 38,842,920,384 | 36.175289 |
| `mmproj-Swift-Qwen3.8-Flash-Next-BF16.gguf` | 907,543,520 | 0.845216 |

### Qwen3.8 Flash Next UD-IQ3_XXS

Directory: `/mnt/data/models/strata-unsloth/UD-IQ3_XXS`

| File | Bytes | GiB |
| --- | --- | --- |
| `Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf` | 10,946,618 | 0.010195 |
| `Qwen3.8-Flash-Next-UD-IQ3_XXS-00002-of-00004.gguf` | 49,946,027,488 | 46.515863 |
| `Qwen3.8-Flash-Next-UD-IQ3_XXS-00003-of-00004.gguf` | 4,869,325,888 | 4.534913 |
| `Qwen3.8-Flash-Next-UD-IQ3_XXS-00004-of-00004.gguf` | 28,800,138,432 | 26.822219 |

### Qwen3.8 Flash Next UD-Q3_K_XL

Directory: `/mnt/data/models/strata-unsloth/UD-Q3_K_XL`

| File | Bytes | GiB |
| --- | --- | --- |
| `Qwen3.8-Flash-Next-UD-Q3_K_XL-00001-of-00004.gguf` | 10,946,618 | 0.010195 |
| `Qwen3.8-Flash-Next-UD-Q3_K_XL-00002-of-00004.gguf` | 49,742,117,248 | 46.325957 |
| `Qwen3.8-Flash-Next-UD-Q3_K_XL-00003-of-00004.gguf` | 10,911,746,208 | 10.162356 |
| `Qwen3.8-Flash-Next-UD-Q3_K_XL-00004-of-00004.gguf` | 28,800,138,432 | 26.822219 |

### Qwen3.8 Flash Next UD-IQ4_XS-v31

Directory: `/mnt/data/models/strata-unsloth/UD-IQ4_XS-v31`

| File | Bytes | GiB |
| --- | --- | --- |
| `Qwen3.8-Flash-Next-UD-IQ4_XS-00001-of-00004.gguf` | 10,946,618 | 0.010195 |
| `Qwen3.8-Flash-Next-UD-IQ4_XS-00002-of-00004.gguf` | 49,604,491,008 | 46.197782 |
| `Qwen3.8-Flash-Next-UD-IQ4_XS-00003-of-00004.gguf` | 15,256,783,680 | 14.208987 |
| `Qwen3.8-Flash-Next-UD-IQ4_XS-00004-of-00004.gguf` | 28,800,138,432 | 26.822219 |

### DeepSeek V4.1 Flash IQ2_XS main shards

Directory: `~/.local/share/strata-deepseek/models/deepseek-v4.1-flash-IST-DAS-2.25bpw`

| File | Bytes | GiB |
| --- | --- | --- |
| `DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-00001-of-00004.gguf` | 39,535,776,992 | 36.820562 |
| `DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-00002-of-00004.gguf` | 39,494,617,536 | 36.782229 |
| `DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-00003-of-00004.gguf` | 39,423,838,496 | 36.716311 |
| `DeepSeek-V4.1-Flash-1017-GSQ-RCO-IQ2_XS-00004-of-00004.gguf` | 36,771,591,232 | 34.246213 |

### DeepSeek Engram, DSpark and metadata

Directory: `~/.local/share/strata-deepseek/models/deepseek-v4.1-flash-shared`

| File | Bytes | GiB |
| --- | --- | --- |
| `DeepSeek-V4.1-Flash-1017-UD-Q8_K_XL-00001-of-00009.gguf` | 5,780,589 | 0.005384 |
| `DeepSeek-V4.1-Flash-Engram-IQ4_NL.gguf` | 110,595,290,816 | 102.999891 |
| `dspark-DeepSeek-V4.1-Flash-1017-Q8_0.gguf` | 7,976,914,240 | 7.429080 |

### GLM-5.3 Flash Maya-S24 IQ2_XXS_S + vision/vocabulary

Directory: `~/.local/share/project-maya/models/Maya-S24`

| File | Bytes | GiB |
| --- | --- | --- |
| `GLM-5.3-Flash-Maya-S24-IQ2_XXS_S-00001-of-00003.gguf` | 46,886,573,024 | 43.666524 |
| `GLM-5.3-Flash-Maya-S24-IQ2_XXS_S-00002-of-00003.gguf` | 46,982,144,736 | 43.755532 |
| `GLM-5.3-Flash-Maya-S24-IQ2_XXS_S-00003-of-00003.gguf` | 832,958,464 | 0.775753 |
| `vision/GLM-5.3-Flash-vocab.gguf` | 9,426,880 | 0.008779 |
| `vision/mmproj-GLM-5.3-Flash-F16.gguf` | 1,128,046,944 | 1.050576 |

### Nemotron 3.5 Bolt IQ2 + vision/LiLiCorr

Directory: `~/.local/share/llama.cpp/models/nemotron-bolt`

| File | Bytes | GiB |
| --- | --- | --- |
| `NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB-LiLiCorr.gguf` | 998,242,560 | 0.929686 |
| `NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf` | 22,018,326,528 | 20.506165 |
| `mmproj-NVIDIA-Nemotron-3.5-Bolt-74B-A9B-24GB.gguf` | 1,733,692,736 | 1.614627 |

### gemma-4-26b-a4b.tabbyapi.64k

Directory: `~/.local/share/vllm/models/gemma-4-26b-a4b.tabbyapi.64k`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00003.safetensors` | 8,304,550,079 | 7.734215 |
| `model-00002-of-00003.safetensors` | 8,528,896,619 | 7.943154 |
| `model-00003-of-00003.safetensors` | 3,413,169,741 | 3.178762 |

### gemma-4-31b-int4-tp2

Directory: `~/.local/share/vllm/models/gemma-4-31b-int4-tp2`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00004.safetensors` | 5,355,204,180 | 4.987423 |
| `model-00002-of-00004.safetensors` | 5,357,229,670 | 4.989309 |
| `model-00003-of-00004.safetensors` | 5,350,852,868 | 4.983370 |
| `model-00004-of-00004.safetensors` | 4,841,151,098 | 4.508673 |

### gemma-4-31b-int8-tp2

Directory: `~/.local/share/vllm/models/gemma-4-31b-int8-tp2`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00007.safetensors` | 5,363,852,522 | 4.995477 |
| `model-00002-of-00007.safetensors` | 5,340,707,862 | 4.973922 |
| `model-00003-of-00007.safetensors` | 5,328,998,500 | 4.963017 |
| `model-00004-of-00007.safetensors` | 5,340,730,812 | 4.973943 |
| `model-00005-of-00007.safetensors` | 5,334,859,614 | 4.968475 |
| `model-00006-of-00007.safetensors` | 5,328,998,516 | 4.963017 |
| `model-00007-of-00007.safetensors` | 3,051,992,902 | 2.842390 |

### Qwen3.8-27B-DFlash2-W4A16

Directory: `~/.local/share/vllm/models/hyperqwen/Qwen3.8-27B-DFlash2-W4A16`

| File | Bytes | GiB |
| --- | --- | --- |
| `model.safetensors` | 1,280,633,960 | 1.192683 |

### Qwen3.8-27B-W4A16-AutoRound

Directory: `~/.local/share/vllm/models/hyperqwen/Qwen3.8-27B-W4A16-AutoRound`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00007.safetensors` | 3,211,003,472 | 2.990480 |
| `model-00002-of-00007.safetensors` | 3,195,027,104 | 2.975601 |
| `model-00003-of-00007.safetensors` | 3,195,027,104 | 2.975601 |
| `model-00004-of-00007.safetensors` | 3,217,442,568 | 2.996477 |
| `model-00005-of-00007.safetensors` | 699,275,200 | 0.651251 |
| `model-00006-of-00007.safetensors` | 1,291,274,752 | 1.202593 |
| `model-00007-of-00007.safetensors` | 1,291,264,320 | 1.202584 |
| `model_extra_tensors.safetensors` | 644,356,792 | 0.600104 |
| `mtp_draft_vocab_ids.pt` | 329,426 | 0.000307 |

### Qwen3.8-27B-W4A16-AutoRound-fast

Directory: `~/.local/share/vllm/models/hyperqwen/Qwen3.8-27B-W4A16-AutoRound-fast`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00007.safetensors` | 3,211,003,472 | 2.990480 |
| `model-00002-of-00007.safetensors` | 3,195,027,104 | 2.975601 |
| `model-00003-of-00007.safetensors` | 3,195,027,104 | 2.975601 |
| `model-00004-of-00007.safetensors` | 3,217,442,568 | 2.996477 |
| `model-00005-of-00007.safetensors` | 699,275,200 | 0.651251 |
| `model-00006-of-00007.safetensors` | 1,291,274,752 | 1.202593 |
| `model-00007-of-00007.safetensors` | 655,565,120 | 0.610543 |
| `model_extra_tensors.safetensors` | 327,162,544 | 0.304694 |
| `mtp_draft_vocab_ids.pt` | 329,341 | 0.000307 |

### ornith-1.5-35b-a3b.tabbyapi.128k

Directory: `~/.local/share/vllm/models/ornith-1.5-35b-a3b.tabbyapi.128k`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00003.safetensors` | 8,258,812,099 | 7.691618 |
| `model-00002-of-00003.safetensors` | 8,518,637,300 | 7.933599 |
| `model-00003-of-00003.safetensors` | 2,979,508,166 | 2.774883 |

### ornith-1.5-35b-int4-tp2

Directory: `~/.local/share/vllm/models/ornith-1.5-35b-int4-tp2`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00005.safetensors` | 5,375,139,968 | 5.005989 |
| `model-00002-of-00005.safetensors` | 5,371,223,176 | 5.002341 |
| `model-00003-of-00005.safetensors` | 5,371,217,480 | 5.002336 |
| `model-00004-of-00005.safetensors` | 5,371,542,080 | 5.002638 |
| `model-00005-of-00005.safetensors` | 4,630,738,480 | 4.312711 |

### ornith-1.5-9b.tabbyapi.128k

Directory: `~/.local/share/vllm/models/ornith-1.5-9b.tabbyapi.128k`

| File | Bytes | GiB |
| --- | --- | --- |
| `model.safetensors` | 7,185,596,558 | 6.692108 |

### qwen3.6-35b-a3b.vllm.128k.2x

Directory: `~/.local/share/vllm/models/qwen3.6-35b-a3b.vllm.128k.2x`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00006.safetensors` | 2,984,113,728 | 2.779172 |
| `model-00002-of-00006.safetensors` | 4,002,922,104 | 3.728012 |
| `model-00003-of-00006.safetensors` | 4,002,934,816 | 3.728024 |
| `model-00004-of-00006.safetensors` | 4,002,905,296 | 3.727996 |
| `model-00005-of-00006.safetensors` | 3,993,081,112 | 3.718847 |
| `model-00006-of-00006.safetensors` | 323,979,184 | 0.301729 |
| `model-lmhead-int8.safetensors` | 516,505,920 | 0.481034 |
| `model-mtp.safetensors` | 1,689,283,688 | 1.573268 |

### qwen3.8-27b-int4-mtp

Directory: `~/.local/share/vllm/models/qwen3.8-27b-int4-mtp`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00007.safetensors` | 3,211,003,472 | 2.990480 |
| `model-00002-of-00007.safetensors` | 3,195,027,104 | 2.975601 |
| `model-00003-of-00007.safetensors` | 3,195,027,104 | 2.975601 |
| `model-00004-of-00007.safetensors` | 3,217,442,568 | 2.996477 |
| `model-00005-of-00007.safetensors` | 699,275,200 | 0.651251 |
| `model-00006-of-00007.safetensors` | 2,542,807,272 | 2.368174 |
| `model-lmhead-int8.safetensors` | 1,291,264,328 | 1.202584 |
| `model_extra_tensors.safetensors` | 849,400,392 | 0.791066 |

### qwen3.8-27b-int8

Directory: `~/.local/share/vllm/models/qwen3.8-27b-int8`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00006.safetensors` | 5,294,339,208 | 4.930738 |
| `model-00002-of-00006.safetensors` | 5,331,532,672 | 4.965377 |
| `model-00003-of-00006.safetensors` | 5,346,441,736 | 4.979262 |
| `model-00004-of-00006.safetensors` | 5,367,740,464 | 4.999098 |
| `model-00005-of-00006.safetensors` | 5,341,106,968 | 4.974293 |
| `model-00006-of-00006.safetensors` | 4,085,701,448 | 3.805106 |
| `model_mtp.safetensors` | 849,400,392 | 0.791066 |

### qwen3.8-27b-int8-dflash2

Directory: `~/.local/share/vllm/models/qwen3.8-27b-int8-dflash2`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00006.safetensors` | 5,303,923,016 | 4.939663 |
| `model-00002-of-00006.safetensors` | 5,346,441,704 | 4.979262 |
| `model-00003-of-00006.safetensors` | 5,306,281,544 | 4.941860 |
| `model-00004-of-00006.safetensors` | 5,283,366,472 | 4.920518 |
| `model-00005-of-00006.safetensors` | 5,318,425,808 | 4.953170 |
| `model-00006-of-00006.safetensors` | 2,976,756,968 | 2.772321 |

### qwen3.8-27b.sglang.208k

Directory: `~/.local/share/vllm/models/qwen3.8-27b.sglang.208k`

| File | Bytes | GiB |
| --- | --- | --- |
| `model-00001-of-00002.safetensors` | 8,575,532,487 | 7.986587 |
| `model-00002-of-00002.safetensors` | 5,244,406,822 | 4.884234 |

### qwen3.8-dflash2-draft

Directory: `~/.local/share/vllm/models/qwen3.8-dflash2-draft`

| File | Bytes | GiB |
| --- | --- | --- |
| `model.safetensors` | 3,848,817,896 | 3.584491 |

### qwen3.8-dflash2-draft-w8

Directory: `~/.local/share/vllm/models/qwen3.8-dflash2-draft-w8`

| File | Bytes | GiB |
| --- | --- | --- |
| `model.safetensors` | 2,172,742,656 | 2.023524 |

### GLM Flash DFlash2 Q4_K_M

Directory: `~/.local/share/project-maya/models/GLM-5.3-Flash-DFlash2`

| File | Bytes | GiB |
| --- | --- | --- |
| `GLM-5.3-Flash-DFlash2-Q4_K_M.gguf` | 697,017,248 | 0.649148 |

### Qwen Flash Next MTP and extraction assets

Directory: `~/.local/share/strata/mtp`

| File | Bytes | GiB |
| --- | --- | --- |
| `mtp-inventory.json` | 7,514 | 0.000007 |
| `mtp-inventory.md` | 2,437 | 0.000002 |
| `mtp-manifest.json` | 11,643 | 0.000011 |
| `mtp-q2_0.gguf` | 889,017,216 | 0.827962 |
| `mtp-q2_0.gguf.report.json` | 3,589 | 0.000003 |
| `rt/dense.bin` | 116,099,072 | 0.108126 |
| `rt/dense.txt` | 1,851 | 0.000002 |
| `rt/draft_vocab.bin` | 425,196 | 0.000396 |
| `rt/experts.bin` | 707,788,800 | 0.659180 |
| `tensors/mtp.fc_embedding.weight.bin` | 13,107,200 | 0.012207 |
| `tensors/mtp.fc_hidden.weight.bin` | 13,107,200 | 0.012207 |
| `tensors/mtp.hyper_connection_mixer.hc_norm.weight.bin` | 20,480 | 0.000019 |
| `tensors/mtp.hyper_connection_mixer.input_mix_weight_down.weight.bin` | 6,553,600 | 0.006104 |
| `tensors/mtp.hyper_connection_mixer.input_mix_weight_up.weight.bin` | 6,553,600 | 0.006104 |
| `tensors/mtp.layers.0.attn_hyper_connection.block_inject_weight.weight.bin` | 81,920 | 0.000076 |
| `tensors/mtp.layers.0.attn_hyper_connection.hc_norm.weight.bin` | 20,480 | 0.000019 |
| `tensors/mtp.layers.0.attn_hyper_connection.input_mix_weight_down.weight.bin` | 6,553,600 | 0.006104 |
| `tensors/mtp.layers.0.attn_hyper_connection.input_mix_weight_up.weight.bin` | 6,553,600 | 0.006104 |
| `tensors/mtp.layers.0.mlp.experts.down_proj.bin` | 1,677,721,600 | 1.562500 |
| `tensors/mtp.layers.0.mlp.experts.gate_up_proj.bin` | 3,355,443,200 | 3.125000 |
| `tensors/mtp.layers.0.mlp.gate.weight.bin` | 2,621,440 | 0.002441 |
| `tensors/mtp.layers.0.mlp.shared_expert.down_proj.weight.bin` | 3,276,800 | 0.003052 |
| `tensors/mtp.layers.0.mlp.shared_expert.gate_proj.weight.bin` | 3,276,800 | 0.003052 |
| `tensors/mtp.layers.0.mlp.shared_expert.up_proj.weight.bin` | 3,276,800 | 0.003052 |
| `tensors/mtp.layers.0.mlp.shared_expert_gate.weight.bin` | 5,120 | 0.000005 |
| `tensors/mtp.layers.0.mlp_hyper_connection.block_inject_weight.weight.bin` | 81,920 | 0.000076 |
| `tensors/mtp.layers.0.mlp_hyper_connection.hc_norm.weight.bin` | 20,480 | 0.000019 |
| `tensors/mtp.layers.0.mlp_hyper_connection.input_mix_weight_down.weight.bin` | 6,553,600 | 0.006104 |
| `tensors/mtp.layers.0.mlp_hyper_connection.input_mix_weight_up.weight.bin` | 6,553,600 | 0.006104 |
| `tensors/mtp.layers.0.self_attn.indexer.index_qk_proj.weight.bin` | 3,276,800 | 0.003052 |
| `tensors/mtp.layers.0.self_attn.indexer.k_layernorm.weight.bin` | 256 | 0.000000 |
| `tensors/mtp.layers.0.self_attn.indexer.q_layernorm.weight.bin` | 256 | 0.000000 |
| `tensors/mtp.layers.0.self_attn.k_norm.weight.bin` | 512 | 0.000000 |
| `tensors/mtp.layers.0.self_attn.k_proj.weight.bin` | 2,621,440 | 0.002441 |
| `tensors/mtp.layers.0.self_attn.o_proj.weight.bin` | 31,457,280 | 0.029297 |
| `tensors/mtp.layers.0.self_attn.q_norm.weight.bin` | 512 | 0.000000 |
| `tensors/mtp.layers.0.self_attn.q_proj.weight.bin` | 62,914,560 | 0.058594 |
| `tensors/mtp.layers.0.self_attn.v_proj.weight.bin` | 2,621,440 | 0.002441 |
| `tensors/mtp.pre_fc_norm_embedding.weight.bin` | 5,120 | 0.000005 |
| `tensors/mtp.pre_fc_norm_hidden.weight.bin` | 20,480 | 0.000019 |

### Qwen Image 2.1 BF16 diffusion model

Directory: `~/.local/share/comfyui/models/diffusion_models`

| File | Bytes | GiB |
| --- | --- | --- |
| `qwen_image_2.1_bf16.safetensors` | 14,230,280,616 | 13.252982 |

### Qwen3-VL 8B BF16 image-pipeline text encoder

Directory: `~/.local/share/comfyui/models/text_encoders`

| File | Bytes | GiB |
| --- | --- | --- |
| `qwen3vl_8b_bf16.safetensors` | 17,534,334,616 | 16.330122 |

### Qwen Image 2.1 BF16 VAE

Directory: `~/.local/share/comfyui/models/vae`

| File | Bytes | GiB |
| --- | --- | --- |
| `qwen_image_2.1_vae_bf16.safetensors` | 675,509,688 | 0.629117 |
