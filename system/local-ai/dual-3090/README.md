# RTX 3090 serving recipes

All five recipes belong to llama-swap's exclusive GPU group. The boot preload,
existing Qwen3.8-27B INT8 routes and suspend policy continue to use their retained
configuration. This machine has PCIe x8 links through the host bridge and the
driver reports GPU peer access unavailable.

| Model ID | Primary use | Configured context | Recipe |
|---|---|---:|---|
| `qwen3.8-27b-hyperqwen-tp2` | Fast Qwen coding and chat | 245,760 | HyperQwen AutoRound-fast, TP2, BF16 KV, seven-token DFlash2, text |
| `inkling-2-mini-vllm-tp2` | Fast Inkling with Vision | 262,144 | Official Inkling weights, Ampere overlays, TP2, BF16 KV, adaptive DSpark |
| `inkling-2-mini-sq-20` | Maximum Inkling context with Vision | 1,048,576 | Strata SQ-20, CUDA layer split, FP8 KV, one slot, DSpark off |
| `qwen3.8-27b-hyperqwen-batch-1gpu` | 64-way batch on GPU 0 | 150,000 | Base AutoRound, W4A8 MLP, FP8 KV, no speculation |
| `qwen3.8-27b-hyperqwen-batch-2gpu` | 64-way batch on both GPUs | 150,000 | Same settings with TP2 and host communication |

HyperQwen uses [upstream commit 3d6c954](https://github.com/syv-ai/HyperQwen/tree/3d6c9543292efc17372b824071ef8d9f33366b21)
and its digest-pinned image, based on vLLM 0.33.0. The existing prepared
AutoRound-fast and DFlash2 files are mounted read-only. The launcher sizes KV
dynamically across both cards. The [dual-3090 A/B](https://github.com/syv-ai/HyperQwen/issues/40)
tested this DFlash2/BF16 combination at 64K and reported a 302K-token KV pool
after removing the single-card KV pin. The 240 Ki-token cap is a candidate
setting for this machine. Keep `qwen3.8-27b-int8-dflash2-w8` available as the
higher-precision Qwen checkpoint for comparison.
[Existing weights and provenance](../../../models/README.md#hyperqwen-prepared-assets).

The two batch routes use the existing base W4A16 AutoRound checkpoint instead
of the fast variant. They enable INT8 MLP activations and FP16 recurrent
state, and use 64 scheduler slots with a shared FP8 KV pool. Llama-swap admits
64 simultaneous requests on each batch route. Vision and prefix
caching are off for the published short-request benchmark configuration.
The 150,000-token cap is per request and the pool is shared by all slots.
The [published single-GPU run](https://github.com/syv-ai/HyperQwen/tree/main/batch)
and [dual-GPU run](https://github.com/syv-ai/HyperQwen/blob/main/docs/multi-gpu.md)
use 128 input and 512 output tokens per request. The dual-GPU published
result had NVLink. This machine uses host-staged communication.

The vLLM Inkling service uses the [original NVFP4/MXFP8 checkpoint](https://huggingface.co/thinkingmachines/Inkling-2-Mini/tree/ed40e7da625f594fc9c4990f5f66be24873c22d7)
and the [Ampere recipe at 21c8d90](https://github.com/lulakien/inkling2-mini-3090-recipe/tree/21c8d9079c62d91509e36eb2a4cdbbc6fc6b9f26).
The recipe keeps the published expert weights and applies its measured W8
conversion to selected dense tensors and the drafter at load time. Its
small-tensor collective uses host memory for the no-P2P topology. The 262K
BF16 configuration keeps Vision and four scheduler slots. The upstream 512K
BF16 and 1M FP8 results use text profiles. Upstream Vision coverage is a
single-image smoke test.

The latest stable vLLM release checked was 0.34.0. The [upstream Ampere PR](https://github.com/vllm-project/vllm/pull/69165)
was open, so Inkling uses the dedicated vLLM image pinned by the overlay
author. [HyperInkling at 14f2283](https://github.com/Pento95/HyperInkling/tree/14f2283c63200b34c6827b6fc40b089cac9d4ccf)
supports one card. The dual-GPU Inkling vLLM profile supplies its DSpark role
in this setup. [Strata setup, weights and restore](../strata-inkling.md).

Set `REQ_METRICS=1` to add per-request timing and streaming usage for
all three HyperQwen profiles. Llama-swap uses these fields for its
Activity Prefill and Decode columns on new API requests.

## Restore the recipes

Restore the HyperQwen assets to their existing location. The original Inkling
safetensors total 20.16 GB, including its DSpark drafter. The [asset manifest](../../../models/inkling2-vllm.json) pins file sizes and hashes.

```bash
git clone https://github.com/lulakien/inkling2-mini-3090-recipe.git ~/Projects/inkling2-mini-3090-recipe
git -C ~/Projects/inkling2-mini-3090-recipe checkout --detach 21c8d9079c62d91509e36eb2a4cdbbc6fc6b9f26
hf download thinkingmachines/Inkling-2-Mini \
  --revision ed40e7da625f594fc9c4990f5f66be24873c22d7 \
  --local-dir /mnt/data/models/inkling2-vllm
sudo docker compose -f system/local-ai/dual-3090/compose.yaml pull
sudo docker compose -f system/local-ai/dual-3090/compose.yaml create
```

The pinned overlay checkout is already present on this machine. On restore,
the clone command is needed only if the checkout is absent. Run the Compose
commands from the dotfiles root. `create` provisions stopped containers so
llama-swap can control GPU allocation. The containers publish loopback ports
5847–5850. The shared selector and idle-guard templates include these ports
and the Strata route on 5846. Apply them through the
[AI service restoration workflow](../README.md) with any other current live
routes preserved. Reload the selector when active inference is finished.

## Verification

The official Inkling checkpoint and companion files matched their pinned
hashes. The Docker runtime images were pulled by digest and the four
containers were provisioned. Llama-swap lists all five LAN routes.

| Model ID | Live verification |
|---|---|
| `qwen3.8-27b-hyperqwen-batch-1gpu` | 64 concurrent requests completed at 1306.3 output tok/s end to end. Streaming prefill and decode speeds appeared in llama-swap Activity. |
| `qwen3.8-27b-hyperqwen-batch-2gpu` | 64 concurrent requests completed at 1404.7 output tok/s end to end. Streaming prefill and decode speeds appeared in llama-swap Activity. |
| `qwen3.8-27b-hyperqwen-tp2` | Text smoke check passed. Streaming prefill and decode speeds appeared in llama-swap Activity. |
| `inkling-2-mini-vllm-tp2` | Text and Vision smoke checks passed. |
| `inkling-2-mini-sq-20` | Text, Vision, 14 linked web assets and Origin-header LAN monitor passed. |

Near-limit prompt capacity and quality, sustained workload behavior and
fresh-boot checks remain outstanding.
