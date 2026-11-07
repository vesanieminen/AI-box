# Completed Unsloth models on Strata 0.2.11

Five quantizations use the installed Terminal 0.2.11 / CUDA 13 engine 0.1.57,
with separate native packs and profiles. The original IQ3_S routes and 0.2.8
boot preload remain available; the vLLM default and selected boot service are
preserved. The new routes belong to the exclusive GPU group and the suspend
guard includes all five backend ports. The selector unit requires the second
SSD's model mount before startup.

| Quantization | Selector ID | Local port |
| --- | --- | --- |
| UD-IQ3_XXS | `qwen3.8-flash-next-ud-iq3-xxs-0211` | 5825 |
| UD-Q3_K_XL | `qwen3.8-flash-next-ud-q3-k-xl-0211` | 5826 |
| UD-IQ4_XS-v31 | `qwen3.8-flash-next-ud-iq4-xs-v31-0211` | 5827 |
| UD-Q4_K_XL | `qwen3.8-flash-next-ud-q4-k-xl-0211` | 5828 |
| UD-Q5_K_XL | `qwen3.8-flash-next-ud-q5-k-xl-0211` | 5829 |

Every UI and monitor is exposed to the LAN through llama-swap listening on
`0.0.0.0:8000`, at `http://192.168.0.181:8000/upstream/<selector-id>/`.
Backend servers bind to loopback. Keep only the selected model's Strata tab
open, since another model's polling can cause it to be selected again.

All profiles use GPUs 0 and 1, automatic layer placement, 262144-token context,
INT8 KV, MTP4, GPU vision and a RAM-locked PLE table with unlimited memlock.
The original IQ3_S tuning supplies seven workers, PCIe share 0.35, draft
confidence 0.70, disabled conversation caching, 700 MiB primary reserve and
1136 MiB later-GPU reserve. These values have not been recalibrated per quant.
Q5 limits the host expert budget to 64 GiB beside the locked PLE table, enables
Strata's recommended K-quant prompt kernels and Q8 hyper-connection projections.
The other four retain full expert arenas, Q8 hyper-connection projections and
no route-tail skipping, following Strata's full-arena Unsloth setup defaults.

## Assets and restore

[Model sources, immutable revisions, sizes and hashes](../../models/strata-unsloth-0211.json)
cover every weight file. The three v3.1 quantizations live on the second SSD
under `/mnt/data/models/strata-unsloth`; Q4/Q5 reuse their existing files under
`~/.local/share/strata-unsloth/models`. The other three variants (IQ4_XS, Q6_K_XL and Q8_0) are now
fully downloaded and hash verified; their serving routes remain outstanding. Packs are generated under
`/mnt/data/models/strata-unsloth/packs`, approximately 1.39 GiB each, keeping
weights and generated files outside Git. No expert-weight copies are created.
The existing MTP subset, vision projector and bundled expert profile are shared.

Restore the pinned [Strata runtime](strata-0.2.11.md) and model files, mount the
second SSD, and apply the five captured profiles in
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

All five packs were built successfully from their respective complete shards.
The v3.1 downloads passed SHA-256 checks in the sequential queue. The selector
configuration validates with five additional routes, the service unit validates, and all
30 suspend-guard tests pass. Five profiles have been captured. All ten existing Q4/Q5
files were rehashed and match their pinned SHA-256 values.

The installed selector, suspend guard and service unit match the retained
templates. All five routes are advertised, and each loaded on both GPUs with
262144-token context and engine 0.1.57. Every route passed arithmetic (323),
SSE streaming (STREAM_OK), red-image vision and LAN HTML, all 12 linked assets
and browser-Origin metrics checks through port 8000. Logs confirm the PLE
tables locked in RAM. The original IQ3_S 0.2.11 route was restored afterward;
its loaded health was confirmed. All eight queued variants have since completed
download and SHA-256 verification. The boot
default remains 0.2.8, and the service's second-SSD mount dependency is installed.

Q5's requested 64 GiB resident budget was clamped by the engine to 57.76 GiB
with 4 GiB headroom and its internal margin. Both GPU caches held about
26.6 GiB of experts and about 7.2 GiB remained in the SSD file tier. Its startup
log notes that lending expert-cache slots for long prompt chunks can require
additional SSD reads. Short chat and vision requests passed; Q5 is not fully
resident and its long-prompt throughput has not been measured.

Full-context and sustained-load tests and per-quant tuning remain outstanding.
Validation artifacts are kept outside Git under
`~/.cache/strata-unsloth-routes/`.
