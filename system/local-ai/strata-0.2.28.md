# Strata 0.2.28 single-GPU Flash Next

Strata Terminal 0.2.28, Control 0.1.75.2 and Qwen CUDA 13 engine 0.1.73
are installed side by side under `~/.local/share/strata-0.2.28`. The profile
reuses the existing [Unsloth UD-IQ3_XXS weights and native pack](strata-unsloth-0211.md).
It targets physical GPU 1, with one request slot, a 262,144-token context,
4,096-token prefill chunks, INT8 KV and MTP4. The bundled 0.1.73 vision reader
encodes images on the CPU with a 1,024-token per-image limit. It uses the
[existing BF16 vision projector](../../models/strata.json).

The selector is `qwen3.8-flash-next-ud-iq3-xxs-0228-1gpu`. Its backend
listens on loopback port 5875, which the suspend guard covers. The
llama-swap matrix permits this selector to run alongside `comfyui-direct3d-v3`
on GPU 0. All other routes run alone. The LAN URL
for the UI and Monitor tab is
<http://192.168.0.181:8000/upstream/qwen3.8-flash-next-ud-iq3-xxs-0228-1gpu/>.

## Restore

Restore the UD-IQ3_XXS assets, BF16 vision projector and captured configuration with
the normal dotfiles setup. From the repository root, apply the
[pinned release manifest](strata-0.2.28.json) to a fresh runtime directory.

```bash
python - <<'PY'
import hashlib, json, pathlib, tarfile, urllib.request

release = json.loads(pathlib.Path("system/local-ai/strata-0.2.28.json").read_text())
base = pathlib.Path(release["directory"]).expanduser()
cache = pathlib.Path("~/.cache/strata-0.2.28-downloads").expanduser()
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
sudo install -m755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

## Verification

The stable release feed signature (sequence 149), both archive digests, the
engine manifest signature and all packaged engine hashes passed verification.
Terminal reports 0.2.28 with Control build 0.1.75.2. Both the retained and
live-derived selector configurations pass the installed llama-swap validator.

The installed llama-swap service on LAN port 8000 served the UI, 14 local
assets, health and Monitor metrics with a matching browser Origin. The engine
reported 262,144 tokens, locked the PLE table in RAM and answered the arithmetic
smoke test. NVIDIA process accounting showed Strata using about 23 GiB on GPU 1.
The port 5875 socket check and 31 suspend-guard regression tests passed.

With the CPU vision reader enabled, the installed LAN route served the HTML,
all 14 local assets and Monitor metrics with a matching browser Origin.
Both the llama-swap chat API and the upstream Strata chat API correctly
identified synthetic solid-color images. Strata health reported vision
enabled and the full 262,144-token limit. A combined image and document
request read all 261,150 input tokens in 191 seconds, identified the image
color and retrieved all three audit codes. GPU 1 peaked at 23,518 MiB
while the ComfyUI route was idle.

With ComfyUI unloaded, a guarded LAN llama-swap request at the 256K
settings read all 262,032 input tokens and retrieved three audit codes in
191 seconds. The PLE table was locked in RAM, GPU 1 peaked at 23,516 MiB,
and system RAM available stayed above 38.5 GiB.

At the earlier 128K cap, with the PLE table locked, a 49,431-token chat request completed
in 37 seconds and returned the expected audit code while ComfyUI generated a
1024×1024 Qwen Image 2.1 INT8 PNG on GPU 0. Both routes were still ready
afterward. Sampled GPU peaks were 15,770 MiB on GPU 0 and 23,514 MiB on GPU 1.
Available system RAM stayed at or above 23,593 MiB. Simultaneous generation
at the 256K settings and the BF16 or prompt-enhancer workflows remain untested.
