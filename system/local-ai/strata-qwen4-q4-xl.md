# Qwen4 35B-A3B Q4 XL on Strata 0.2.45

The active profiles and canonical IDs are documented in the
[Strata 0.2.46 guide](strata-0.2.46.md). This guide records 0.2.45 and its model assets.

The Q4 XL routes use Strata Terminal 0.2.45 and the Qwen4 CUDA 13 engine
0.1.97. They share the Unsloth Q4 XL GGUF and prepared runtime files with
the retained [0.2.26 installation](strata-0.2.26.md#restore), and run across
both RTX 3090s. Each slot is configured for 524,288 tokens with INT8 KV.
The profiles keep the two-token MTP setting and CPU vision with the BF16
projector.

| llama-swap model ID | Slots | Loopback port |
|---|---:|---:|
| `qwen4-35b-a3b-q4-xl-strata-0226` | 1 | 5870 |
| `qwen4-35b-a3b-q4-xl-strata-0226-p2` | 2 | 5873 |
| `qwen4-35b-a3b-q4-xl-strata-0226-p4` | 4 | 5874 |

The UI and Monitor use `http://192.168.0.181:8000/upstream/<model-id>/`.
llama-swap maps the public selectors to the backend model name
`qwen4-35b-a3b-ud-q4_k_xl`. The existing exclusive GPU routing and
suspend-guard ports cover all three profiles.

## Restore

Restore the [pinned GGUF, projector and prepared model files](strata-0.2.26.md#restore)
at the captured paths. Use the [Strata 0.2.45 restore procedure](strata-0.2.45.md#restore)
with the pinned manifest, which includes the separate Qwen4 engine.
Apply the captured profiles using Chezmoi and restore the llama-swap
configuration and suspend guard from the
[local AI instructions](README.md#qwen4-35b-a3b-q8-xl).

## Verification

The stable release feed, Qwen4 engine archive digest, manifest signature and
packaged engine file hashes passed verification. On each route, llama-swap
served the HTML, 18 assets, health and Monitor metrics on LAN port 8000 with
a matching browser Origin. Each route reported engine 0.1.97 and a
524,288-token context, answered an arithmetic prompt and identified a
synthetic red image. Parallel 2 and Parallel 4 showed all their slots
processing requests concurrently. The engine logs reported native layer
split and MTP. Prompts near the full context cap were not exercised.
