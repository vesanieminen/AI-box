# Completed Unsloth models on Strata 0.2.11

Eight quantizations use the installed Terminal 0.2.11 / CUDA 13 engine 0.1.57,
with separate native packs and profiles. The original IQ3_S routes and 0.2.8
boot preload remain available; the vLLM default and selected boot service are
preserved. The new routes belong to the exclusive GPU group and the suspend
guard includes backend ports 5825–5829 and 5835–5837. The selector unit requires
the second SSD's model mount before startup.

| Quantization | Selector ID | Local port |
| --- | --- | --- |
| UD-IQ3_XXS | `qwen3.8-flash-next-ud-iq3-xxs-0211` | 5825 |
| UD-Q3_K_XL | `qwen3.8-flash-next-ud-q3-k-xl-0211` | 5826 |
| UD-IQ4_XS-v31 | `qwen3.8-flash-next-ud-iq4-xs-v31-0211` | 5827 |
| UD-Q4_K_XL | `qwen3.8-flash-next-ud-q4-k-xl-0211` | 5828 |
| UD-Q5_K_XL | `qwen3.8-flash-next-ud-q5-k-xl-0211` | 5829 |
| UD-IQ4_XS (original revision) | `qwen3.8-flash-next-ud-iq4-xs-0211` | 5835 |
| UD-Q6_K_XL | `qwen3.8-flash-next-ud-q6-k-xl-0211` | 5836 |
| Q8_0 | `qwen3.8-flash-next-q8-0-0211` | 5837 |

Every UI and monitor is exposed to the LAN through llama-swap listening on
`0.0.0.0:8000`, at `http://192.168.0.181:8000/upstream/<selector-id>/`.
Backend servers bind to loopback. Keep only the selected model's Strata tab
open, since another model's polling can cause it to be selected again.

All profiles use GPUs 0 and 1, automatic layer placement, 262144-token context,
INT8 KV, MTP4, GPU vision and a RAM-locked PLE table with unlimited memlock.
The original IQ3_S tuning supplies seven workers, PCIe share 0.35, draft
confidence 0.70, disabled conversation caching, 700 MiB primary reserve and
1136 MiB later-GPU reserve. Q8 uses 768/1204 MiB reserves to keep additional
VRAM headroom. Other settings have not been recalibrated per quant.
Q5, Q6 and Q8 request a 64 GiB host expert budget beside the locked PLE table;
the engine may clamp that budget to available RAM with its safety margin, and
experts outside the RAM/GPU caches stream from the SSD. Q5/Q6 enable Strata's
recommended K-quant prompt kernels and Q8 hyper-connection projections; Q8 uses
its upstream budget-mode environment defaults. The other five retain full
expert arenas, Q8 hyper-connection projections and no route-tail skipping,
following Strata's full-arena Unsloth setup defaults. These entries serve one
request at a time. The separately documented [Parallel 2 profiles](strata-parallel2.md)
remain available for IQ3_S and four Unsloth quantizations through Q4.

## Assets and restore

[Model sources, immutable revisions, sizes and hashes](../../models/strata-unsloth-0211.json)
cover every weight file. The three v3.1 quantizations live on the second SSD
under `/mnt/data/models/strata-unsloth`; Q4/Q5 reuse their existing files under
`~/.local/share/strata-unsloth/models`. The original IQ4_XS, Q6_K_XL and Q8_0
also live on `/mnt/data` at revision `38bb39ee97821de2c9009abb7e93950eec396e66`.
The original IQ4_XS has three shards and is distinct from the four-shard v3.1
route. All eight variants completed download and SHA-256 verification.
Packs are generated under
`/mnt/data/models/strata-unsloth/packs`, approximately 1.39 GiB each, keeping
weights and generated files outside Git. No expert-weight copies are created.
The existing MTP subset, vision projector and bundled expert profile are shared.

Restore the pinned [Strata runtime](strata-0.2.11.md) and model files, mount the
second SSD, and apply the eight captured profiles in
`~/.local/share/strata-0.2.11/config/` with Chezmoi. The packer uses the existing
llama.cpp checkout's `gguf-py` at revision
`620d2225cc436ab0b001e3200e590e3b286ef9ab` (the same pinned source used by the
local llama.cpp installation). Restore that checkout if needed. From the
repository root, generate the packs:

```bash
STRATA_GGUF_PY="$HOME/.local/share/llama.cpp/source/gguf-py" python - <<'PYPACK'
import json, os, pathlib, subprocess
r = json.loads(pathlib.Path('system/local-ai/strata-unsloth-0211.json').read_text())
base = pathlib.Path('~/.local/share/strata-0.2.11').expanduser()
for route in r['routes']:
    cfg = json.loads(pathlib.Path(route['profile']).read_text())
    args = cfg['args']
    subprocess.run([str(base / 'terminal/python/bin/python3'),
                    str(base / 'terminal/tools/iq_pack.py'),
                    '--gguf', args[args.index('--native') + 1],
                    '--out', route['pack'], '--compat-bf16'], check=True)
PYPACK
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -m644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -m755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo install -m644 system/local-ai/etc/systemd/system/llama-swap.service /etc/systemd/system/llama-swap.service
sudo systemctl daemon-reload
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

As in upstream's Unsloth setup, `--compat-bf16` converts small projections into
the engine's BF16/F16 forms with rounding. Expert and PLE-table bytes remain
unchanged. Each pack's `conversions.json` records exact and rounded conversions;
the quantizations are not replaced with the original IQ3_S model's dense weights.

## Verification

All eight packs were built from their respective complete shards with the pinned
runtime and `--compat-bf16` policy. Eight profiles have been captured. All eight
variants completed SHA-256 verification in the sequential queue; the 15 shards
for original IQ4_XS, Q6_K_XL and Q8_0 were additionally checked against their
pinned sizes before packing. The ten existing Q4/Q5 shards were independently
rehashed during their installation and matched their pinned SHA-256 values.

The installed selector and suspend guard match their retained templates; both
services are active. Selector validation passes, and all 30
suspend-guard tests pass. The service's second-SSD mount dependency and 0.2.8
boot preload are retained.

All eight Unsloth routes are advertised and loaded on both GPUs with
262144-token configured context, INT8 KV and engine 0.1.57. Every route passed
arithmetic (323), SSE streaming, synthetic red-image recognition, and LAN HTML,
all 12 linked assets and browser-Origin monitor metrics through port 8000.
For the three final entries, the installed guard detected active backend
connections while text streamed. The selected IQ3_S Parallel 2 profile is
restored after the checks. These are short-request checks, not full-context
capacity tests.

Q5/Q6/Q8 request a 64 GiB expert budget, but the engine clamps it to available
RAM with 4 GiB headroom and its internal margin. Observed allocation:

| Profile | RAM expert cache | Expert data remaining in SSD tier |
| --- | --- | --- |
| Q5 | 57.76 GiB | about 7.2 GiB |
| Q6 | 57.05 GiB | about 18.1 GiB |
| Q8 | 57.94 GiB | about 33.6 GiB |

These are separate from the locked PLE table and GPU expert cache. Q6/Q8
whole-machine RAM snapshots were about 122 GiB of 125.7 GiB. Both can perform
substantial SSD reads during prompt handling, vision and cache misses; their
startup logs also identify borrowed prompt-cache slots with no RAM copy.
They are bounded-memory serving profiles rather than fully resident models.

The 128-output-token streaming smoke requests measured 107.4 decode tok/s for
original IQ4_XS, 20.8 for Q6 and 8.1 for Q8. These single short observations
are not a controlled benchmark: cache state and SSD reads materially affect
latency. Q8 retains 768/1204 MiB GPU reserves and reported 621 MiB primary GPU
headroom in its final verification; no low-VRAM warning appeared on that run.

Full-context capacity, long-prompt throughput, sustained load, long-session RAM
headroom and per-quant tuning remain unverified. Validation artifacts and logs
stay outside Git in `~/.cache/strata-unsloth-routes/` and
`~/.cache/strata-remaining-routes/`.
