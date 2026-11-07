# Strata 0.2.11

Terminal 0.2.11 / Control and CUDA 13 engine 0.1.57 are installed separately
under `~/.local/share/strata-0.2.11`. No host packages are added. The native
runtime shares the existing Qwen IQ3_S weights, pack, tokenizer, MTP and vision
projector. Its profile retains the two-GPU 256K INT8-KV tuning and RAM-locked
PLE table from 0.2.8; unlimited memlock is inherited from the selector command.

The llama-swap route `qwen3.8-flash-next-iq3-s-0211` uses localhost port 5824,
belongs to the exclusive GPU group, and is covered by the suspend guard. The
selected llama-swap boot service, 0.2.8 boot preload and vLLM profile remain
unchanged. Open the UI through
`http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s-0211/`.
The public monitor/UI is served by llama-swap bound to `0.0.0.0:8000`;
Strata itself listens on `127.0.0.1:5824` behind the proxy. LAN access to the
HTML, all 12 linked assets and metrics with a browser Origin header returned
HTTP 200. Every future Strata installation and model route must provide this
LAN monitor access by default, as recorded in the home and repository agent
instructions. Keep only one model UI open because polling another model's UI
can switch it.

## Restore

Restore the original Strata model assets, then apply the captured profile with
Chezmoi. [Archive provenance](strata-0.2.11.json) pins the official release,
archive sizes and SHA-256 hashes. From the dotfiles checkout:

```bash
python - <<'PYRESTORE'
import hashlib, json, pathlib, tarfile, urllib.request
r = json.loads(pathlib.Path('system/local-ai/strata-0.2.11.json').read_text())
base = pathlib.Path(r['directory']).expanduser()
cache = pathlib.Path('~/.cache/strata-0.2.11-downloads').expanduser()
cache.mkdir(parents=True, exist_ok=True)
folders = {'control': 'terminal', 'engine': 'engine/0.1.57-linux-x86_64-cuda-cuda13'}
for a in r['packages']:
    archive = cache / a['archive']
    urllib.request.urlretrieve(r['download_base'] + a['archive'], archive)
    with archive.open('rb') as stream:
        assert hashlib.file_digest(stream, 'sha256').hexdigest() == a['sha256']
    target = base / folders[a['component']]
    target.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive) as bundle:
        bundle.extractall(target, filter='data')
(base / 'runtime').mkdir(exist_ok=True)
PYRESTORE
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -m644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -m755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

## Verification

Both archives match GitHub's published SHA-256 digests. The release feed
sequence 121 verifies with the previously installed trusted signing key
`5d1bc23abbeffd0d`, with minimum sequence 117. The engine manifest's signature
and every packaged file hash verify using the prior Control verifier. Terminal
reports 0.2.11/build 0.1.57 and the engine help command succeeds. The selector
template validates with 25 routes and all 30 suspend-guard tests pass.

Installed selector and suspend guard match the retained templates; both services
are active. The new route loaded the existing IQ3_S model on both RTX 3090 GPUs
and passed arithmetic (323), SSE streaming (STREAM_OK), and synthetic red-image
vision through llama-swap. Health reports a loaded 262144-token context with
vision; metrics confirm engine 0.1.57, INT8 KV, MTP4, seven workers, PCIe share
0.35 and draft confidence 0.70. The engine log confirms the PLE table locked in
RAM. This checks short requests with a 256K configuration, rather than a full
256K prompt. Full-context stability, long-running performance and retuning
for the new engine remain unverified. Validation results remain outside Git at
`~/.cache/strata-0.2.11-task/validation.json`.

All eight queued variants completed SHA-256 verification on 2026-11-07 at
07:46 Helsinki time. Every expected shard is present with its pinned size and
no partial downloads remain. Separate [Unsloth selector routes](strata-unsloth-0211.md)
serve IQ3_XXS, Q3_K_XL, both IQ4_XS revisions, Q4_K_XL, Q5_K_XL, Q6_K_XL
and Q8_0. All eight passed short text, streaming, image-input and LAN
UI/assets/browser-Origin metrics checks. Q5/Q6/Q8 use bounded RAM with SSD
streaming; long-context stability remains unverified. The download unit has
finished successfully and is inactive; no download sleep inhibitor remains.
The AI-aware suspend guard and llama-swap are active. An actual suspend/resume
cycle after cleanup has not been tested. The current boot default remains 0.2.8.

## Sequential Unsloth downloads

[The manifest](../../models/strata-unsloth-0211.json) records exact revisions,
files, sizes and SHA-256 hashes. New files go on the second SSD, mounted at
`/mnt/data`, under `models/strata-unsloth`. Existing Q4_K_XL and Q5_K_XL files
stay in `~/.local/share/strata-unsloth/models` and are verified in place.
The second SSD must be mounted before running the queue. No SSD is reformatted
and existing assets are retained. The queue reserves 20% of the destination
filesystem's total capacity before each new shard, downloads one file at a
time, resumes partial files, and hardlinks identical verified shards on the
same filesystem. Downloads must finish before preparing and serving these
variants. Full-context performance and sustained-load stability remain unverified.

Order: UD-IQ3_XXS, UD-Q3_K_XL, UD-IQ4_XS-v31, UD-IQ4_XS, UD-Q4_K_XL,
UD-Q5_K_XL, UD-Q6_K_XL, Q8_0. The v3.1 variants use revision
`d96201194f103c906994f283f504209dc8d2a10c`; the older higher quants use
`38bb39ee97821de2c9009abb7e93950eec396e66`, as pinned by Strata 0.2.11.
Q8_0 is supported with a bounded resident expert budget and SSD streaming on
128 GB RAM; its full-resident RAM recommendation exceeds this machine's RAM.

Run or resume from the dotfiles checkout:

```bash
sudo systemd-run --unit=strata-model-downloads --collect \
  --property=Type=exec \
  /usr/bin/systemd-inhibit --what=sleep --mode=block \
  --why='Sequential Strata model downloads' \
  /usr/bin/runuser -u vesanieminen -- \
  /usr/bin/python3 "$PWD/scripts/download-strata-models.py" \
  "$PWD/models/strata-unsloth-0211.json" \
  --status /mnt/data/models/strata-unsloth/download-status.json
journalctl -u strata-model-downloads -f
cat /mnt/data/models/strata-unsloth/download-status.json
```

The transient unit and suspend inhibitor end when the queue finishes or fails;
normal AI-aware suspend behavior resumes. Re-running verifies existing weights
again. Logs, partial files, completion status and all weights remain outside Git.
