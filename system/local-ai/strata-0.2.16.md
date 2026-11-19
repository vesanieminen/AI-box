# Strata 0.2.16

Terminal/Control 0.2.16 (build 0.1.62) and CUDA 13 engine 0.1.62 are installed
under `~/.local/share/strata-0.2.16`. They reuse the existing model weights,
native packs, tokenizer, MTP subset and vision projector. No host packages are
added. The selected llama-swap boot service, 0.2.8 boot preload and default
vLLM profile are retained.

| Quantization | Selector ID | Backend port |
| --- | --- | --- |
| IQ3_S | `qwen3.8-flash-next-iq3-s-0216` | 5838 |
| UD-IQ3_XXS | `qwen3.8-flash-next-ud-iq3-xxs-0216` | 5839 |
| UD-IQ4_XS | `qwen3.8-flash-next-ud-iq4-xs-0216` | 5840 |

UD-IQ4_XS uses the original three-shard revision, rather than the separate
four-shard v3.1 variant. Weight provenance is recorded in
[the model manifest](../../models/strata-unsloth-0211.json) and
[the original IQ3_S record](../../models/strata.json).

Each profile uses both RTX 3090s, automatic layer placement, 262144-token
configured context, INT8 KV, MTP4, GPU vision and RAM-locked PLE with unlimited
memlock. The existing tuning retains seven workers, PCIe fraction 0.35,
draft confidence 0.70, GPU reserves of 700/1136 MiB and disabled conversation
caching. The Unsloth profiles retain their
HC Q8 and disabled route-tail-skip environment settings.

## Parallel 2 profiles

Three additional selector entries serve up to two conversations in one loaded
instance. Each `*-p2.json` profile differs from its single-request profile only
in `parallel: 2`, model name, port and engine log. They share all weights,
packs, MTP and vision assets; no additional packages or model downloads are
required. The original single-request routes remain selectable.

| Quantization | Parallel 2 selector ID | Backend port |
| --- | --- | --- |
| IQ3_S | `qwen3.8-flash-next-iq3-s-0216-p2` | 5841 |
| UD-IQ3_XXS | `qwen3.8-flash-next-ud-iq3-xxs-0216-p2` | 5842 |
| UD-IQ4_XS | `qwen3.8-flash-next-ud-iq4-xs-0216-p2` | 5843 |

The selector labels these routes **Parallel 2**. They belong to the same
exclusive GPU group and expose their UI/monitor through the same LAN proxy.
The suspend guard includes ports 5841–5843. The two slots share the loaded
model; choosing another route unloads that instance. Strata applies its bundled
parallel scheduling defaults. Parallel slot state reduces the GPU expert cache
and can reduce solo-request throughput. Full-context capacity with two busy
slots has not been verified.

llama-swap listens on `0.0.0.0:8000`. Each UI and monitor is exposed at
`http://192.168.0.181:8000/upstream/<selector-id>/`; Strata binds to loopback.
The routes belong to the exclusive GPU group, and their backend connections
are included in the AI-aware suspend guard. Keep only the selected model's
Strata UI open because polling another model's UI can switch models.

## Restore

Restore the shared weights and packs using the
[0.2.11 instructions](strata-0.2.11.md) and
[Unsloth pack instructions](strata-unsloth-0211.md), then apply the three
captured single-request and Parallel 2 profiles with Chezmoi. Archives, exact sizes, SHA-256 digests and
route profiles are pinned in [the release manifest](strata-0.2.16.json).
From the dotfiles checkout:

```bash
python - <<'PYRESTORE'
import hashlib, json, pathlib, tarfile, urllib.request
r = json.loads(pathlib.Path('system/local-ai/strata-0.2.16.json').read_text())
base = pathlib.Path(r['directory']).expanduser()
cache = pathlib.Path('~/.cache/strata-0.2.16-downloads').expanduser()
cache.mkdir(parents=True, exist_ok=True)
folders = {'control': 'terminal', 'engine': 'engine/0.1.62-linux-x86_64-cuda-cuda13'}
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
(base / 'runtime').mkdir(exist_ok=True)
PYRESTORE
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -m644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -m755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

## Verification

Both archives match GitHub's published SHA-256 digests. Feed sequence 128
verifies using the previously installed trusted key `5d1bc23abbeffd0d`, with
minimum sequence 121. The previous Control verifier also validates the new
engine manifest signature and every packaged file hash. The Terminal reports
0.2.16/build 0.1.62 and the engine help command runs successfully.
The 41-model selector configuration validates and all 30 suspend-guard tests
pass. The installed selector and suspend guard match their retained templates;
both services are active. All three models loaded on both GPUs and passed
arithmetic, SSE streaming, synthetic red-image recognition, and LAN HTML,
all 14 linked assets and monitor metrics with a browser Origin header through
port 8000. The installed suspend guard detected each active test stream.
Health and metrics confirm engine 0.1.62, 262144-token configured context,
vision, INT8 KV, MTP drafting and seven workers. These are short-request checks,
rather than full-context tests. Validation artifacts remain outside Git at
`~/.cache/strata-latest-task/validation.json`.
Full-context capacity, sustained performance, retuning and a fresh-boot check
of the added routes remain unverified.

Parallel 2: the 44-model selector configuration validates and all 30
suspend-guard tests pass. The installed selector and guard match the retained
templates and both services are active. All three Parallel 2 routes report
`concurrency.requested = concurrency.serving = 2`. Each passed arithmetic and
two overlapping 512-output-token SSE requests with completion usage and DONE
markers; metrics showed two slots decoding simultaneously. HTML, all 14 linked
assets and monitor metrics returned HTTP 200 through the LAN proxy with a
browser Origin header on every route. The installed suspend guard detected
each active test stream. Full-context capacity and sustained parallel load
remain unverified. Validation artifacts are kept outside Git in
`~/.cache/strata-0216-parallel2/`.
