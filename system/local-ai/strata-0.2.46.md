# Strata 0.2.46 NVIDIA CUDA profiles

Strata Terminal 0.2.46 uses Control 0.1.98. The signed release feed pins
NVIDIA CUDA 13 engine 0.1.97 for Flash Next and Qwen4. The profiles reuse
their existing model weights, context limits, GPU assignments and vision settings.

The canonical IDs below appear in llama-swap. Their previous IDs remain
aliases for existing API clients and browser bookmarks. Use any ID at
`http://192.168.0.181:8000/upstream/<model-id>/` for the browser UI and Monitor.

| Model ID | Slots | Context | Loopback port |
| --- | ---: | ---: | ---: |
| `qwen3.8-flash-next-ud-iq3-xxs-1gpu` | 1 | 256K | 5875 |
| `qwen3.8-flash-next-iq3-s-2gpu` | 1 | 256K | 5851 |
| `qwen3.8-flash-next-iq3-s-p2` | 2 | 256K | 5852 |
| `qwen3.8-flash-next-q8-0` | 1 | 256K | 5853 |
| `qwen3.8-flash-next-swift-iq3-s` | 1 | 256K | 5854 |
| `qwen3.8-flash-next-ud-iq3-xxs` | 1 | 256K | 5855 |
| `qwen3.8-flash-next-ud-iq3-xxs-p2` | 2 | 256K | 5856 |
| `qwen3.8-flash-next-ud-iq4-xs` | 1 | 256K | 5857 |
| `qwen3.8-flash-next-ud-iq4-xs-p2` | 2 | 256K | 5858 |
| `qwen3.8-flash-next-ud-iq4-xs-v31` | 1 | 256K | 5859 |
| `qwen3.8-flash-next-ud-iq4-xs-v31-p2` | 2 | 256K | 5860 |
| `qwen3.8-flash-next-ud-q3-k-xl` | 1 | 256K | 5861 |
| `qwen3.8-flash-next-ud-q3-k-xl-p2` | 2 | 256K | 5862 |
| `qwen3.8-flash-next-ud-q4-k-xl` | 1 | 256K | 5863 |
| `qwen3.8-flash-next-ud-q4-k-xl-p2` | 2 | 256K | 5864 |
| `qwen3.8-flash-next-ud-q5-k-xl` | 1 | 256K | 5865 |
| `qwen3.8-flash-next-ud-q6-k-xl` | 1 | 256K | 5866 |
| `qwen4-35b-a3b-q4-xl-strata` | 1 | 512K | 5870 |
| `qwen4-35b-a3b-q4-xl-strata-p2` | 2 | 512K | 5873 |
| `qwen4-35b-a3b-q4-xl-strata-p4` | 4 | 512K | 5874 |


## Restore

Restore the model files using the [single-GPU Flash Next](strata-0.2.45.md),
[dual-GPU Flash Next](strata-flash-next-dual-gpu.md#restore), and
[Qwen4 Q4 XL](strata-qwen4-q4-xl.md#restore) provenance and preparation instructions.
Apply the captured user profiles using Chezmoi.

Use the archive verification and extraction procedure in the
[0.2.45 release guide](strata-0.2.45.md#restore) with the
[0.2.46 manifest](strata-0.2.46.json) and a separate archive cache.
Validate and install the retained llama-swap configuration, then reload the service.

## Verification

The release feed signature and Control archive hash were verified.
The feed pins the same signed CUDA engine packages as 0.2.45, and all their
packaged file hashes passed verification. The live model list exposed twenty
canonical entries. Each passed text and vision inference, served its HTML,
18 assets and Monitor metrics with a browser Origin header, and reported
the configured context cap. The eight parallel profiles used every serving
slot concurrently. Each legacy ID passed API inference and reached the
browser UI and health endpoint. Near-limit context requests were outside
these checks.
