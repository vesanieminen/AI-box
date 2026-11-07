# Strata 0.2.11: two simultaneous conversations

Five optional llama-swap entries run the installed Strata Terminal 0.2.11 /
CUDA 13 engine 0.1.57 with `"parallel": 2`. Each reuses its original model
weights, pack, tokenizer, vision projector and MTP subset. Separate profiles,
model IDs, engine logs and loopback ports let the original one-request profiles
remain selectable. No packages or additional model weights are installed.

| Quantization | Selector ID | Backend port | Profile basename |
| --- | --- | --- | --- |
| IQ3_S | `qwen3.8-flash-next-iq3-s-0211-p2` | 5830 | `qwen-iq3-s-p2.json` |
| UD-IQ3_XXS | `qwen3.8-flash-next-ud-iq3-xxs-0211-p2` | 5831 | `ud-iq3-xxs-p2.json` |
| UD-Q3_K_XL | `qwen3.8-flash-next-ud-q3-k-xl-0211-p2` | 5832 | `ud-q3-k-xl-p2.json` |
| UD-IQ4_XS-v31 | `qwen3.8-flash-next-ud-iq4-xs-v31-0211-p2` | 5833 | `ud-iq4-xs-v31-p2.json` |
| UD-Q4_K_XL | `qwen3.8-flash-next-ud-q4-k-xl-0211-p2` | 5834 | `ud-q4-k-xl-p2.json` |

Profiles live in `~/.local/share/strata-0.2.11/config/`. Apart from `parallel`
and the route-specific model name, port and log path, each profile is identical
to its single-request counterpart. The two GPUs, automatic layer split, 256K
configured context, INT8 KV, MTP4, RAM-locked PLE and existing quant-specific
settings are retained. Strata applies its bundled parallel scheduling defaults.
No additional batching, draft or experimental environment overrides are added.

The selector displays these entries as **Parallel 2**. All five belong to the
existing exclusive GPU group: only one model profile is loaded at a time, with
up to two conversations served by that instance. Requests beyond the effective
slot count wait in Strata. Llama-swap's per-model concurrency limit is not set.
The selected boot service, IQ3_S 0.2.8 preload and default vLLM profile are retained.
The installed AI-aware suspend guard includes backend ports 5830–5834.

Open the UI and monitor at
`http://192.168.0.181:8000/upstream/<selector-id>/`, for example
<http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s-0211-p2/>.
Llama-swap listens on `0.0.0.0:8000`; the backend ports stay on loopback.
Keep only the selected model's UI open to avoid another tab's polling switching
models. API clients use the selector ID in `model` at
`http://192.168.0.181:8000/v1`.

## Restore and validate

Restore the pinned [Strata runtime and IQ3_S assets](strata-0.2.11.md) and
[Unsloth packs and assets](strata-unsloth-0211.md), then apply the five captured
`*-p2.json` profiles with Chezmoi. Mount `/mnt/data` before starting the
Unsloth profiles. Install the retained selector and guard from the repository:

```bash
./scripts/capture.py --check
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
python3 -m unittest discover -s tests -p 'test_ai_idle.py'
sudo install -m644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -m755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

After selecting each route, check `/upstream/<selector-id>/v1/status` through
the LAN address: `concurrency.requested` and `concurrency.serving` must both be
2. The engine may accept fewer slots if memory is insufficient. Send two long
streaming requests with different prompts and inspect `/metrics` for two slots
in the `decoding` state. Verify HTML, linked assets and metrics with a browser
Origin header, and check that active requests on each new port block suspend.

A lone request uses Strata's solo MTP path. Extra slot state still takes memory
from the GPU expert cache and can reduce single-request speed. Concurrent
decoding uses the bundled batch scheduling; retaining `--spec 4` does not
promise four speculative tokens per batch slot. Source details are in
[Strata's batching guide](https://github.com/Niko1221/Strata/blob/main/docs/BATCHING.md).

## Verification

The five profiles differ from their originals only in the intended fields.
The installed selector and suspend guard match the retained templates; both
services are active. Selector validation and all 30 suspend-guard tests pass.
All five entries loaded with engine 0.1.57, configured 262144-token context and
`concurrency.requested = concurrency.serving = 2`. Each passed arithmetic (323)
and two overlapping 512-token SSE requests with completion usage and DONE
markers; metrics showed two slots decoding simultaneously. The installed
suspend guard detected active backend connections on every new profile.
For every route, HTML, all 12 linked assets and monitor metrics returned HTTP
200 via the LAN address on port 8000 with a browser Origin header.
The original IQ3_S 0.2.11 single-request profile was restored after validation;
its loaded health and selector ready state were confirmed.

### Initial IQ3_S comparison

Three greedy 512-output-token streams per profile used the same short Python
list prompt, with a short warm-up request after each load. These are short
initial measurements with adaptive caches, rather than a sustained benchmark.

| Measurement | Original IQ3_S | IQ3_S Parallel 2, one request |
| --- | --- | --- |
| Decode tok/s, three runs | 156.2, 174.6, 161.7 | 138.1, 152.0, 155.6 |
| Median decode tok/s | 161.7 | 152.0 |
| GPU expert cache, MiB | 30402 | 22766 |
| Whole-machine GPU memory used, MiB | 47503 | 47503 |
| Whole-machine RAM used, GiB (snapshot) | 82.5 | 85.5 |

Median solo decode was about 6% lower with Parallel 2. The total VRAM figure
stayed the same because the parallel buffers and slot state displaced about 7.46 GiB of cached experts.
The RAM snapshots are whole-machine observations, not isolated per-slot costs.
Two overlapping 512-token Python/Rust streams measured 80.6 and 84.8 decode
tok/s; combined completion throughput including prompt handling was 158.0
tokens/s. Metrics showed both slots decoding, and the installed suspend guard
reported active backend connections. Concurrent streams reported zero MTP
drafts; the single-request runs used drafts. No quantization or model-quality
comparison was performed.
Full-context capacity, long-history handoffs, sustained load and per-quant
parallel tuning remain unverified. Validation artifacts stay outside Git in
`~/.cache/strata-parallel2/`.
