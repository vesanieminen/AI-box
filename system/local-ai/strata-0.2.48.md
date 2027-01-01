# Consolidated Strata 0.2.48

Strata Terminal 0.2.48 and Control 0.1.100 serve the Flash Next, Qwen4,
DeepSeek, Hy4 and Inkling profiles. The [release manifest](strata-0.2.48.json)
pins each model family's NVIDIA CUDA 13 engine from the signed release feed. All backend
ports bind to loopback and are covered by the suspend guard.

The LAN API uses `http://192.168.0.181:8000/v1`. The chat UI and Monitor are
at `http://192.168.0.181:8000/upstream/<model-id>/`. The boot service
preloads `qwen3.8-flash-next-iq3-s-2gpu`. The single-GPU UD-IQ3_XXS route
can share the machine with Direct3D-V3 on GPU 0.

## Restore

Restore the pinned assets and prepared packs. The
[model inventory](../../models/README.md) records source revisions and
download commands. Flash Next data lives under `~/.local/share/strata`,
`~/.local/share/strata-swift` and `/mnt/data/models/strata-unsloth`. Preserve
the prepared Qwen4 packs under `/mnt/data/models/qwen4-35b-a3b`, the DeepSeek
model and packs under `~/.local/share/strata-deepseek`, and the Hy4 and
Inkling assets on `/mnt/data`.

From the repository root, extract the pinned packages:

```bash
python - <<'PY'
import hashlib, json, pathlib, tarfile, urllib.request

release = json.loads(pathlib.Path("system/local-ai/strata-0.2.48.json").read_text())
base = pathlib.Path(release["directory"]).expanduser()
cache = pathlib.Path("~/.cache/strata-0.2.48-downloads").expanduser()
cache.mkdir(parents=True, exist_ok=True)
for package in release["packages"]:
    archive = cache / package["name"]
    urllib.request.urlretrieve(package["browser_download_url"], archive)
    assert archive.stat().st_size == package["size"]
    with archive.open("rb") as stream:
        assert "sha256:" + hashlib.file_digest(stream, "sha256").hexdigest() == package["digest"]
    target = base / package["directory"]
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as bundle:
        bundle.extractall(target, filter="data")
    if "manifest_sha256" in package:
        manifest = target / "engine-component.json"
        assert hashlib.sha256(manifest.read_bytes()).hexdigest() == package["manifest_sha256"]
(base / "runtime").mkdir(exist_ok=True)
PY

runtime="$HOME/.local/share/strata-0.2.48"
hy4_engine="$runtime/engine/hy4-0.1.100-linux-x86_64-cuda-cuda13"
export_dir=$(mktemp -d)
LD_LIBRARY_PATH="$hy4_engine:$hy4_engine/lib" "$hy4_engine/strata-hy4" \
  --export-tokenizer /mnt/data/models/strata-hy4/Hy4-Flash-SQ-128.strata "$export_dir"
PYTHONPATH="$runtime/terminal/tools" "$runtime/terminal/python/bin/python3" - "$export_dir" "$runtime" <<'PY'
from pathlib import Path
import sys
import hy4_tokenizer

source, runtime = map(Path, sys.argv[1:])
hy4_tokenizer.convert_files(source / "tokenizer.hf.json",
                            source / "chat_template.jinja", runtime / "tokenizers/hy4-flash")
PY
"$runtime/terminal/python/bin/python3" "$runtime/terminal/tools/inkling_tokenizer.py" \
  --strata /mnt/data/models/strata-inkling/Inkling-2-Mini-SQ-20.strata \
  --hf-json /mnt/data/models/strata-inkling/tokenizer.json \
  --out "$runtime/tokenizers/inkling"
```

Apply the captured profiles using Chezmoi and follow
[AI service restoration](README.md#restore-on-a-fresh-omarchy-installation)
to install the llama-swap configuration and service unit.

## Profiles

| Model ID | Slots | Context | Loopback port |
| --- | ---: | ---: | ---: |
| `qwen3.8-flash-next-iq3-s-2gpu` | 1 | 256K | 5851 |
| `deepseek-v4.1-flash-iq2-xs` | 1 | 256K | 5818 |
| `hy4-flash-sq-128` | 1 | 256K | 5844 |
| `hy4-flash-sq-96` | 1 | 256K | 5845 |
| `inkling-2-mini-sq-20` | 1 | 1M | 5846 |
| `qwen3.8-flash-next-iq3-s-mmap` | 1 | 256K | 5808 |
| `qwen3.8-flash-next-iq3-s-ssd-ple` | 1 | 256K | 5815 |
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
| `qwen3.8-flash-next-ud-iq3-xxs-1gpu` | 1 | 256K | 5875 |
| `deepseek-v4.1-flash-iq2-xs-p2` | 2 | 256K | 5825 |
| `inkling-2-mini-sq-20-p2` | 2 | 1M | 5826 |
| `qwen3.8-flash-next-swift-iq3-s-p2` | 2 | 256K | 5820 |
| `qwen3.8-flash-next-q8-0-p2` | 2 | 256K | 5821 |
| `qwen3.8-flash-next-ud-q5-k-xl-p2` | 2 | 256K | 5822 |
| `qwen3.8-flash-next-ud-q6-k-xl-p2` | 2 | 256K | 5823 |
| `qwen3.8-flash-next-ud-iq3-xxs-1gpu-p2` | 2 | 256K | 5824 |
| `qwen3.8-flash-next-iq3-s-ssd-ple-p2` | 2 | 256K | 5829 |
| `qwen3.8-flash-next-iq3-s-mmap-p2` | 2 | 256K | 5830 |

## Verification

The stable release feed signature and pinned package hashes verified.
Each retained route passed LAN HTML, asset and Monitor checks with a
browser Origin header, text inference and its advertised context check.
Vision-enabled profiles passed synthetic image recognition. Parallel
profiles ran requests concurrently in all configured slots. A service
restart verified the boot preload. Near-limit prompts were outside these
checks.

Q8_0 Parallel 2 streamed experts from SSD during the smoke test. Both slots
completed, and the engine reported about two generated rows per second combined.

These Parallel 2 candidates failed validation and are excluded:

- `hy4-flash-sq-128-p2` The native SQ engine reported one serving slot.
- `hy4-flash-sq-96-p2` The native SQ engine reported one serving slot.
