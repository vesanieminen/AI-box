# Dual-GPU Qwen3.8 Flash Next on Strata 0.2.45

The active profiles and canonical IDs are documented in the
[Strata 0.2.46 guide](strata-0.2.46.md). This guide records 0.2.45 and its model assets.

Strata Terminal 0.2.45 and the CUDA 13 Qwen engine 0.1.97 serve sixteen
profiles across both RTX 3090s, using the existing weights, tokenizers,
projectors and MTP assets. Each profile is configured for 262,144 tokens,
INT8 KV, MTP4, GPU vision and RAM-locked PLE. Q5_K_XL, Q6_K_XL and Q8_0
request 64 GiB of RAM for experts and use SSD streaming.

Prefix each table entry with `qwen3.8-flash-next-` to get its selector ID.
API clients use that ID at `http://192.168.0.181:8000/v1`. The web UI and
Monitor tab use `http://192.168.0.181:8000/upstream/<selector-id>/`.
llama-swap listens on `0.0.0.0:8000`. Backend ports bind to loopback and join
the AI-aware suspend guard. The routes share the exclusive GPU group, so open
one model's UI at a time.

| Quantization | Selector suffix | Port | Parallel 2 suffix | Port |
| --- | --- | ---: | --- | ---: |
| IQ3_S | `iq3-s-0224` | 5851 | `iq3-s-0224-p2` | 5852 |
| Q8_0 | `q8-0-0224` | 5853 | | |
| Swift 1.5 IQ3_S | `swift-iq3-s-0224` | 5854 | | |
| UD-IQ3_XXS | `ud-iq3-xxs-0224` | 5855 | `ud-iq3-xxs-0224-p2` | 5856 |
| UD-IQ4_XS | `ud-iq4-xs-0224` | 5857 | `ud-iq4-xs-0224-p2` | 5858 |
| UD-IQ4_XS v3.1 | `ud-iq4-xs-v31-0224` | 5859 | `ud-iq4-xs-v31-0224-p2` | 5860 |
| UD-Q3_K_XL | `ud-q3-k-xl-0224` | 5861 | `ud-q3-k-xl-0224-p2` | 5862 |
| UD-Q4_K_XL | `ud-q4-k-xl-0224` | 5863 | `ud-q4-k-xl-0224-p2` | 5864 |
| UD-Q5_K_XL | `ud-q5-k-xl-0224` | 5865 | | |
| UD-Q6_K_XL | `ud-q6-k-xl-0224` | 5866 | | |

## Restore

Restore the [standard IQ3_S assets](strata-0.2.11.md), the
[Unsloth models and packs](strata-unsloth-0211.md) and the [pinned Swift
weights](../../models/README.md#swift-iq3_s-and-qwen-ud-q5_k_xl). Mount
`/mnt/data` for the Unsloth routes. The Swift pack preparation is recorded
in the [0.2.24 restore procedure](strata-0.2.24.md#restore).

Apply the captured profiles using Chezmoi, then follow the
[pinned 0.2.45 runtime and llama-swap restore procedure](strata-0.2.45.md#restore).

## Verification

All sixteen live routes reported engine 0.1.97 and a 262,144-token context.
Each passed text inference, identified a synthetic red image, and served
HTML, 18 assets, health and Monitor metrics through llama-swap on LAN port
8000 with a matching browser Origin. The six Parallel 2 profiles processed
requests concurrently in both slots. Engine logs confirmed native layer
split for every profile. Prompts near the full advertised context were
outside these checks.
