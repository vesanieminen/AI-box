# Strata 0.2.8 additional backends

[Strata 0.2.8](https://github.com/Niko1221/Strata/releases/tag/v0.2.8), Control
0.1.54 and both CUDA 13 engines 0.1.54 use an isolated native installation at
`~/.local/share/strata-0.2.8`. The official bundled Python and GPU libraries
require no additional host packages. Existing Qwen and DeepSeek weights,
tokenizers and packs are shared in place. Binaries, weights, downloads and logs
stay outside Git. [Pinned archive provenance](strata-0.2.8.json) records hashes,
sizes and build IDs.

| Selector entry | Local port | Profile |
| --- | --- | --- |
| `qwen3.8-flash-next-iq3-s-028` | 5822 | Qwen IQ3_S, MTP4, 256K, INT8 KV, GPU vision, PLE in RAM |
| `deepseek-v4.1-flash-iq2-xs-028` | 5823 | DeepSeek IQ2_XS, 256K, two GPUs, TP1, 112 GB expert store |

The profiles retain the validated 0.2.7 tuning, including Qwen's unlimited
memlock and 1136 MiB second-GPU reserve. Tuning has not been recalibrated for
0.1.54. DeepSeek retains its explicit `deepseek41` architecture and text/tools
profile without a vision tower. Both routes belong to the exclusive GPU group;
the automatic suspend guard covers both ports. The selected llama-swap boot
service and default vLLM profile are retained. The boot unit preloads
`qwen3.8-flash-next-iq3-s-028` and requires the native 0.2.8 runtime mount.

Open `http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s-028/`
for the Qwen UI, or choose the new entries in llama-swap. Keep only the selected
model's Strata UI open, because polling an older model's UI can switch it back.

## Restore

Restore existing Qwen and DeepSeek model assets first, then apply the two
Chezmoi-managed profiles under `~/.local/share/strata-0.2.8/config/`. From this
repository root, download and verify the pinned archives and unpack them:

```bash
python - <<'PYRESTORE'
import hashlib, json, pathlib, tarfile, urllib.request
r = json.loads(pathlib.Path('system/local-ai/strata-0.2.8.json').read_text())
base = pathlib.Path(r['directory']).expanduser()
cache = pathlib.Path('~/.cache/strata-0.2.8-downloads').expanduser()
cache.mkdir(parents=True, exist_ok=True)
folders = {'control': 'terminal',
           'engine': 'engine/0.1.54-linux-x86_64-cuda-cuda13',
           'dsv41': 'engine-dsv41/0.1.54-linux-x86_64-cuda-cuda13'}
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
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo install -Dm644 system/local-ai/etc/systemd/system/llama-swap.service /etc/systemd/system/llama-swap.service
sudo systemctl daemon-reload
sudo systemctl restart llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

Restarting the selector unloads its current backend and preloads Qwen 0.2.8;
wait for active inference to finish first. The archives can be removed from
the download cache after successful extraction and verification.

## Verification

The release feed (sequence 117) passed signature verification with the prior
installation's trusted key `5d1bc23abbeffd0d` and a minimum sequence of 115.
All three archives match the signed feed and upstream SHA256SUMS. Both engine
manifests match the signed feed, their signatures verify, and every packaged
file hash passed using Control 0.1.52's verifier. Terminal reports 0.2.8/build
0.1.54; server import and both engine help commands pass. All native library
dependencies resolve and configured model assets are readable. Installed
payloads total 2,070,099,156 bytes (about 1.93 GiB).

The selector configuration validates with 24 routes including the existing
unlisted image applications, and all 28 suspend-guard tests pass. Both profiles
were captured and all 39 managed files match their live sources.

Installed system configuration and suspend guard match the retained templates;
both services are active and the running selector advertises both new entries.
Both models loaded with a 262144-token context and passed arithmetic (323) and
streaming (STREAM_OK) through llama-swap. Qwen passed synthetic red-image vision
and browser-Origin LAN chat. Its metrics confirm engine 0.1.54, INT8 KV, MTP4,
7 workers, PCIe share 0.35, draft confidence 0.70 and disabled conversation
caching; its log confirms the PLE table was locked in RAM. DeepSeek passed an
echo tool call with parsed JSON arguments; DSpark remained automatic and was
not loaded on this hardware.

Both models served LAN HTML and all 11 local CSS/JS assets. An established
connection to each new port was detected by the installed suspend guard.
Qwen-to-DeepSeek switching passed. The selected boot model is now
`qwen3.8-flash-next-iq3-s-028`. The installed boot unit matches the retained
template; llama-swap is enabled and active. A service restart successfully
preloaded this model, with ExecStartPost exiting 0 and loaded health confirming
262144 context and vision. A fresh boot, full-context stability, long-running
performance and DeepSeek tuning for 0.1.54 remain unverified. Validation artifacts
remain outside Git under `~/.cache/strata-0.2.8-validation/`.

## Automatic Qwen tuning

On 2026-10-30, bundled `strata tune auto` completed a quick coding-workload
sweep on engine 0.1.54 in 568.2 seconds across seven engine runs. It used a
20-minute budget, `--no-save` and the existing two-GPU 256K INT8-KV profile,
including GPU vision, the RAM-locked PLE table and retained tuning. The tuner
reported `default_confirmed` / `already_fastest`: no accepted improvement,
no saved preset and no changes to the live profile. This conclusion applies
to the quick search and its tested workloads, not every possible configuration.

The initial baseline median generation rate was 122.8 tokens/second, with warm
prompt processing at 1819.0 tokens/second. Baseline coding-metric spread was
2.14% and end-to-start drift 0.87%. More GPU-resident KV and larger prompt chunks
did not win the coding objective. Draft confidence 0.50 looked faster initially,
but its five-pair confirmation median gain was only 1.67%, below acceptance,
so the existing 0.70 was retained. Answer-changing options were excluded;
thorough-mode-only candidates were not tested.

The transient system tuning job paused llama-swap after checking inference and
the ComfyUI queue were idle, inhibited suspend and inherited unlimited memlock
so the production PLE mode was preserved. It restarted llama-swap after the
sweep; live health confirmed the default Qwen loaded with 262144 context and
vision. The Qwen profile, installed selector configuration and boot unit match
their pre-tuning backups byte for byte. Full report, status, baseline backup and
trial logs remain outside Git at `~/.cache/strata-0.2.8-autotune-qwen/`.
