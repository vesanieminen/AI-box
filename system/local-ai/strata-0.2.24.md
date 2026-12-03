# Strata 0.2.24 Qwen3.8 Flash Next

Strata Terminal 0.2.24 and the CUDA 13 Qwen engine 0.1.72 are installed under
`~/.local/share/strata-0.2.24`. The sixteen profiles reuse locally stored weights,
tokenizers, projectors and MTP assets. Swift 1.5 uses its own projector and a
native pack generated from its two shards. Swift's first shard contains its
per-layer embedding table. The six Parallel 2 profiles follow
the existing two-slot configurations. No Arch packages are added.

Each profile targets both RTX 3090s, 262144 tokens of configured context, INT8
KV, MTP4, GPU vision and RAM-locked PLE. Q5_K_XL, Q6_K_XL and Q8_0 retain their
64 GiB requested RAM expert budget and SSD streaming. The selected llama-swap
boot unit, 0.2.8 boot preload and default vLLM profile are retained.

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
weights](../../models/README.md#swift-iq3_s-and-qwen-ud-q5_k_xl). Mount `/mnt/data` for the
Unsloth routes. Apply the sixteen captured profiles using Chezmoi.

From the dotfiles checkout, download and verify the vendor archives pinned in
[the release manifest](strata-0.2.24.json), then extract them:

```bash
python - <<'PYRESTORE'
import hashlib, json, pathlib, tarfile, urllib.request

release = json.loads(pathlib.Path("system/local-ai/strata-0.2.24.json").read_text())
base = pathlib.Path(release["directory"]).expanduser()
cache = pathlib.Path("~/.cache/strata-0.2.24-downloads").expanduser()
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
(base / "runtime").mkdir(exist_ok=True)
PYRESTORE
```

Generate the Swift pack with the installed llama.cpp `gguf-py` checkout at
revision `620d2225cc436ab0b001e3200e590e3b286ef9ab`:

```bash
swift_dir="$HOME/.local/share/strata-swift"
strata_terminal="$HOME/.local/share/strata-0.2.24/terminal"
STRATA_GGUF_PY="$HOME/.local/share/llama.cpp/source/gguf-py" \
  "$strata_terminal/python/bin/python3" "$strata_terminal/tools/iq_pack.py" \
  --gguf "$swift_dir"/models/IQ3_S/*00001-of-00002.gguf \
  --out "$swift_dir/packs/iq3_s"
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -m644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -m755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

## Verification

The stable release feed signature (sequence 140), both archive digests, the
engine manifest signature and all packaged engine hashes verified. The CLI
reports Terminal 0.2.24/build 0.1.72. All profile dependencies exist. All three
Swift weight files match their pinned hashes. The 0.2.24 packer reproduced
the installed Swift pack byte for byte. The 67-model selector
configuration validates and all 30 suspend-guard tests pass.

All sixteen routes passed short arithmetic, SSE streaming, synthetic image
recognition and suspend-guard detection through the installed selector. Each
returned its HTML, all 17 static dependencies and monitor metrics through
the LAN address on port 8000 with a browser Origin header. All profiles
reported engine 0.1.72 and a configured context of 262144 tokens. All six
Parallel 2 profiles reported two serving slots and decoded overlapping
512-output-token requests in separate slots.

[Benchmarks for all sixteen profiles](../../docs/benchmarks/strata-qwen-flash-next.md)
cover solo decode at 1K and 8K input, a 32K Q4_K_XL comparison, overlapping
requests, load times, and expert memory use.

The upstream engine's standalone `--help` command crashes while printing
usage. Full-context load, extended load testing and a fresh boot remain
unverified. Validation results are outside Git at
`~/.cache/strata-0.2.24/validation.json`.
