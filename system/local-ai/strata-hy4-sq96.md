# Hy4-Flash SQ-96 fallback

SQ-96 is a separate fallback for [SQ-128](strata-hy4.md), using the installed
Strata 0.2.18 / native Hy4 engine 0.1.64. No runtime or host packages are added.
The captured `hy4-sq-96.json` profile configures both RTX 3090 GPUs, 262144-token
context, DFly2, native vision and the same 11 GiB primary-GPU reserve for KV,
workspaces and vision. It reuses the existing tokenizer, Engram and vision files.

The selector ID is `hy4-flash-sq-96`, backend `127.0.0.1:5845`. The
selector entry joins the exclusive GPU group; its backend port is included in
the installed suspend guard. The LAN UI and monitor route is
`http://192.168.0.181:8000/upstream/hy4-flash-sq-96/` through llama-swap listening
on `0.0.0.0:8000`. The selected boot service, Qwen boot preload and default
vLLM profile are retained.

## Assets and restore

[The SQ-96 manifest](../../models/strata-hy4-sq96.json) pins revision
`995bac227ab7e0d221772be641e2b5954a9fac06`, the 89,577,742,336-byte file,
SHA-256 and download URL. Its destination is
`/mnt/data/models/strata-hy4/Hy4-Flash-SQ-96.strata`. The already verified
Engram-Q8 and Vision files are shared with SQ-128, using the pins in
[the shared manifest](../../models/strata-hy4.json).

Restore the [existing native runtime](strata-hy4.md#restore), then download
and verify SQ-96 from the dotfiles checkout:

```bash
python scripts/download-strata-models.py models/strata-hy4-sq96.json \
  --status ~/.cache/strata-hy4-sq96-download-status.json
```

Apply the captured SQ-96 profile with Chezmoi. Validate/install the retained
llama-swap and suspend-guard templates following the standard
[service instructions](README.md). The retained `^/metrics$` upstream ignore pattern prevents passive monitor
polling from activating an unloaded model. Opening another model's HTML UI
or sending it an inference request still switches models normally.

The complete SQ-96 file is SHA-256 verified. Download checkpoints, tokenizer
exports and validation artifacts remain outside Git. Acquisition services
and their temporary sleep inhibitors have stopped. Normal AI-aware suspend
behavior applies. SQ-96 is an on-demand fallback; SQ-128 remains the main
Hy4 option.

## Verification

The 46-model selector template validates, all 30 suspend-guard tests pass,
and the captured profile matches the live file.

SQ-96 matches its pinned whole-file size and SHA-256. The live route loads
the native engine on both GPUs at configured 262144-token context with
DFly2 and vision. Arithmetic, SSE with completion usage, red-image
recognition, LAN HTML, all 14 linked assets and monitor metrics
with a browser Origin header passed. The suspend guard detected the active
stream, and nvidia-smi confirmed native engine allocations on both GPUs.
Artifacts remain at `~/.cache/strata-hy4-sq96-task/validation.json`.
Polling inactive SQ-128 metrics was also verified not to switch models.
These are short-request checks; full-context capacity was not tested.

Full-context capacity, sustained performance, a paired SQ-128/SQ-96 benchmark
and a fresh-boot check of the SQ-96 route remain unverified.
