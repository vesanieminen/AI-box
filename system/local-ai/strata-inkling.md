# Inkling 2 Mini SQ-20 on Strata 0.2.21

Strata Terminal 0.2.21 and the native CUDA 13 Inkling engine 0.1.67 are installed
under `~/.local/share/strata-0.2.21`. SQ-20 and the BF16 Vision add-on total
19,983,212,544 bytes on the model NVMe at `/mnt/data/models/strata-inkling`.
The captured profile uses automatic layer splitting across both RTX 3090s,
Vision, FP8 KV, one request slot and a 1,048,576-token configured context.
DSpark is off because the CUDA layer-split backend does not support it.

The prepared selector ID is `inkling-2-mini-sq-20`. Its exclusive GPU group manages
the loopback backend on port 5846. The browser UI and monitor use
`http://192.168.0.181:8000/upstream/inkling-2-mini-sq-20/`.
The suspend guard template includes this backend port. Close other model UIs
before switching. The existing boot preload and vLLM profile are retained.

## Restore

Download the [pinned model files and tokenizer](../../models/strata-inkling.json) to
the mounted NVMe from the dotfiles checkout:

```bash
python scripts/download-strata-models.py models/strata-inkling.json \
  --status ~/.cache/strata-inkling-restore.json
```

Restore the [pinned runtime](strata-inkling.json) and extract the tokenizer:

```bash
python - <<'PYTHON'
import hashlib
import json
from pathlib import Path
import tarfile
from urllib.request import urlretrieve

r = json.loads(Path('system/local-ai/strata-inkling.json').read_text())
base = Path(r['directory']).expanduser()
cache = Path('~/.cache/strata-inkling-restore').expanduser()
cache.mkdir(parents=True, exist_ok=True)
for package in r['packages']:
    archive = cache / package['name']
    urlretrieve(package['browser_download_url'], archive)
    assert archive.stat().st_size == package['size']
    with archive.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == package['digest'].split(':')[1]
    target = base / package['directory']
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as bundle:
        bundle.extractall(target, filter='data')
PYTHON
base="$HOME/.local/share/strata-0.2.21"
models=/mnt/data/models/strata-inkling
mkdir -p "$base/runtime"
python "$base/terminal/tools/inkling_tokenizer.py" \
  --strata "$models/Inkling-2-Mini-SQ-20.strata" --hf-json "$models/tokenizer.json" \
  --out "$base/tokenizers/inkling"
```

Apply the captured profile with Chezmoi. Install the retained selector and
suspend-guard templates using the [AI service restoration instructions](README.md).

## Verification

The model files match their pinned whole-file SHA-256 hashes. The CUDA 13
engine and Control archive checksums match the official release. The Strata
release feed signature (sequence 133, key `5d1bc23abbeffd0d`), component
manifest signature and engine file hashes verify. The tokenizer was built from
the verified companion tokenizer and the embedded SQ-20 chat template.

LAN activation requires administrative access. The launch profile and system
templates are staged. GPU inference, full-context capacity, vision, throughput,
and LAN browser UI, assets and monitor remain unverified.
