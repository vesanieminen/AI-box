# Hy4-Flash SQ-128 on Strata 0.2.18

Native Hy4 engine 0.1.64 and Terminal/Control 0.2.18 are installed under
`~/.local/share/strata-0.2.18`, alongside existing runtimes. No host packages are
added. The captured profile configures SQ-128 with 262144-token context,
both RTX 3090 GPUs (`--gpus 0,1`), built-in DFly2 speculative decoding and native
vision. `HY4_RESERVE_GB=11` reserves 11 GiB on the primary GPU for KV,
workspaces and the vision encoder, placing more experts in system RAM.
Qwen-specific KV, PLE, MTP and tuning flags do not apply to this engine.

The selector ID is `hy4-flash-sq-128`, backend `127.0.0.1:5844`. It joins the
exclusive GPU group and its active connections are included in the suspend
guard. Its LAN browser UI and monitor use
`http://192.168.0.181:8000/upstream/hy4-flash-sq-128/` through llama-swap on
`0.0.0.0:8000`. Keep only the selected model's Strata UI open: requesting
another model's UI can switch the active model. The selected boot service,
Qwen 0.2.8 boot preload and default vLLM profile are retained.

## Assets and acquisition

[Pinned model provenance](../../models/strata-hy4.json) records the source
revision, exact sizes, SHA-256 hashes and URLs. SQ-128, Engram-Q8 and Vision
total 182,173,601,792 bytes (182.17 GB), stored on the second internal NVMe at
`/mnt/data/models/strata-hy4`. Engram remains on SSD with a small RAM cache;
its 67.58 GB disk size is not an equivalent resident-RAM allocation.

All three assets match their pinned whole-file SHA-256 hashes. Runtime/model
files, tokenizer exports, download checkpoints and validation artifacts
remain outside Git. Acquisition services and their temporary sleep
inhibitors have stopped; normal AI-aware suspend behavior applies.

## Restore

Mount `/mnt/data` and download/verify the pinned assets from the dotfiles checkout:

```bash
python scripts/download-strata-models.py models/strata-hy4.json \
  --status ~/.cache/strata-hy4-download-status.json
```

[Runtime provenance](strata-hy4.json) pins the release archives and SHA-256.
Restore the runtime without changing other Strata installations:

```bash
python - <<'PYRESTORE'
import hashlib, json, pathlib, tarfile, urllib.request
r = json.loads(pathlib.Path('system/local-ai/strata-hy4.json').read_text())
base = pathlib.Path(r['directory']).expanduser()
cache = pathlib.Path('~/.cache/strata-hy4-restore').expanduser()
cache.mkdir(parents=True, exist_ok=True)
folders = {'control': 'terminal', 'engine': 'engine/0.1.64-linux-x86_64-cuda-cuda13'}
for a in r['packages']:
    archive = cache / a['archive']
    urllib.request.urlretrieve(r['download_base'] + a['archive'], archive)
    assert archive.stat().st_size == a['size']
    with archive.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == a['sha256']
    target = base / folders[a['component']]
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as bundle:
        bundle.extractall(target, filter='data')
for folder in ('runtime', 'tokenizers/hy4-export'):
    (base / folder).mkdir(parents=True, exist_ok=True)
PYRESTORE
engine="$HOME/.local/share/strata-0.2.18/engine/0.1.64-linux-x86_64-cuda-cuda13"
LD_LIBRARY_PATH="$engine" "$engine/strata-hy4" --export-tokenizer \
  /mnt/data/models/strata-hy4/Hy4-Flash-SQ-128.strata \
  "$HOME/.local/share/strata-0.2.18/tokenizers/hy4-export"
PYTHONPATH="$HOME/.local/share/strata-0.2.18/terminal/tools" \
  "$HOME/.local/share/strata-0.2.18/terminal/python/bin/python3" - <<'PYTOKENIZER'
from pathlib import Path
import hy4_tokenizer
base = Path.home() / '.local/share/strata-0.2.18/tokenizers'
hy4_tokenizer.convert_files(base/'hy4-export/tokenizer.hf.json',
                           base/'hy4-export/chat_template.jinja', base/'hy4-flash')
PYTOKENIZER
```

Apply the captured profile with Chezmoi, then validate and install the retained
selector and suspend-guard templates using the standard
[service restoration instructions](README.md). The existing llama-swap unit
already requires `/mnt/data` through its model-storage dependency.

## Verification

The two runtime archives match GitHub's published SHA-256. Signed feed sequence
130 verifies with trusted key `5d1bc23abbeffd0d`; the native engine manifest
matches the signed feed and its signature and every packaged file hash pass.
Terminal reports 0.2.18/build 0.1.64. Tokenizer extraction from the model's
independently SHA-256-checked manifest passes. The 45-model selector template
validates and all 30 suspend-guard tests pass.

All three model files match their pinned whole-file SHA-256 hashes and the
live llama-swap route is registered. The native engine loads on both GPUs at
configured 262144-token context. With the retained reserve, expert pools hold
29.85 GB in VRAM and 75.91 GB in pinned system RAM; the primary GPU has about
3.9 GiB free after loading. Arithmetic, SSE with completion usage, red-image
recognition, LAN HTML, all 14 linked assets and monitor metrics passed
with a browser Origin header. The installed suspend guard detected the
active stream. Both GPU allocations were verified through nvidia-smi.
Validation artifacts remain outside Git at
`~/.cache/strata-hy4-task/validation.json`. These are short-request checks,
not full-context tests.

The current native monitor reports `hy4-serve-0`, backend `hip` and drafting
`off` in generic metadata fields. The signed package and CLI identify CUDA 13
engine 0.1.64; the native engine advertises `drafter=dfly2`, and its run log
confirms speculative draft/verify execution. These metadata labels do not
reflect the actual installed backend or drafting state.

Full-context capacity, long-context quality, sustained throughput, tuning and
a fresh-boot check of this route remain unverified.
