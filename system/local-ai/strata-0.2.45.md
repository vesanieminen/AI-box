# Strata 0.2.45 single-GPU Flash Next

The active profiles and canonical IDs are documented in the
[Strata 0.2.46 guide](strata-0.2.46.md). This guide records 0.2.45 and its model assets.

Strata Terminal 0.2.45, Control 0.1.97 and the CUDA 13 engine 0.1.97
are installed side by side under `~/.local/share/strata-0.2.45`. The profile
uses the existing [Unsloth UD-IQ3_XXS weights and native pack](strata-unsloth-0211.md)
and [BF16 vision projector](../../models/strata.json). It is configured for
physical GPU 1, one request slot, a 262,144-token context, 4,096-token
prefill chunks, INT8 KV, MTP4 and CPU vision.

The configured model ID is `qwen3.8-flash-next-ud-iq3-xxs-0228-1gpu`.
The backend port is 5875 on loopback. The existing LAN UI and Monitor URL is
<http://192.168.0.181:8000/upstream/qwen3.8-flash-next-ud-iq3-xxs-0228-1gpu/>.

The same release installation also includes the [Qwen4 Q4 XL profiles](strata-qwen4-q4-xl.md),
which use a separate engine from the pinned manifest.

## Restore

Restore the UD-IQ3_XXS assets, BF16 vision projector and captured configuration with
the normal dotfiles setup. From the repository root, apply the
[pinned release manifest](strata-0.2.45.json) to a fresh runtime directory.

```bash
python - <<'PY'
import hashlib, json, pathlib, tarfile, urllib.request

release = json.loads(pathlib.Path("system/local-ai/strata-0.2.45.json").read_text())
base = pathlib.Path(release["directory"]).expanduser()
cache = pathlib.Path("~/.cache/strata-0.2.45-downloads").expanduser()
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

llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -m644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
```

## Verification

The stable release feed signature (sequence 171), both archive digests,
engine manifest signature and packaged engine file hashes passed
verification. The live llama-swap route served the HTML, 18 assets and
Monitor metrics over LAN port 8000 with a matching browser Origin.
The engine answered a text prompt and identified a synthetic red image.
Health reported a 262,144-token cap, the engine locked its PLE table in
RAM and NVIDIA process accounting showed 23,316 MiB on GPU 1.
The full advertised context and simultaneous ComfyUI generation have
yet to be exercised on 0.2.45.
