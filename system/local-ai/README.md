# AI box services

Llama-swap serves the LAN API on port 8000 and manages one model at a time
using the available GPUs. The retained boot unit selects Strata 0.2.8 Qwen3.8 Flash Next IQ3_S with GPU vision.
Other models are available on demand through vLLM, TabbyAPI, SGLang or Strata, using
pinned runtime images and existing local weights. Model switching stops the old container before loading
another model.

## Restore on a fresh Omarchy installation

1. Install the packages in `packages/official.txt` and the AUR additions in
   `packages/foreign.txt`, then apply user settings with Chezmoi. Llama-swap uses
   the normal AUR `llama-swap-bin` package: `yay -S --needed llama-swap-bin`.
   Service paths and container UID/GID target user `vesanieminen` (1000:1000).
   Adjust them for another machine.
2. Restore model weights from a separate backup or follow `models/README.md`.
   Runtime caches can be recreated.
3. Build stable Strata, prepare its model assets, build the beta base image, then
   install Strata 0.2.8 using [the native runtime instructions](strata-0.2.8.md). The boot preload requires that native runtime and its Qwen assets. Then
   create the containers using the declarative Compose file:

```bash
mkdir -p ~/.local/share/vllm/cache/{vllm,triton,huggingface}
sudo systemctl enable --now docker.service
sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml
sudo docker compose -f system/local-ai/compose.yaml build qwen3.8-27b-int8-dflash2 qwen3.8-27b-int8-dflash2-w8
sudo docker compose --project-name local-ai -f system/local-ai/compose.yaml create
```

Compose pins the image digest, inference flags, environment and mounts for each
profile. INT8 uses MTP3; INT4 uses MTP2. The two Qwen 27B profiles advertise a 262144-token context,
use tensor parallelism 2 and FP8 E4M3 KV cache. The Qwen INT8 profile
accepts up to 10 images per prompt; video input remains disabled. A ten-image
chat request through llama-swap was verified successfully. vLLM backends listen only on
localhost ports 5800–5807; EXL3 backends use 5810–5813. `AI_HOME` overrides host mount paths if needed.

4. Install the configuration, units and suspend helper:

```bash
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo install -m644 system/local-ai/etc/systemd/system/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl disable --now vllm-boot.service ollama.service ollama-resume.service
sudo systemctl enable --now llama-swap.service ollama-idle-suspend.service lactd.service
```

The root system service needs Docker access to start and stop the containers;
no user Docker group membership is needed. It regenerates NVIDIA CDI discovery
and validates llama-swap configuration before starting. Its `ExecStartPost`
loads Strata 0.2.4.2 Flash Next IQ3_S through llama-swap and waits for the model health endpoint before
the system service reports startup complete. Container restart is
disabled because llama-swap owns the model lifecycle. The former direct vLLM
boot unit is retained as a disabled alternative; do not start it alongside
llama-swap. Their system units conflict to prevent simultaneous startup.

## Choosing a model

API base URL: `http://192.168.0.181:8000/v1`.
Browser UI: `http://192.168.0.181:8000/ui/`.
Strata chat/monitor/settings UI:
`http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s/`
(keep the trailing slash). Opening it starts Flash Next through llama-swap if
needed. Its backend remains on localhost; the existing LAN port 8000 serves
the UI and its API requests.

The beta UI uses
`http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s-beta/`.
Its API model ID is `qwen3.8-flash-next-iq3-s-beta` at the same `/v1` base URL.
The beta integration is installed and enabled. The retained system unit selects Strata 0.2.8 at boot.

Select `qwen3.8-27b-int8` or `qwen3.8-27b-int4` in the client model dropdown,
or send that ID in the request's `model` field. A request starts the selected
model and waits for it to become ready. The UI supports loading, unloading,
chat testing and viewing runtime logs. `/v1/models` lists all configured models;
`/running` reports the currently loaded/loading model.

```bash
systemctl status llama-swap.service
curl http://127.0.0.1:8000/v1/models
curl http://127.0.0.1:8000/running
```

Loading can take several minutes. The readiness timeout is 900 seconds and the
container stop deadline is 60 seconds. Models stay loaded until a switch,
manual unload or service stop; there is no automatic model-unload TTL.
Restarting llama-swap with the retained system unit preloads Strata 0.2.8 Flash Next IQ3_S. No weights are redownloaded during
normal switching. Configuration is in `etc/llama-swap/config.yaml`; container
definitions are in `compose.yaml`.

### Available model IDs

The routing matrix allows the single-GPU Strata 0.2.45 route and
`comfyui-direct3d-v3` to run together. All other routes run alone.
Switches that require eviction wait for active inference and stop the
previous backend before starting another.

| Model ID | Backend | Context limit |
| --- | --- | --- |
| `qwen3.8-flash-next-iq3-s` | Strata, IQ3_S, MTP4, GPU vision; on demand | 262144 |
| `qwen3.8-flash-next-iq3-s-beta` | Strata 0.2.0-beta, IQ3_S, MTP4, GPU vision; on demand | 262144 |
| `qwen3.8-flash-next-iq3-s-028` | Native Strata 0.2.8, IQ3_S, MTP4, INT8 KV, GPU vision; boot default | 262144 |
| `qwen3.8-flash-next-iq3-s-0242` | Strata 0.2.4.2, calibrated IQ3_S, MTP4, GPU vision; available on demand | 262144 |
| `deepseek-v4.1-flash-iq2-xs` | Native Strata DeepSeek engine 0.1.49.2, IST-DAS 2.25 bpw, text/tools; on demand | 262144 |
| `nemotron-bolt` | llama.cpp CUDA, native IQ2, GPU vision, LiLiCorr DFlash7 | 262144 |
| `glm-5.3-flash-maya-s24` | Project Maya 1.1.13, IQ2_XXS_S, MTP, GPU vision | 262144 |
| `qwen3.8-27b-int8` | vLLM, MTP3, TP2 | 262144 |
| `qwen3.8-27b-int4` | vLLM, MTP2, TP2 | 262144 |
| `qwen3.8-27b-int8-dflash2` | vLLM, shared BF16 DFlash2 draft, TP2 | 212992 |
| `qwen3.8-27b-int8-dflash2-w8` | vLLM, W8 DFlash2 draft, TP2 | 262144 |
| `qwen3.6-35b-a3b-int4` | vLLM, TP2 | 131072 |
| `ornith-1.5-35b-int4` | vLLM, TP2 | 262144 |
| `gemma-4-31b-int4` | vLLM, TP2, automatic KV dtype | 73728 |
| `gemma-4-31b-int8` | vLLM, TP2, automatic KV dtype | 8192 |
| `gemma-4-26b-a4b-exl3` | TabbyAPI / ExLlamaV3, automatic GPU split | 65536 |
| `ornith-1.5-35b-exl3` | TabbyAPI / ExLlamaV3, automatic GPU split | 131072 |
| `ornith-1.5-9b-exl3` | TabbyAPI / ExLlamaV3, automatic GPU split | 131072 |
| `qwen3.8-27b-exl3` | SGLang EXL3, original single-GPU recipe | 212992 |

These are configured limits, not verified end-to-end full-context operation
or quality. Model discovery
advertises each limit before loading through llama-swap capabilities, so clients
can account for the different context sizes. Gemma INT8 uses a smaller context
and 0.96 GPU memory utilization to fit its 16-bit KV cache.
The Gemma 26B 8bpw folder has no weights and is excluded. The shared DFlash2
draft is mounted with its target; it is not listed as a standalone chat model.
The DFlash2 profile uses a locally built image from the same pinned vLLM base.
`images/vllm-qwen-embedding/Dockerfile` connects Qwen's embedding constructor to
vLLM's existing packed-embedding loader. Weights stay unchanged. The BF16 draft
profile uses a 212992-token context, a 2048-token prefill batch and 0.96 GPU
memory utilization. No additional large image download is needed for this build.
[Model author's deployment reference](https://huggingface.co/lued/Qwen3.8-27B-INT8-W8A16-DFlash2/blob/2971c64ba386dd3faa6884cc215f67b3b2477a3e/TECHNICAL.md).

The W8 DFlash2 entry shares the same previously checksum-verified target weights
with the BF16 entry. Its separate 2.02 GiB draft is pinned in `models/vllm.json`.
Target TP2 and seven speculative tokens follow the published deployment.
The W8 entry uses the published community setup for the same target and W8
companion: 262144 tokens, TP2, seven speculative tokens, a 2048-token prefill
batch, four sequences, FP8 E4M3 KV, explicit FlashInfer and 0.975 GPU memory
utilization. Prefix caching is disabled. The recipe requests Mamba `align` and
prefix matching unit 16; vLLM selects Mamba cache mode `none` with prefix caching
disabled. The expandable CUDA allocator uses `max_split_size_mb:512`.
There is no explicit KV-memory cap. The local model IDs, read-only mounts and
localhost port 5807 integrate the recipe with llama-swap.

The dedicated image uses the vLLM 0.27.1 base pinned by digest. Its DFlash2
backport and sampler compatibility shim are vendored unchanged from
`noonghunna/club-3090` revision `33e19a3b282d53990f729601ef45cf4457625be1`,
path `models/qwen3.8-27b/vllm/patches/vllm-dflash2-backport`. The image also applies
the author's Mamba safety patch from revision
`e4d525aa6503d1798a047210225862345b9e1a2e` and the packed-embedding constructor
fix. [The published community deployment](https://github.com/noonghunna/club-3090/discussions/1080)
records its long-context verification and the differences from the original
model-card recipe: the runtime, 0.975 memory budget and disabled prefix caching.
The bundled backport supports both W4 and W8 packed draft projection weights.

Select either DFlash2 ID in the llama-swap UI or the client model selector.
Strata 0.2.8 Flash Next IQ3_S is the retained boot default. Qwen INT8 MTP remains available on its existing vLLM 0.29.0 runtime.
The W8 entry returned the expected short response through llama-swap on this
machine with the desktop stopped. Its KV pool contains 268290 tokens. A
near-maximum-context capacity test completed: 262080 input tokens plus eight
generated tokens, with a correct `4` at the start of the answer to `2 + 2`.
The synthetic prompt repeated a sentence; this verifies capacity, not general
long-context quality. Prefill took 284.6 seconds. Long-context quality and
multimodal behavior remain unverified. The BF16 entry's runtime validation is
outstanding.

Two greedy prose runs with 2048 input tokens and 512 output tokens measured
66.34 and 66.10 decode tokens/second, excluding prefill. End-to-end response
times were 9.09 and 8.98 seconds. These measurements establish local behavior
for that workload; they do not establish a speed advantage over the MTP profile.

This profile was validated with SDDM stopped, leaving both GPUs available for
inference. SDDM remains enabled for normal boot. From SSH or a text console,
stop graphics with `sudo systemctl stop sddm` before selecting the W8 entry.
To restore graphics, finish any active request, unload the model using the
llama-swap UI, then run `sudo systemctl start sddm`. Desktop applications close
when SDDM stops; llama-swap and Docker continue as system services.

TabbyAPI configuration is stored in `etc/tabbyapi/` and mounted by Compose.
Its model loads at process startup, so llama-swap owns all backend lifecycles.
The EXL3 containers use the user configured by their image; the vLLM containers
run as host UID/GID 1000:1000. All containers drop Linux capabilities and set
`no-new-privileges`.
The EXL3 images are the immutable image digests recorded in the SSD recipes;
normal `docker compose ... create` downloads missing runtime images. Model
weights are reused from local folders and never downloaded on a model switch.

### Strata Flash Next with vision

`qwen3.8-flash-next-iq3-s` uses the standard ISTA-DASLab IQ3_S quantization,
Strata v0.1.44.1, automatic splitting across GPUs 0 and 1, four speculative
MTP tokens, INT8 KV cache and 262144 configured context tokens. GPU vision
uses the published BF16 projector, a 700 MiB VRAM reserve and 1024 image tokens.
Model discovery advertises text and image input, text output and `vision: true`.
Backend port 5808 is localhost only. The container explicitly passes the host
and port to `serve.server` and uses the installer's retained config in
`etc/strata/strata-iq3_s.json`. It runs directly without invoking setup during
model switches. Stable is available on demand; the retained system service
preloads Strata 0.2.8 and waits for its health endpoint.
The Strata UI is proxied through the LAN URL above. Its page, JavaScript, CSS,
status/settings endpoints and a chat request with the LAN browser Origin were
verified through the machine's LAN address from this host. Remote-browser
access from 192.168.0.75 is also confirmed by successful page/metrics requests.

The installed image is v0.1.44.1, built from source commit
`296b59d2f73c8f04a805df29c2fa97655adace78`. Runtime telemetry confirms this
version with 262144 context, INT8 KV and MTP4. Text, streaming with final
usage counts and synthetic image-color identification passed through llama-swap.
The v0.1.43.1 image is retained for rollback. Resident-expert mode and
asynchronous updates remain off; sustained performance on v0.1.44.1 has not
yet been benchmarked.

Restore the pinned source and build the official Dockerfile for the RTX 3090:

```bash
git clone https://github.com/Niko1221/Strata ~/Projects/Strata
git -C ~/Projects/Strata checkout 296b59d2f73c8f04a805df29c2fa97655adace78
sudo docker build --build-arg CUDA_ARCHITECTURES=86 -t local-ai/strata:0.1.44.1 ~/Projects/Strata
mkdir -p ~/.local/share/strata
sudo docker run --rm --device nvidia.com/gpu=all \
  -v "$HOME/.local/share/strata:/data" \
  --entrypoint /bin/bash local-ai/strata:0.1.44.1 -lc '
set -e
/opt/strata/.venv/bin/python /opt/strata/setup.py \
  --setup --yes --family qwen --model IQ3_S --gpus 0,1 \
  --context 262144 --vision gpu --data-dir /data \
  --host 127.0.0.1 --port 5808 --no-start
mkdir -p /data/config
cp /opt/strata/strata-iq3_s.json /data/config/
'
sudo install -Dm644 system/local-ai/etc/strata/strata-iq3_s.json \
  "$HOME/.local/share/strata/config/strata-iq3_s.json"
```

The setup downloads missing model assets and generates packs and the MTP draft
subset. Restoring the existing data directory avoids downloading the weights
again. Sources, revisions and published shard hashes are in `models/strata.json`.
No unattended updates are configured: updating requires a deliberate source
update, image rebuild, settings refresh and container recreation.

Verified with the desktop stopped: loading on both RTX 3090 GPUs, text and
image requests through llama-swap, and streaming timing statistics in Activity.
A 111-output-token text test reported 133.8 decode tokens/second and 104.3
prompt tokens/second; short tests do not predict sustained coding performance.
The image test read the letters and digits of `VISION-7426` but replaced the
hyphen with a space. Full-context capacity, long-context quality and operation
with the desktop running remain unverified. Startup loads about 46.84 GiB of
experts into system RAM before filling the GPU expert cache; allow several
minutes when switching to this model.

### Strata 0.2.0-beta alternative

The beta is prepared independently of the on-demand v0.1.44.1 container.
Its Compose file is `~/.local/share/strata-beta/compose.yaml`, its container is
`strata-0.2.0-beta`, and its API/UI address is `http://127.0.0.1:5815`.
It uses both RTX 3090 GPUs, the existing IQ3_S pack and MTP subset, INT8 KV,
262144 context, MTP4 and GPU vision. Existing model assets are mounted read-only;
beta logs and runtime state stay in `~/.local/share/strata-beta/runtime`.
The container runs as UID/GID 1000:1000, matching the owner of its private
configuration and runtime directories. All Linux capabilities remain dropped.
The image makes its public application payload readable by this user and checks
the server's `--help` import and engine/vision executable access as UID 1000
during the build. The image adjustment is retained in
`images/strata-beta/runtime-permissions.patch`.
The beta remains available on demand in llama-swap's exclusive GPU
group, with a 150-second unload deadline and a 120-second Docker stop grace.
It has no container restart policy; the enabled llama-swap service owns startup.
The installed suspend guard includes backend port 5815. The selector and suspend guard match their retained templates, and both services
are active. The retained boot unit selects the native 0.2.8 runtime.

The official CUDA 13 engine package is version 0.1.45.3, build
`f6d65cb58+cuda13.0`; its binary prints `strata 0.1.45`.
The Terminal/server sources are pinned separately to the v0.2.0-beta release
commit `3d1fb48090e8f2cefc22d7b5845fb7f5b71f33fa`.
[Runtime provenance and hashes](../../models/strata-beta.json) record both.
Archive SHA-256, all eight package manifest files, binary dependencies and the
Compose configuration passed validation. The build context includes all 27
required Terminal payload, installer and build inputs from the pinned source.
The Terminal packaging step completed locally with the pinned interpreter,
hash-locked dependencies and runtime import checks. The beta starts successfully
as UID 1000 with GPU vision and the model split across both GPUs. Health and
model discovery confirm 262144 configured context and text/image input. Greedy
text arithmetic returned `323` for 17 times 19; streaming returned `STREAM_OK`
with final usage/timings; a synthetic solid-red image was identified as `Red`.
These short tests validate basic operation, not sustained performance or general
vision quality. Full-context requests and comparative stable/beta performance
remain unverified. Docker image inspection still requires administrator access.

The active beta profile uses the earlier inference settings: the pinned expert
arena, KV fully resident in VRAM, serial decode windows and no parked-conversation
cache. Model weights, MTP4, INT8 KV, 262144 context, automatic layer splitting,
GPU vision and the expert-profile bytes match the stable profile apart from
relocated runtime paths. The nine default sm_86 optimizations remain active.
GPU power limits remain 350 W each. Requests without sampling settings can behave
differently: beta selects model-card defaults, whereas stable defaults to greedy.
Comparisons should explicitly set sampling and thinking on both versions.

Reloading the retained default through llama-swap passed. Live metrics confirm
`arena_mib=47962`, `kv_resident=0`, `conversation_cache_mib=0` and 16187 GPU
expert slots. Text arithmetic returned `323` after restoration. The active file
matches the earlier beta configuration exactly; startup arguments have no
pipeline, KV-streaming, conversation-cache or mmap overrides.

The active file is `~/.local/share/strata-beta/config/strata-iq3_s-beta.json`.
The optional tuning preset is retained alongside it as
`strata-iq3_s-beta-mmap.json`, captured in this repository. It is a complete
alternative config for the same route and container, not a second running model.
It keeps the same model/precision/context and adds:

- `--pipeline-windows 2`: overlap decode windows across the two GPUs.
- `--kv-resident 32768`: keep 32768 KV cells per layer in VRAM and stream the rest
  from RAM (startup reports 1.55 GiB of pinned host KV).
- `--conversation-cache-mib 8192`: up to 8 GiB for parked conversations, allocated
  as needed, with four slots.
- `--mmap-experts`: read the native GGUF shards through the OS file cache rather
  than copying every expert into a pinned arena. No extra `experts.bin` is needed.

The reference is
[geldeki's dual-3090 post](https://x.com/geldeki/status/2112253892121825579),
with the user explicitly retaining 350 W instead of its 280 W cap.
The preset passed reload, text, streaming, synthetic vision, KV streaming and
conversation-cache parking/restoring checks. Available RAM was about 43–45 GiB
including reclaimable file cache. Its pipeline uses the serial path for requests
with repetition penalties; default non-thinking sampling has a presence penalty.
No profile-level penalty override or draft-layer relocation is applied.

Observed llama-swap/Strata timings provide a workload comparison, not a controlled
benchmark. The earlier beta profile had 82 requests and 96201 generated tokens;
the optional preset had 117 requests and 152742 generated tokens at the recorded
snapshot. Generation throughput is total output tokens divided by decode time;
prefill counts only newly processed tokens, excluding cached tokens:

| Metric | Earlier beta (active) | Optional mmap/pipeline preset |
| --- | ---: | ---: |
| Overall generation | 136.3 tok/s | 140.8 tok/s |
| Overall prefill | 1311.7 tok/s | 879.7 tok/s |
| Prefill with at least 4K new tokens | 2378.3 tok/s | 1369.5 tok/s |
| Two uncached approximately 8.4K prompts per profile | 1862.1 tok/s | 1071.2 tok/s |

The retained default favors prompt-processing speed; the optional preset offers
reclaimable RAM with slightly higher generation throughput in those workloads.
The measurements do not isolate the cause because all four settings changed
together. Full-context capacity, full 8 GiB conversation-cache use and controlled
performance comparisons remain unverified.

To select the optional preset, finish active inference, copy it over the active
file and reload through llama-swap:

```bash
cp ~/.local/share/strata-beta/config/strata-iq3_s-beta-mmap.json \
  ~/.local/share/strata-beta/config/strata-iq3_s-beta.json
curl --fail -X POST http://127.0.0.1:8000/api/models/unload/qwen3.8-flash-next-iq3-s-beta
curl --fail --max-time 900 http://127.0.0.1:8000/upstream/qwen3.8-flash-next-iq3-s-beta/health
```

To restore the retained default, copy its plain captured configuration from this
repository, then use the same two reload commands:

```bash
cp ~/Projects/dotfiles/home/dot_local/share/strata-beta/config/private_strata-iq3_s-beta.json \
  ~/.local/share/strata-beta/config/strata-iq3_s-beta.json
```

Restore the beta configuration files with Chezmoi, restore the stable model
assets as above, then prepare the image build context:

```bash
git clone --depth 1 --branch v0.2.0-beta https://github.com/Niko1221/Strata.git ~/Projects/Strata-0.2.0-beta
test "$(git -C ~/Projects/Strata-0.2.0-beta rev-parse HEAD)" = 3d1fb48090e8f2cefc22d7b5845fb7f5b71f33fa
mkdir -p ~/.cache/strata-beta-downloads ~/.local/share/strata-beta/runtime
curl -fL --retry 3 -o ~/.cache/strata-beta-downloads/strata-engine-0.1.45.3-linux-x86_64-cuda-cuda13.tar.gz \
  https://github.com/Niko1221/Strata/releases/download/v0.2.0-beta/strata-engine-0.1.45.3-linux-x86_64-cuda-cuda13.tar.gz
printf '%s  %s\n' 7af23df6ce1e1504554fdde43e7dbb13a68c40223825f6955a8ae5db938a0c18 \
  "$HOME/.cache/strata-beta-downloads/strata-engine-0.1.45.3-linux-x86_64-cuda-cuda13.tar.gz" | sha256sum -c -
mkdir -p ~/.local/share/strata-beta/components/engine/0.1.45.3-linux-x86_64-cuda-cuda13
tar -xzf ~/.cache/strata-beta-downloads/strata-engine-0.1.45.3-linux-x86_64-cuda-cuda13.tar.gz \
  -C ~/.local/share/strata-beta/components/engine/0.1.45.3-linux-x86_64-cuda-cuda13
python ~/Projects/Strata-0.2.0-beta/packaging/package_engine.py --verify \
  ~/.local/share/strata-beta/components/engine/0.1.45.3-linux-x86_64-cuda-cuda13
~/Projects/Strata-0.2.0-beta/docker/build.sh --flavor cuda \
  --engine ~/.local/share/strata-beta/components/engine/0.1.45.3-linux-x86_64-cuda-cuda13 \
  --version 0.2.0-beta --tag local-ai/strata:0.2.0-beta \
  --ctx ~/.cache/strata-beta-build --ctx-only
cp ~/Projects/Strata-0.2.0-beta/docs/TERMINAL_LAUNCH.md \
  ~/.cache/strata-beta-build/terminal-src/docs/TERMINAL_LAUNCH.md
patch -d ~/.cache/strata-beta-build -p1 \
  < ~/Projects/dotfiles/system/local-ai/images/strata-beta/runtime-permissions.patch
sudo docker compose -f ~/.local/share/strata-beta/compose.yaml create --build
```

The last command builds the image and creates a stopped container; it does not
load a model. No new host packages are needed. Finish active requests, stop any
manually started beta, then apply the selector and suspend guard:

```bash
cd ~/Projects/dotfiles
sudo docker stop --time 120 strata-0.2.0-beta
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo install -Dm644 system/local-ai/etc/systemd/system/llama-swap.service /etc/systemd/system/llama-swap.service
sudo systemctl daemon-reload
sudo systemctl enable llama-swap.service
sudo systemctl restart llama-swap.service ollama-idle-suspend.service
```

Restarting llama-swap with this unit preloads Strata 0.2.8. Select
`qwen3.8-flash-next-iq3-s-beta` in a client using
`http://192.168.0.181:8000/v1`, or open the beta UI:
`http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s-beta/`.
Keep the trailing slash. Llama-swap unloads the current model before starting
beta. Select `qwen3.8-flash-next-iq3-s` to switch back. Do not start containers
manually while llama-swap manages them. Port 5815 stays localhost only; LAN
access uses existing port 8000 with no firewall change.

The retained 18-route configuration validates and advertises beta and the new release. Llama-swap
listens on all interfaces at port 8000; beta loaded through the selector with a healthy LAN endpoint. The beta HTML reached the remote browser at 192.168.0.76. A temporary
localhost proxy also verified all four linked JS/CSS assets, API chat and a
UI-path chat with the LAN browser Origin. The installed LAN selector also passed beta HTML, all four linked JS/CSS
assets and UI-path chat with the LAN browser Origin on the tuned profile.

Keep only the selected Strata model's UI open. An open stable UI can poll its
`/metrics` endpoint and switch the GPUs back to stable while beta is loading;
requests for beta assets during that switch return HTTP 409. Close the other
model's UI before loading or reloading beta. The vLLM profiles and automatic
suspend policy are retained.

The retained boot unit now selects Strata 0.2.8. Beta remains an on-demand
alternative; do not keep its model monitor open while using another backend.

### Strata 0.2.4.2 calibrated profile

The separate `strata-0.2.4.2` container uses localhost port 5816 and the
`qwen3.8-flash-next-iq3-s-0242` route. Its monitor is available on all interfaces
through llama-swap port 8000 at
`http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s-0242/`.
Calibration selected PCIe share 0.35 and draft confidence 0.70; the paired
confirmation medians were 141.7 versus 146.1 generation tokens/second (+3.1%).
This calibrated 0.2.4.2 route remains available on demand. The retained boot
unit selects the native Strata 0.2.8 Qwen route. Full-context and fresh-boot
verification remain outstanding.

[Runtime provenance, calibration and restore instructions](images/strata-release/README.md).

### DeepSeek V4.1 Flash IQ2_XS

The native official bundled Terminal and signed DeepSeek engine run independently
of the Qwen containers. The 273.8 GB model download is verified and its 8.6 MiB
pack references existing weights. The profile uses both GPUs in a layer split,
262144 context and a saved 112 GB expert RAM-store limit (decimal GB). The
running engine has loaded 112 GB, preloaded 87.7 GB of hot expert payloads and
completed a short request. Long-session memory headroom, sustained performance
and full-context operation at this limit remain unverified. DSpark remains automatic and does not load on this rig.
The dedicated llama-swap route is `deepseek-v4.1-flash-iq2-xs`, localhost port
5818, in the exclusive GPU group. Qwen remains the retained boot default.
Local text, streaming and tool-call validation passed. The updated selector,
suspend guard and boot unit are installed. Qwen-to-DeepSeek switching, loaded
health and monitor HTML plus all four CSS/JS assets passed through the LAN
listener. DeepSeek is available on demand; fresh-boot verification remains
outstanding.

[Model sources, preparation and integration](../../models/deepseek-v4.1-flash-iq2-xs.md).

### OpenCode clients

On an OpenCode 2.x client, merge [the complete example](examples/opencode.llama-swap.json)
into `~/.config/opencode/opencode.json` or `opencode.jsonc`. It includes 16 model IDs
and their configured context limits under the custom provider `llama-swap`.
The saved example's output budgets use the model catalog's separate output field, bounded by the
configured local context. Qwen3.8 profiles use 32768 output tokens; Qwen3.6
uses 65536; Gemma 4 uses 32768, except the locally constrained Gemma INT8
profile is bounded to 8192. Context limits remain the configured backend sizes.
Input and generated output share the total context, so a prompt reduces the
remaining generation budget. Full-length generation is not verified.
These are client budgets, not verified hard generation limits for the self-hosted
backends. Larger budgets can be configured in OpenCode without adding matching
limits to LiteLLM or llama-swap. The suggested 131072-token Qwen budget is an
optional client choice, not a model maximum; it is not applied by this example.

Sources: [Qwen3.8](https://github.com/anomalyco/models.dev/blob/dev/models/alibaba/qwen3.8-27b.toml),
[Qwen3.6](https://github.com/anomalyco/models.dev/blob/dev/models/alibaba/qwen3.6-35b-a3b.toml),
[Gemma 31B](https://github.com/anomalyco/models.dev/blob/dev/models/google/gemma-4-31b-it.toml),
[Gemma 26B](https://github.com/anomalyco/models.dev/blob/dev/models/google/gemma-4-26b-a4b-it.toml).
The OpenCode card rounds Qwen3.8's 32768-token output to 33K; its 262144-token
context is a different limit. Ornith 1.5 35B's catalog has no output limit,
and no Ornith 1.5 9B catalog entry was found. The example leaves their output
field unspecified, using OpenCode's custom-model fallback rather than claiming
a verified maximum. [OpenCode model fallbacks](https://opencode.ai/v2/docs/models).
No API key is required for the direct LAN endpoint.

The default `qwen3.8-27b-int8` entry explicitly enables text/image input, text
output and tools, with `compatibility.reasoningField: "reasoning_content"`.
Ten small images in one chat request were verified through llama-swap. vLLM
enforces the ten-image limit across the entire prompt, including prior messages;
OpenCode needs no separate image-count setting. Other model entries have not
been given image overrides on the basis of this test.

When using the Raspberry Pi's LiteLLM proxy, keep the client's existing provider
ID (for example `litellm`) and set `settings.baseURL` to
`http://192.168.0.218:4000/v1` and `settings.apiKey` to
`"{env:LITELLM_API_KEY}"`. Provision a valid proxy key outside Git. Merge the
model entries into that provider and select `litellm/qwen3.8-27b-int8` if its ID
is `litellm`. The proxy's own timeout settings remain independent of OpenCode's.

Run `/models` in OpenCode and select a `llama-swap/...` entry. The root `model`
setting sets the default for new work; a session selection takes precedence.
For an existing working provider, keep its provider ID, package and request
settings, update `baseURL` to `http://192.168.0.181:8000/v1`, and merge the example's
`models` entries. Use that provider ID instead of `llama-swap` in model references.
The example's 900000 ms header/chunk timeouts accommodate cold startup.

List these models explicitly: OpenCode's built-in vLLM discovery filters for
`owned_by: vllm`, while llama-swap reports `owned_by: llama-swap`. A custom
provider's explicit model list avoids relying on that filter. Carry over existing
working sampling settings and review tool/reasoning settings when merging the
default Qwen entry. Short generation and
streaming checks do not establish end-to-end agent/tool reliability for each model.

If using the Raspberry Pi's LiteLLM gateway, set the client URL to that gateway's
actual OpenAI-compatible endpoint and use its configured model aliases. LiteLLM's
upstream for this box is `http://192.168.0.181:8000/v1`; provisioning the gateway
and testing its wake-on-WLAN hook are separate from this machine's setup.

The first request after a switch waits for model loading. Set any existing
client/proxy request timeout long enough for cold startup. Only one configured
model runs at a time, shared by all LAN clients.
[OpenCode provider documentation](https://opencode.ai/v2/docs/providers).

### Timing metrics

The vLLM profiles with Activity timing enable `--enable-per-request-metrics`
and `--enable-force-include-usage`. Streaming responses therefore include final
usage and timing data even when the client omits `stream_options.include_usage`.
Clients should still set `stream_options.include_usage: true`; the llama-swap
playground already does so. These flags are part of the recorded Compose
configuration and persist when containers are recreated.

Llama-swap calculates approximate prompt throughput from input tokens and time
to first token, and decode throughput from mean inter-token latency. New requests
populate Activity-table speeds; old requests without timings do not gain them
retroactively. Single-token output may have no decode timing.
[vLLM per-request metrics](https://raw.githubusercontent.com/vllm-project/vllm/v0.29.0/docs/features/per_request_metrics.md).

TabbyAPI explicitly allows request streaming. Its routes set
`stream_options.include_usage: true` automatically, including for clients that
omit it, so its native prompt/decode rates reach llama-swap's Activity view.
SGLang starts with `--enable-metrics`, `--enable-request-time-stats-logging`,
`--stream-response-default-include-usage` and `--enable-cache-report`.
Its OpenAI responses report token usage and cached tokens, while the pinned
SGLang image does not put per-request throughput in the fields llama-swap reads.
Its timing logs and Prometheus metrics are available separately; inspect metrics
through `http://192.168.0.181:8000/upstream/qwen3.8-27b-exl3/metrics`.
Do not interpret a blank Activity speed for that backend as missing streaming.
[TabbyAPI usage](https://github.com/theroyallab/tabbyAPI/wiki/03.-Usage).

OpenCode already requests streaming. Keep using the OpenAI-compatible provider
and the same `/v1` base URL. Generic clients should send `stream: true` and
`stream_options: {"include_usage": true}` when streaming; leave `stream: false`
available for ordinary JSON responses. Streaming changes response delivery and
enables live output; it does not itself increase model generation speed.

Apply the subnet-specific UFW rule in [firewall restoration](../firewall/README.md).
The LAN endpoint has no API key, matching the configured local network access.

## Ollama when needed

Arch's `ollama-cuda` provides `/usr/bin/ollama` and uses
`~/.local/share/ollama/models`. It is a manual alternative and is not a
llama-swap model entry. Stop llama-swap before running Ollama:

```bash
sudo systemctl stop llama-swap.service
sudo systemctl start ollama.service
ollama list
# Switch back:
sudo systemctl stop ollama.service
sudo systemctl start llama-swap.service
```

The system Ollama unit preloads `qwen3.8:3090`. The alternative user unit remains
disabled. Enable `ollama-resume.service` only when choosing system Ollama as the
active backend. The optional LAN proxy remains disabled; its address and gateway
key require provisioning separately.

## Idle, lighting and monitoring

The cloned Omarchy idle plugin publishes desktop activity. The guard requires
15 minutes without desktop or AI activity before suspending. It checks Ollama
connections, backend connections, llama-swap loading/unloading state, in-flight
requests and recent completed inference/model-management requests. Keeping the
UI or model list open does not count as inference activity. Failure to verify
activity prevents suspend. The Stay Awake switch overrides the idle policy.

Connected remote SSH login sessions also block the guard, even when idle,
and reset its 15-minute inactivity timer. Brief SSH reconnect gaps preserve
that grace period after the last observed connection.
Sessions in `State=closing` are ignored: the login has ended, but Orca or other
background processes may remain for reconnection. These processes survive
suspend, but their work pauses until wake; use Stay Awake for unattended tasks
that the AI activity checks do not cover. Unknown session states remain blocking.
The managed
`~/.local/bin/disconnect-ssh` command prints current incoming SSH connection
processes and SSH login sessions (user, remote host and state), then terminates
those sessions and closes the captured SSH connection processes, including
tunnels. It requests sudo privileges when disconnecting. Run it from a local
terminal: an SSH session used to invoke it is also disconnected, and processes
inside terminated login sessions are stopped. The SSH listener stays running
and new connections remain possible.

```bash
~/.local/bin/disconnect-ssh --list  # Print only; --dry-run is equivalent
~/.local/bin/disconnect-ssh         # Print and disconnect current incoming SSH
```

Restore the command with `chezmoi apply` after configuring this dotfiles
checkout. This command does not request suspend or change the guard: desktop
activity, AI activity and Stay Awake continue to apply. Live listing was
verified against two SSH sessions; syntax and mocked list/disconnect checks
passed. Live session termination and subsequent automatic suspend remain
unverified.

Suspend-guard regression tests pass, including closing and connected SSH
sessions, reconnect grace, and the Stay Awake override. The installed guard
matches the retained template and its restarted service is active. Its read-only
diagnostic confirms connected SSH resets the timer to zero and prevents suspend.
Automatic suspend after the new grace period remains unverified end to end.
Install or restore the guard with:

```bash
cd ~/Projects/dotfiles
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl restart ollama-idle-suspend.service
python3 /usr/local/libexec/ollama-idle-suspend.py --check
```

The screensaver is disabled; the lock timeout is 300 seconds. Both settings are
managed by Chezmoi. On a headless machine, review the desktop heartbeat policy.
Persistent network wake is in [network restoration](../network/README.md).

LACT's daemon supplies telemetry and GPU control. Both GPU power limits are
350 W. OpenRGB's desktop autostart entry turns off ASUS RTX 3090 lighting.

GPU Observatory is located at `~/code/gpu-monitor`, outside this repository,
and serves `http://127.0.0.1:8765` when its transient user service is started:

```bash
systemd-run --user --unit=gpu-observatory --property=WorkingDirectory="$HOME/code/gpu-monitor" /usr/bin/python3 "$HOME/code/gpu-monitor/gpu_monitor.py" --interval 2
```

Model weights, runtime logs, caches, generated CDI files, credentials and
application source remain outside this repository. Model provenance and download
commands are in `models/README.md`.

## Validation

Check each model with a short chat request and verify switching stops the
previous container. The suspend guard's regression checks are
`python3 -B -m unittest discover -s tests -v`. A real reboot, full-context model
operation and wake from another LAN device require end-to-end testing.
The vLLM, TabbyAPI and SGLang routes returned short generated responses. INT8 → INT4 →
INT8 switching was verified. Flash Next is the boot default; its health
endpoint was verified with the model loaded and vision enabled. Streaming with automatic final usage was verified across vLLM,
TabbyAPI and SGLang. vLLM and TabbyAPI rates reach Activity; SGLang's native
Prometheus endpoint returns HTTP 200, including generation-throughput metrics.
Other LAN clients successfully reached the API and web UI, including an OpenCode
streaming request.

## Nemotron 3.5 Bolt

The on-demand `nemotron-bolt` profile uses NVIDIA's native IQ2 GGUF and its
matching vision projector, mounted read-only from
`~/.local/share/llama.cpp/models/nemotron-bolt`. Model revisions, sizes,
SHA-256 checksums and resumable download commands are in
`models/nemotron-bolt.json`. Create the directory before running those commands.
No Hugging Face package or host build tools are required.

`images/llama-bolt/Dockerfile` builds llama-server from llama.cpp revision
`620d2225cc436ab0b001e3200e590e3b286ef9ab` (v0.7.0), which includes Bolt support
from PR #30520. The CUDA 12.8.1 build targets the RTX 3090's architecture 86,
uses two compile jobs, and produces a server image without an embedded web UI.
The llama-swap UI remains available. NVIDIA's matching LiLiCorr GGUF draft
is installed in the same model directory and pinned in the model record.

The backend binds only `127.0.0.1:5809`, uses both GPUs with equal layer splitting,
one sequence, 262144 context, FP16 K/V caches, Flash Attention, temperature 1.0
and top_p 0.95. It follows NVIDIA's published 256K recipe: a 4096-token batch,
2048-token microbatch and `draft-dflash` with up to seven draft tokens. Both
target and draft are GPU offloaded. This fits the two RTX 3090s; the measured
loaded allocation after testing was approximately 18.9 and 19.5 GiB. The model
is in the existing exclusive GPU group and has no container restart policy;
llama-swap owns loading and unloading. Flash Next IQ3_S remains the boot default.
The suspend guard includes port 5809 alongside existing backend ports.

Restore after downloading and verifying the target, projector and draft files:

```bash
sudo docker compose -f system/local-ai/compose.yaml build nemotron-bolt
sudo docker compose -f system/local-ai/compose.yaml create nemotron-bolt
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl restart ollama-idle-suspend.service llama-swap.service
```

Select `nemotron-bolt` in the llama-swap UI or set the API request's `model` to
`nemotron-bolt` at `http://192.168.0.181:8000/v1`.

```bash
curl --fail http://127.0.0.1:8000/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"nemotron-bolt","messages":[{"role":"user","content":"What is 2 + 2?"}],"max_tokens":128,"chat_template_kwargs":{"enable_thinking":false}}'
```

All three GGUF files passed size and SHA-256 verification against their pinned
Hugging Face inventory. Compose and llama-swap configuration validation passed.
The image built successfully. Short text generation, streaming with final
usage counts and synthetic image-color identification passed through llama-swap; the red image was identified as red.
Switching between Flash Next and Bolt passed, and the service restart
successfully preloaded Flash Next. All 18 suspend-guard regression tests passed.
A near-limit synthetic request accepted 262012 input tokens and generated the
correct answer `4` to a final arithmetic question. Prefill took 216.0 seconds
(1212.9 tokens/second). This verifies text capacity, not long-context quality
or maximum-context multimodal capacity. General vision quality and tool use
remain unverified.

Two greedy tutorial-generation runs with 2265 prompt tokens and 512 output
tokens each measured 109.0 and 113.2 decode tokens/second, compared with
90.2 and 90.3 without the draft and with q8_0 KV and 2048/512 prefill batches.
The same prompts, temperature 0, seed 42 and disabled thinking were used;
results describe this workload rather than all tasks. Average end-to-end time
was 6.54 versus 7.04 seconds. The full recipe improved decode about 23%, while
prompt processing was slower: the same near-limit prompt took 128.4 seconds
without the draft, versus 216.0 seconds with the full recipe. Runtime defaults
remain NVIDIA's temperature 1.0 and top_p 0.95.

Close Strata UI tabs before selecting Bolt: model-specific upstream requests
from those tabs can request Flash Next again. Use the llama-swap UI to switch
models.

### Project Maya

Project Maya 1.1.13 serves GLM-5.3-Flash Maya-S24 across both RTX 3090 GPUs,
with 262144-token context, MTP drafting and GPU image encoding. Expert weights
are cached across VRAM, pinned RAM and the NVMe. The retained settings leave
1536 MiB of VRAM per card beside the expert pool and request 8 GiB of RAM
headroom for the desktop. Expert caching and prefill are automatic. KV streaming
is enabled with INT8 latent-cache storage (`--kv int8`) and a 32768-position
VRAM window. Sampling defaults to temperature 1.0, top_p 0.95 and high reasoning
effort. Upstream calibration retained `STRATA_GLM_PCIE_SHARE=0.50`; CPU thread
and SSD read settings remain automatic. The backend listens on localhost port 5814; llama-swap
exposes model ID `glm-5.3-flash-maya-s24` through its existing LAN API and
exclusive GPU group. The boot default remains Flash Next IQ3_S.

No configured Arch or AUR package named `project-maya` was available at setup.
The upstream source checkout is retained at `~/Projects/project-maya`, with
Python dependencies, CMake and Ninja in its private `.venv`. CUDA and GCC 15
are existing Arch packages (`cuda`, `gcc15`); CUDA 13.3 requires GCC 15 rather
than this installation's default GCC 16. Model files remain outside Git.

Restore the pinned checkout and build/preparation with:

```bash
sudo pacman -S --needed cuda gcc15 python git
git clone https://github.com/mw00/project-maya.git ~/Projects/project-maya
git -C ~/Projects/project-maya checkout 797819e20fd44dfeb4deeaa8a3b1f3f350407e78
cd ~/Projects/project-maya
./setup.sh --yes --plain --no-start --model Maya-S24 \
  --models-dir "$HOME/.local/share/project-maya/models" \
  --gpus 0,1 --context 262144 --host-compiler g++-15 \
  --vram-reserve-mib 1536 --env STRATA_GLM_RAM_HEADROOM_GB=8 --port 5814
```

Before setup, run the pinned `download_command` entries in
[`models/maya-s24.json`](../../models/maya-s24.json) to restore missing weights.
The upstream setup verifies model hashes and generates its pack/tokenizer.
Restore the managed `~/.config/project-maya/maya-s24.json` through chezmoi
after preparation, then install the llama-swap and suspend-guard templates
using the existing restoration procedure. Llama-swap starts the Python server
as user `vesanieminen` through `setpriv`; the server and its child engine are
stopped together when switching models. There is no separate boot service.

Select the Maya model in `http://192.168.0.181:8000/ui/` or send a chat request
with model `glm-5.3-flash-maya-s24` to the existing `/v1/chat/completions` API.
Once loaded, Maya's own local dashboard is `http://127.0.0.1:5814/`.
Do not start a second standalone copy while another GPU backend is loaded.
The AI-aware suspend guard reads Maya's `/v1/status` inference count and last
request timestamp, alongside llama-swap's loading state and in-flight requests.
Running/queued requests and recent completed chats prevent suspend; idle
dashboard polling does not reset the idle deadline.

All five model/vision files passed size and SHA-256 verification. Upstream
`./setup.sh` completed all eight steps after the downloads, including pack,
tokenizer and vision preparation. `./maya.sh --plain --config
~/.config/project-maya/maya-s24.json --calibrate --no-start` selected PCIe share
0.50 with a confirmed 25.6 tokens/second at 256K on its FP16-KV calibration
workload. The selected CPU/PCIe settings are retained with INT8 KV; their
performance after the cache-format change has not been recalibrated.

The Maya route and inference-aware suspend guard are installed in `/etc` and
`/usr/local`; the running selector exposes 15 models. For restoration or a
configuration update, stop any standalone Maya server before loading the
selector-managed copy; hot reload does not adopt an existing server. Once no
inference is active, install and reload from this repository root:

```bash
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

The hot reload does not change the boot service or run its default preload.

With Maya stopped, rerun the upstream tuners against the retained profile:

```bash
cd ~/Projects/project-maya
./maya.sh --plain --config "$HOME/.config/project-maya/maya-s24.json" --calibrate --no-start
./maya.sh --plain --config "$HOME/.config/project-maya/maya-s24.json" --speed-calibration --no-start
```

The drafting selection was measured with FP16 KV: 1536 generated tokens per
side after an 8192-token document and an uncounted warm-up, using temperature
1.0, top_p 0.95 and high reasoning effort. MTP sustained 24.03 tokens/second;
DFlash2 sustained 17.35. Maya retained MTP. The optional 697 MB DFlash2 file is
checksum-verified and cached, with its source, license and restoration command
in `models/maya-s24.json`; it is not loaded by the retained profile. A future
comparison can use it without another download. CPU thread count and SSD
read chunking remain automatic.

Sustained INT8-KV decode throughput has not yet been benchmarked. The full
model remains on NVMe; VRAM and RAM cache capacities are not disjoint pieces
of the model.

Text capacity passed at 128K with FP16 KV and at 256K with INT8 KV: synthetic
repeated-prose prompts of 130587 and 261651 input tokens each produced the
correct answer `4` to a final arithmetic question. The INT8 256K prompt took
177.3 seconds of prefill (1476 tokens/second). This verifies capacity, not
long-context comprehension.
KV streaming keeps 32768 positions in VRAM and the full latent cache in
pinned RAM (about 1.59 GiB at 262144 tokens with INT8). At the verified reload,
the expert pools held 36.7 GiB in VRAM and 40.9 GiB in pinned RAM. The RAM tier
uses more of available RAM with 8 GiB headroom; loaded cache sizes vary with
other applications.

Text, image and streaming checks passed after the INT8-KV reload.
Standalone and llama-swap-proxied checks passed: health and selector UI HTTP
200, short text generation, streaming with final usage counts, and a synthetic
red image identified as red. Discovery advertises 262144 context tokens and
image input. The installed suspend guard detected real active inference and
the completed-request timestamp; dashboard polling preserved that timestamp.
All 18 suspend-guard regression tests passed. Graceful server shutdown released
its engine and GPU allocation. Maya → Nemotron Bolt → Maya switching passed
through the exclusive group, with the old Maya engine confirmed stopped and
Maya ready at 256K afterward. The retained llama-swap unit selects Strata 0.2.8 Flash Next on boot. Long-context comprehension, maximum-context multimodal capacity,
tool use and general model/vision quality remain unverified.

## Additional Strata 0.2.7 backends

[Strata 0.2.7](strata-0.2.7.md) adds isolated Qwen and DeepSeek 0.1.52
runtimes sharing the existing weights and packs. The `-027` selector entries
use localhost ports 5820 and 5821 and preserve the 0.2.8 boot default.
Both entries passed live text and streaming checks; Qwen vision and DeepSeek
tool calls also passed. See the linked instructions for restoration, validation
and remaining full-context/performance checks.

## ComfyUI GPU switching

The retained selector runs `comfyui_auto` alone. Its native `/comfyui/`
route starts the image container and the local stop helper
drains accepted image jobs before releasing the GPU for chat. Install the
helper and create the container before applying this selector; see
[ComfyUI setup and verification status](../comfyui/README.md).

For simultaneous chat and image work, open [single-GPU Strata](strata-0.2.45.md)
and use the [Direct3D-V3 ComfyUI route](../comfyui/README.md#direct3d-v3-preview).

## Additional Strata 0.2.8 backends

[Strata 0.2.8](strata-0.2.8.md) supplies isolated Qwen and DeepSeek 0.1.54
CUDA 13 engines on localhost ports 5822 and 5823. The additional selector IDs
end in `-028`; both reuse existing model assets and retain the current profiles.
Pinned provenance, restoration and validation are recorded in the linked guide.

## Strata 0.2.11 and sequential Unsloth acquisition

[Strata 0.2.11](strata-0.2.11.md) adds a separate native engine 0.1.57 route
for the current Qwen IQ3_S model on localhost port 5824. The retained 0.2.8
boot preload stays selected. The pinned sequential model queue uses the second
SSD under `/mnt/data/models/strata-unsloth`, reuses existing Q4/Q5 files and
reserves 20% free space. The installed route passed arithmetic, streaming and
image-input checks. All eight queued variants are downloaded and SHA-256
verified. All eight have captured serving profiles and passed live checks.

[Completed Unsloth quantizations on Strata 0.2.11](strata-unsloth-0211.md) add
separate IQ3_XXS, Q3_K_XL, IQ4_XS-v31, Q4_K_XL and Q5_K_XL routes on ports
5825–5829, plus original IQ4_XS, Q6_K_XL and Q8_0 on ports 5835–5837,
with LAN monitors through port 8000. The second SSD holds their
small native packs; Q4/Q5 weights are reused in place. All eight installed routes
passed arithmetic, streaming, vision and LAN HTML/assets/browser-Origin metrics
checks. Q5/Q6/Q8 use bounded RAM and SSD streaming; full-context performance remains
unverified. IQ3_S Parallel 2 is restored; all queued downloads are complete.

[Strata 0.2.16](strata-0.2.16.md) adds separate IQ3_S, UD-IQ3_XXS and original
UD-IQ4_XS routes with CUDA 13 engine 0.1.62, reusing the existing weights and
tuning. The 0.2.8 boot preload remains selected.

## Hy4-Flash SQ-128

[Native Hy4-Flash on Strata 0.2.18](strata-hy4.md) serves verified SQ-128 with
256K context, both RTX 3090s, DFly2 and vision as `hy4-flash-sq-128` on port
5844. An 11 GiB primary-GPU reserve accommodates KV/workspaces and vision.
Text, streaming, image input and LAN UI/assets/monitor checks with a browser
Origin header passed. Full-context capacity and sustained performance remain
unverified. The selected boot preload remains Qwen 0.2.8.

## Hy4-Flash SQ-96 fallback

[The separate SQ-96 profile](strata-hy4-sq96.md) configures a 256K, two-GPU
fallback with DFly2 and vision as `hy4-flash-sq-96` on port 5845. Its pinned
89.58 GB pack shares SQ-128's Engram, vision and tokenizer assets. Acquisition
and live validation status are recorded in the installation instructions.
SQ-128 remains the main Hy4 option.

## Strata 0.2.24 Qwen3.8 Flash Next

[Strata 0.2.24](strata-0.2.24.md) adds sixteen Qwen Flash Next routes with CUDA
13 engine 0.1.72. They cover the standard IQ3_S, Swift 1.5 IQ3_S and all eight
local Unsloth quantizations, with Parallel 2 profiles for the six quantizations
already configured for two requests. LAN UI and monitoring use llama-swap on
port 8000. The 0.2.8 boot preload and default vLLM profile are retained.

## Inkling 2 Mini SQ-20

[Inkling 2 Mini on Strata 0.2.21](strata-inkling.md) prepares SQ-20 with Vision
and a 1,048,576-token configured context across both RTX 3090s. The exclusive
GPU route `inkling-2-mini-sq-20` uses loopback port 5846. On activation, the LAN chat UI and monitor use
`http://192.168.0.181:8000/upstream/inkling-2-mini-sq-20/`.

## Dual RTX 3090 recipes

The [dual-3090 recipes](dual-3090/README.md) retain the 1M Strata Inkling
profile and stage HyperQwen AutoRound-fast with DFlash2 on port 5847 and
official Inkling 2 Mini with the Ampere vLLM overlay on port 5848.
HyperQwen Batch 64 stages GPU 0 and TP2 profiles on ports 5849 and 5850.
The new routes join the exclusive GPU group and the suspend guard. Container provisioning and live LAN route registration are complete. See
the recipe verification for results and outstanding checks.

## Qwen4 35B-A3B Q6 XL

The on-demand `qwen4-35b-a3b-q6-xl` route uses the digest-pinned llama.cpp
`b12973` CUDA image in the exclusive GPU group. Both RTX 3090s share the model
by layer. The Q8 n-gram lookup table stays resident in host RAM. The route
has one slot, a 524,288-token context, FP16 K/V cache and Flash Attention.
The BF16 vision projector enables image input.
Llama-swap fronts the loopback backend on port 5867, which the suspend guard
also monitors. Llama-swap admits up to four Q6 XL requests. The single
llama.cpp slot serves one at a time and queues the others.

Download the three SHA-256-verified assets from the pinned
[Unsloth revision](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c).

```bash
model_dir=/mnt/data/models/qwen4-35b-a3b/gguf
source_url=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c
mkdir -p "$model_dir"
curl -fL -C - -o "$model_dir/Qwen4-35B-A3B-UD-Q6_K_XL-00001-of-00002.gguf" \
  "$source_url/UD-Q6_K_XL/Qwen4-35B-A3B-UD-Q6_K_XL-00001-of-00002.gguf"
curl -fL -C - -o "$model_dir/Qwen4-35B-A3B-engram-Q8_0.gguf_file" \
  "$source_url/engram/Qwen4-35B-A3B-engram-Q8_0.gguf_file"
curl -fL -C - -o "$model_dir/mmproj-BF16.gguf" "$source_url/mmproj-BF16.gguf"
(cd "$model_dir" && sha256sum --check <<'CHECKSUMS'
078773c03d4bbedf5461189204de507bb064c3b6e4cfab6b5b3a24a6d53e7b8d  Qwen4-35B-A3B-UD-Q6_K_XL-00001-of-00002.gguf
0d6fdae2bf06db3dc0275cc307f147b2b4f74d0c1406f22713a6ee45ce4e31ec  Qwen4-35B-A3B-engram-Q8_0.gguf_file
db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e  mmproj-BF16.gguf
CHECKSUMS
)
```

With the route unloaded, restore from the dotfiles repository root.

```bash
sudo docker compose -f system/local-ai/compose.yaml create --force-recreate qwen4-35b-a3b-q6-xl
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

The live API completed text and image requests. The vision test identified a
solid red PNG, and the backend reported vision enabled with a 524,288-token
slot. With the projector loaded, VRAM use was 23,218 MiB on GPU 0 and 21,178 MiB
on GPU 1. A prompt near the full context remains untested.
Four simultaneous LAN requests returned HTTP 200. The backend processed one
and deferred three at peak.

## Qwen4 35B-A3B official FP8 on vLLM

The `qwen4-35b-a3b-vllm-fp8` route serves text with a 49,152-token request
limit, FP8 KV cache and one-token MTP. It uses both RTX 3090s with tensor
parallelism, NCCL GPU peer access disabled, and up to four scheduler slots
sharing the KV pool. The n-gram table stays in host RAM. The digest-pinned
Qwen4 vLLM image uses Marlin for FP8 weights on Ampere. llama-swap controls
the loopback backend on port 5868 in the exclusive GPU group, and the suspend
guard monitors the backend port.

Download the [official FP8 checkpoint](https://huggingface.co/Qwen/Qwen4-35B-A3B-FP8/tree/4d35041fcd017a5608bd83bb65388757919d029c)
at revision `4d35041fcd017a5608bd83bb65388757919d029c`.

```bash
hf download Qwen/Qwen4-35B-A3B-FP8 --revision 4d35041fcd017a5608bd83bb65388757919d029c --local-dir /mnt/data/models/qwen4-35b-a3b/vllm-fp8
```

With the route unloaded, restore from the dotfiles repository root.

```bash
sudo docker compose -f system/local-ai/compose.yaml create --force-recreate qwen4-35b-a3b-vllm-fp8
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

The downloaded checkpoint passed SHA-256 verification. The live route
completed a short text request, vLLM reported a 56,344-token shared GPU KV
pool, and LAN-proxied metrics returned HTTP 200 with a browser Origin header.
Loaded VRAM use was 21,712 MiB on GPU 0 and 21,720 MiB on GPU 1. Long-prompt
behavior and throughput remain untested.

## Qwen4 35B-A3B Tech2wild W4A16 on vLLM

The `qwen4-35b-a3b-vllm-w4a16` route serves text at up to 262,144 tokens per
request with four scheduler slots and a shared BF16 KV cache. The checkpoint
uses INT4 routed experts and Qwen's FP8 n-gram table, which vLLM keeps in host
RAM. The digest-pinned Qwen4 image uses tensor parallelism across both RTX 3090s,
NCCL P2P disabled, and one-token MTP. The loopback backend on port 5869 joins
the exclusive GPU group, and the suspend guard monitors that port.

Download the [pinned Tech2wild checkpoint](https://huggingface.co/Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE/tree/ee8dacf40c7a45f43a4ede1843499e99cbfb09b1).

```bash
hf download Tech2wild/Qwen4-35B-A3B-W4A16-FP8PLE --revision ee8dacf40c7a45f43a4ede1843499e99cbfb09b1 --local-dir /mnt/data/models/qwen4-35b-a3b/vllm-w4a16-fp8ple
```

With the route unloaded, restore from the dotfiles repository root.

```bash
sudo docker compose -f system/local-ai/compose.yaml create --force-recreate qwen4-35b-a3b-vllm-w4a16
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

The checkpoint passed SHA-256 verification. vLLM reported a 623,862-token
shared KV pool. A short arithmetic request passed and four overlapping requests
each generated 144 tokens at 472 tokens/s combined, including request overhead.
The model retrieved a passphrase from a 259,998-token prompt in 32.8 seconds.
LAN-proxied metrics returned HTTP 200 with a browser Origin header.

### DFlash2 profile

The `qwen4-35b-a3b-vllm-w4a16-dflash2` route uses the same Tech2wild target,
BF16 KV, 262,144-token context and four scheduler slots. Seven draft tokens
come from the separate RadixArk DFlash2 checkpoint. The profile uses the
Tech2wild Qwen4 hidden-state tap patch with the digest-pinned vLLM image,
NCCL P2P disabled, and the n-gram table in host RAM. The text route joins the
exclusive GPU group and uses loopback port 5871, which the suspend guard monitors.
The Rust frontend includes per-request timing and final streaming usage for
llama-swap's Prefill and Decode columns.

After restoring the Tech2wild target, download the
[pinned drafter](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/tree/cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7)
and prepare the read-only overlay from the
[pinned Tech2wild recipe](https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090/tree/f096eabd229052461170fb5c08299ec042713146).

```bash
draft_dir=/mnt/data/models/qwen4-35b-a3b/radixark-dflash2
hf download RadixArk/Qwen4-35B-A3B-Dflash2 --revision cb9d9b21871526620506c9a6fb4d3f5ffff1bdc7 \
  --local-dir "$draft_dir" --include config.json model.safetensors
(cd "$draft_dir" && sha256sum --check <<'CHECKSUMS'
50dd263ecee4e8e8ec26c1a7c3d3b9630450305483c35cad2f4b60cb7ad3dc9d  model.safetensors
CHECKSUMS
)
recipe_dir=$(mktemp -d)
git clone https://github.com/tonyd2wild/Qwen4-35B-A3B-RTX3090.git "$recipe_dir"
git -C "$recipe_dir" checkout --detach f096eabd229052461170fb5c08299ec042713146
overlay="$HOME/.local/share/vllm/overlays/qwen4-dflash2-f096eabd"
sudo env OUT="$recipe_dir/build" bash "$recipe_dir/patches/apply_dflash2_patch.sh"
mkdir -p "$overlay"
cp -R "$recipe_dir/build/patched/vllm" "$overlay/"
(cd "$overlay" && sha256sum --check <<'CHECKSUMS'
fd15b646f527be29798ac3fcebd1f05607a39af1ae552f9222423d6d039b1e69  vllm/models/qwen4_exp/nvidia/model.py
568db3b2feab89b9b27b3aa29dd0742afb01959082cf1f07c15034226c1b8032  vllm/model_executor/models/config.py
CHECKSUMS
)
sudo docker compose -f system/local-ai/compose.yaml create --force-recreate qwen4-35b-a3b-vllm-w4a16-dflash2
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

The drafter's SHA-256 and both patched file hashes matched the pins. vLLM
reported a 559,177-token shared GPU KV pool and accepted 758 of 1,960 proposed
tokens during the short tests. Four overlapping 256-token coding requests
completed at 633 tokens/s combined, compared with 596 tokens/s using MTP on
the same prompts. The model retrieved a passphrase from a 259,998-token
prompt in 30.5 seconds. LAN-proxied metrics returned HTTP 200 with a browser
Origin header.

## Qwen4 35B-A3B Q8 XL

The `qwen4-35b-a3b-q8-xl` route uses the pinned llama.cpp CUDA image on both
RTX 3090s, a 131,072-token context with FP16 KV, and the BF16 vision projector.
The Q8 n-gram lookup table resides in host RAM and is shared with Q6 XL on
disk. The exclusive GPU group and suspend guard cover loopback port 5872.

Restore the Q8 XL main shard from the
[pinned Unsloth release](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/tree/85a51187d937d87d799be9a10fa30732ee31432c/UD-Q8_K_XL).
Reuse the projector and Q8 n-gram assets from the Q6 XL instructions.

```bash
model_dir=/mnt/data/models/qwen4-35b-a3b/gguf
name=Qwen4-35B-A3B-UD-Q8_K_XL-00001-of-00002.gguf
source_url=https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF/resolve/85a51187d937d87d799be9a10fa30732ee31432c
mkdir -p "$model_dir"
curl -fL -C - -o "$model_dir/$name" "$source_url/UD-Q8_K_XL/$name"
(cd "$model_dir" && sha256sum --check <<'CHECKSUMS'
fd55f4db710a8b485d1cbc9fdf251e3e66291c23b97c7215cd97f327687fa9c7  Qwen4-35B-A3B-UD-Q8_K_XL-00001-of-00002.gguf
CHECKSUMS
)
sudo docker compose -f system/local-ai/compose.yaml create --force-recreate qwen4-35b-a3b-q8-xl
llama-swap -config system/local-ai/etc/llama-swap/config.yaml -validate
sudo install -Dm644 system/local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo install -Dm755 system/local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl kill --kill-whom=main --signal=HUP llama-swap.service
sudo systemctl restart ollama-idle-suspend.service
```

The live LAN API identified a red image, and the backend reported vision
enabled and a 131,072-token context. A prompt near the context limit remains
untested.

[Qwen4 Q4 XL on Strata 0.2.45](strata-qwen4-q4-xl.md) documents the
single-request, Parallel 2 and Parallel 4 routes and their LAN UIs.
