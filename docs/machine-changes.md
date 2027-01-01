# Installed configuration

This is the reproducible configuration on top of a default Omarchy installation,
verified on 2026-10-10. Record final installations, retained settings, restoration
instructions and validation here.

## Programs

Install the additions in [official packages](../packages/official.txt) with
`sudo pacman -S --needed $(cat packages/official.txt)`. Pacman resolves dependencies.

| Package | Purpose |
| --- | --- |
| chezmoi | Restore managed user configuration from this repository |
| github-cli | GitHub CLI and HTTPS Git authentication |
| ethtool | Inspect and configure Ethernet wake support |
| lact | GPU control application and `lactd.service` telemetry daemon |
| nvidia-container-toolkit | Expose NVIDIA GPUs to the vLLM container through CDI |
| ollama-cuda | Package-managed Ollama with NVIDIA acceleration |
| openrgb | Turn off ASUS RTX 3090 lighting at desktop login |
| smartmontools | Read SSD SMART health, wear, temperatures and self-test history |
| stress-ng | Manual system stress testing |
| ttf-cascadia-mono-nerd | Configured terminal font |

Install AUR additions with `yay -S --needed geekbench llama-swap-bin`.
Geekbench 7 provides manual benchmarking; llama-swap provides LAN model switching. Package sources and
restoration commands are in [packages](../packages/README.md); installed versions
are recorded in [versions.txt](../packages/versions.txt).

### OpenCode

OpenCode uses Omarchy's default mise installation. Restore its standard launcher
with `omarchy mise install opencode`, then run `~/.local/bin/opencode --version`
to install and select the latest release. The tracked mise configuration retains
`opencode = "latest"`; the stock generated launcher stays outside Git.
Existing OpenCode settings, credentials and session data remain local and
outside this repository.

Verified on 2026-10-29: the standard launcher and shell command report 1.19.5,
mise selects that version, and `opencode models --pure` lists models.
The AUR `opencode-beta` package is confirmed absent. Interactive model inference
has not been tested.

## OS updates

Run `bash -lc 'omarchy update'` as the desktop user. The login shell loads
Omarchy's packaged environment bootstrap, including `OMARCHY_PATH`; the updater
requests sudo for privileged steps. Keep the update running through completion
and answer its reboot prompt when ready.

The update log `/tmp/omarchy-update.log` must be writable by the desktop user.
If it is root-owned, restore ownership with
`sudo chown "$(id -u):$(id -g)" /tmp/omarchy-update.log`.
No packaged Omarchy scripts or privilege rules are customized.

Verified on 2026-11-19: environment preflight, snapshot creation, signing-key
refresh and entry into the full package download phase. Upgrade completion and
post-reboot validation remain outstanding.

## User configuration

Chezmoi manages 26 files. Configure it with `scripts/setup-chezmoi.sh` from this
checkout, review `chezmoi diff`, then run `chezmoi apply` to restore settings.
The capture allowlist is `tracked-files.json`. Python bytecode is excluded;
empty preference files use Chezmoi's `empty_` attribute.

- Super+Shift+S saves a fullscreen screenshot.
- Ghostty and Alacritty use CaskaydiaMono Nerd Font at size 11; Foot uses
  JetBrainsMono at size 11; Kitty uses size 11.
- The screensaver is disabled: `idle.screensaver` is zero, the custom idle
  plugin supports zero as disabled, and the persistent `screensaver-off`
  preference blocks normal screensaver launching. The lock timeout is 300 seconds.
- The custom idle plugin publishes desktop activity to the AI-aware suspend guard.
  Automatic suspend occurs after 15 minutes without desktop or AI activity.
  The guard template ignores ended SSH sessions in `State=closing`, even when
  Orca retains background processes; connected SSH sessions block suspend and
  reset the 15-minute inactivity timer, preserving grace during reconnect gaps.
  SSH reconnect regression tests pass. The installed guard matches the template,
  its restarted service is active, and its read-only diagnostic confirms SSH
  resets the timer and blocks sleep. End-to-end automatic suspend after the
  SSH grace period remains unverified.
  The runtime Stay Awake switch overrides idle behavior and is not managed by Git.
- `~/.local/bin/disconnect-ssh` prints and closes incoming SSH connections and
  login sessions that can block the suspend guard. Use `--list` to inspect them
  without disconnecting. Chezmoi restores the executable; usage and verification
  are in [idle behavior](../system/local-ai/README.md#idle-lighting-and-monitoring).
- OpenRGB's desktop autostart entry turns off ASUS RTX 3090 lighting.
- `~/Documents/Local-AI/Models.html` retains the supplied model catalog. It is a
  reference snapshot, not live service status; model provenance is in `models/`.

## Shell prompt

`~/.config/starship.toml` prefixes every interactive Bash prompt with the short
hostname, including local and SSH sessions. On this machine the prefix is
`ai-box`. Starship rendering was verified; existing shells pick up the change
at the next prompt. The configuration is managed by Chezmoi.

## AI services and models

Follow [AI service restoration](../system/local-ai/README.md) to create the
containers and install the system units. Docker, `llama-swap.service`,
`ollama-idle-suspend.service` and `lactd.service` are enabled. The direct
`vllm-boot.service` is disabled. The retained llama-swap unit preloads Strata 0.2.8 Flash Next IQ3_S on boot and manages
one model at a time; GPU placement follows the selected backend profile.

- Qwen INT8 alternative: `vllm/vllm-openai:v0.29.0`, pinned by digest in
  `system/local-ai/compose.yaml`, serving `lued/Qwen3.8-27B-INT8-W8A16-MTP`.
  It uses both RTX 3090 GPUs, tensor parallelism 2, MTP3 and FP8 E4M3 KV cache.
  The advertised maximum context is 262144 tokens.
- Llama-swap listens on `0.0.0.0:8000`; API base URL is
  `http://192.168.0.181:8000/v1` and browser UI is
  `http://192.168.0.181:8000/ui/`. INT8 and INT4 vLLM backends listen only on
  localhost ports 5800 and 5801. Other vLLM backends use 5802–5807;
  Strata uses localhost 5808; EXL3 backends use 5810–5813. Selecting `qwen3.8-27b-int4` unloads INT8 and
  loads the INT4 MTP2 profile; selecting `qwen3.8-27b-int8` switches back.
  Active inference finishes before a queued switch. Existing OpenCode clients
  keep the same endpoint and select models through `/models`. The persistent UFW rule permits TCP 8000
  from `192.168.0.0/24`. Restore it using [firewall instructions](../system/firewall/README.md).
- Two DFlash2 entries share the previously checksum-verified Qwen3.8 INT8
  target weights: `qwen3.8-27b-int8-dflash2` uses the BF16 draft with 212992-token
  context; `qwen3.8-27b-int8-dflash2-w8` uses the separately downloaded W8 draft
  with 262144-token context. Both target and draft use TP2. The W8 profile has
  a dedicated vLLM 0.27.1 image with the published DFlash2 backport, its sampler
  compatibility shim, the packed-embedding constructor fix and the author's
  Mamba safety patch. Its weight checksum is verified. Runtime caches are separate.
  The W8 entry uses the published community profile (0.975 memory utilization,
  prefix caching disabled) and passed short-response serving with the desktop
  stopped. A synthetic 262080-input-token request generated eight output tokens
  without error; general long-context quality and multimodal behavior remain
  unverified.
  Strata 0.2.8 Flash Next IQ3_S is the retained boot default.
- Strata v0.1.44.1 serves standard Qwen3.8 Flash Next IQ3_S as the on-demand
  `qwen3.8-flash-next-iq3-s` entry, with both RTX 3090 GPUs, MTP4, INT8 KV,
  262144 configured context and GPU vision. Its official Dockerfile is built
  for CUDA architecture 86 from a pinned source revision. The model assets,
  generated packs and MTP subset are in `~/.local/share/strata`, outside Git.
  Text, image input and Activity timing statistics passed through llama-swap
  with the desktop stopped. Full-context capacity and desktop coexistence
  remain unverified. Runtime version and retained settings are verified; text,
  streaming with final usage and synthetic image-color identification passed
  on v0.1.44.1. Sustained performance remains unbenchmarked on this version.
  Resident-expert mode and asynchronous updates remain off. Runtime updates
  are manual. The retained system service waits for
  the Strata 0.2.8 Flash Next health endpoint on startup; a fresh boot remains unverified.
  The suspend guard watches port 5808 as well as the DFlash backend on 5807.
  Strata's web UI is served to the LAN through llama-swap at
  `http://192.168.0.181:8000/upstream/qwen3.8-flash-next-iq3-s/`.
  Page/assets, status/settings and browser-Origin chat passed through the LAN
  address from this host. Browser access from 192.168.0.75 is confirmed by
  successful page/metrics requests. No new listener or firewall rule is needed.
- Strata 0.2.0-beta is installed alongside stable with official engine package
  0.1.45.3 and separate Compose configuration in
  `~/.local/share/strata-beta/compose.yaml`. Port 5815 is localhost only; IQ3_S
  assets are reused read-only and beta runtime state is separate. The container
  runs as UID/GID 1000:1000 with dropped capabilities and readable public image
  payload. Package hashes, local Terminal packaging and Compose validation pass.
  Model loading on both RTX 3090s, health/model discovery, text arithmetic,
  streaming with final usage/timings and synthetic image-color identification
  passed. The active beta uses the pinned expert arena, KV fully in VRAM,
  serial decode windows and no parked-conversation cache; its model, context,
  INT8 KV, MTP4 and expert profile match stable. All nine sm_86 optimizations and
  model-card sampling remain active; both GPUs remain at 350 W. Reload and
  text arithmetic passed; live metrics confirm a 47962 MiB expert arena,
  kv_resident=0, conversation_cache_mib=0 and 16187 expert slots.
  The optional `strata-iq3_s-beta-mmap.json` preset retains two pipeline windows,
  32768 resident KV cells, an 8192 MiB conversation-cache budget and mapped
  experts. It passed text/streaming/vision and cache checks. Recorded generation
  was 136.3 tok/s for the default versus 140.8 for the optional preset, while
  prefill was 1311.7 versus 879.7 tok/s across different observed workloads.
  Preset selection, reload commands and the measurement limits are documented
  in `system/local-ai/README.md`.
  Full-context capacity, general vision quality and comparative performance remain
  unverified. Restoration and manual testing with a sleep inhibitor are in
  `system/local-ai/README.md`; provenance is in `models/strata-beta.json`.
  The beta route `qwen3.8-flash-next-iq3-s-beta` is installed in the exclusive
  llama-swap group, with UI path `/upstream/qwen3.8-flash-next-iq3-s-beta/` on
  existing LAN port 8000 on all interfaces. Port 5815 is in the installed suspend
  guard. Both system templates match live files and both services are active.
  Beta loading through the selector, LAN health and remote beta
  HTML access passed. Installed LAN HTML/assets and browser-Origin chat checks passed. Keep only one Strata model UI open so
  model-specific monitoring requests do not switch to an unwanted backend. Beta
  remains available on demand; the retained boot unit selects Strata 0.2.8.
- Nemotron 3.5 Bolt is installed as the on-demand `nemotron-bolt` entry on
  localhost port 5809, using a dedicated llama.cpp v0.7.0 CUDA image, native IQ2
  target, vision projector and NVIDIA's LiLiCorr draft. All three files are
  pinned and checksum verified. NVIDIA's 256K recipe uses both RTX 3090 GPUs,
  one sequence, FP16 K/V caches, 4096/2048 prefill batches and DFlash7.
  The installed suspend guard includes its port. Text, streaming with final
  usage counts, synthetic image-color identification and model switching passed.
  A near-limit request accepted 262012 input tokens and correctly answered a
  final arithmetic question. General long-context quality, maximum-context
  multimodal capacity and tool use remain unverified. Two 512-token greedy
  runs measured 109.0 and 113.2 decode tokens/second; the detailed benchmark
  and prefill tradeoff are in the service record. Strata 0.2.48 Flash Next IQ3_S is the boot default. The systemd service restart and preload passed.
- Ollama uses `/usr/bin/ollama` and `~/.local/share/ollama/models`. It is a manual
  alternative to llama-swap; its services remain disabled while llama-swap
  manages the GPUs.
  The system unit preloads `qwen3.8:3090` when started.
- The model directories and four Ollama tags are available locally.
  Weights remain outside Git. [Model records](../models/README.md) contain sources,
  pinned revisions and download commands; restoration requires a separate model
  backup or downloading those assets.
- LACT's daemon supplies GPU control and telemetry. Both GPU power limits are 350 W.
- GPU Observatory is located at `~/code/gpu-monitor`, outside this repository.
  It reads LACT telemetry and serves `http://127.0.0.1:8765` when started using
  the command in the AI service instructions. It is not enabled at boot.

### Model switching and timing metadata

The retained llama-swap template declares 16 chat-model routes through vLLM,
TabbyAPI, SGLang, Strata, llama.cpp and Maya. Runtime images are pinned in
`system/local-ai/compose.yaml`; Maya source is pinned in `models/maya-s24.json`;
the running selector advertises all 16 routes. Model weights remain outside Git.
The shared DFlash2 draft is used with its Qwen INT8 target. The incomplete
Gemma 26B 8bpw folder is excluded because it has no weights. The model table and restoration steps are in
[AI services](../system/local-ai/README.md).

All vLLM profiles include per-request timing metrics. The W8 DFlash2 profile's
clients should request `stream_options.include_usage` for final streaming token
counts; the other profiles force that field through llama-swap. Llama-swap
Activity displays prompt/decode throughput for new responses.
Streaming vLLM and TabbyAPI responses report rates in Activity. SGLang reports
streaming token usage, with throughput available through its separate native
Prometheus endpoint. Its response format does not expose Activity-compatible
per-request rates. A remote OpenCode response also reported both vLLM rates.
Chezmoi restoration was verified for all 24 files and their permissions.
The idle guard's 12 regression checks pass.

## Network wake

[Network restoration](../system/network/README.md) installs NetworkManager's
persistent magic-packet defaults: Ethernet wake-on-LAN 64 and Wi-Fi wake-on-WLAN 8.
Existing connection profiles also select magic-packet wake. Network credentials
are provisioned separately.

## GitHub access

`github-cli` provides `/usr/bin/gh`; the managed user launcher uses that binary.
The PAT is provisioned separately at `~/.config/gh/pat` (directory 700, file 600).
The authentication directory is excluded from capture, Chezmoi and Git.
[GitHub access](github.md) documents authentication and push commands.

## Verified behavior

- All 27 managed files match live settings and restore into an empty home with
  matching contents and permissions (umask 022); Chezmoi verification passes.
- The vLLM, TabbyAPI and SGLang routes generate short responses through llama-swap.
  Model-specific Strata, Bolt and Maya validation is recorded in the service instructions.
  Both Qwen MTP profiles return `OK`; INT8 → INT4 → INT8
  switching is verified. Each uses both GPUs and one model runs at a time.
  The browser UI returns HTTP 200. API and UI requests from other LAN devices
  succeed; OpenCode streaming inference is also verified.
- Ollama discovers all four tags and the custom Qwen3.8 profile returns a short
  response with MTP enabled.
- The idle plugin reports the screensaver disabled and a 300-second lock timeout.
  The AI-aware suspend guard and LACT daemon are active.
- Wi-Fi magic-packet wake is enabled; both Ethernet interfaces report `Wake-on: g`.

An actual reboot, suspend with remote wake and full-context model operation
still require end-to-end verification.

## Project Maya

Project Maya is installed from pinned upstream source to serve GLM-5.3-Flash
Maya-S24 with MTP and GPU vision on both RTX 3090 GPUs. Its private Python
environment and generated build stay in `~/Projects/project-maya`; model
weights and packs stay on the internal NVMe under
`~/.local/share/project-maya/models`. No new system packages are required.
The optional llama-swap entry uses localhost port 5814 and the existing
exclusive GPU group; the boot service and Flash Next default are retained.
The installed suspend guard reads Maya's inference activity so idle dashboard
polling does not prevent automatic suspend. The selector exposes Maya at 256K
with text and image input.

[Runtime, settings and restoration](../system/local-ai/README.md#project-maya)
and [pinned model provenance](../models/maya-s24.json) record the retained
installation. All five downloaded files passed size and SHA-256 verification;
upstream setup and calibration completed. Standalone text, streaming and
synthetic image checks passed. The retained context is 262144 tokens with
INT8 KV streaming and 8 GiB requested RAM headroom. Synthetic text-capacity
tests passed at 128K and 256K; the INT8-KV test accepted 261651 input tokens
and produced the expected short answer at 256K.
Text, image and streaming requests through llama-swap and live suspend-guard
activity detection passed. Maya → Nemotron Bolt → Maya switching passed; Maya
was left loaded at 256K. The boot default remains Flash Next.

## Additional NVMe storage

The additional Samsung 970 EVO Plus 2TB, serial `S4J4NX0RA13684E`, has a
single Btrfs partition labeled `data`; the filesystem and layout were verified
on 2026-10-25. The OS remains on serial `S4J4NX0R861213X`.
[Storage configuration](../system/storage/README.md) retains the UUID-based
`/mnt/data` boot-mount fragment and user-ownership restore commands. The
fragment is installed, the generated mount unit is active, and the correct
filesystem is mounted read/write with desktop-user ownership (1000:1000, 0755).
User file creation, reading and deletion passed; fstab validation has no errors.
Fresh-boot verification remains outstanding.

## Local image generation

Qwen-Image-2.1 uses an on-demand ComfyUI 0.43.0 Docker container built from a
digest-pinned PyTorch 2.13.0 / CUDA 13.0 base. The retained Compose configuration publishes `0.0.0.0:8188` and
uses GPU 0, UID/GID 1000, a read-only container root and automatic VRAM
offloading. All model files, workflows, caches and generated images live under
`~/.local/share/comfyui`; no ComfyUI host package or system account is required.
The three core BF16 files total 32,440,124,920 bytes. The selected llama-swap
boot service and default vLLM profile are retained. The retained selector adds `comfyui_auto` to the exclusive GPU group and serves
its native interface at `http://192.168.0.181:8000/comfyui/`. The local lifecycle
helper drains accepted image jobs before stopping Docker for a chat switch;
the last 20 job results persist outside Git. The selected boot chat model is
unchanged. LAN proxy/browser access and the `0.0.0.0:8188` listener passed verification.
A simultaneous chat request waited for an active image to finish; new image
submissions received HTTP 503 during draining. Docker stopped before chat
loaded, and the successful image history and PNG survived a restart.
All 36 suspend/lifecycle tests and Compose/selector validation passed.

ComfyUI 0.47.0 is also available on the LAN at
`http://192.168.0.181:8000/upstream/comfyui-v047/`. It shares the existing
model weights through a read-only mount and uses separate application data
under `~/.local/share/comfyui-0.47.0`. The two-GPU Qwen app, the legacy
0.43.0 route, and chat share the llama-swap exclusive GPU group. Both
ComfyUI queues participate in automatic suspend detection.
[Restore commands and app link](../system/comfyui/README.md#comfyui-0470).

The Pixal3D and TRELLIS.2 image-to-3D template uses seven local weights
in the shared ComfyUI model directory. Download sources, pinned revisions,
checksums and restore commands are in the
[3D model inventory](../models/comfyui-3d.md).

The local LTX 2.3 text-to-video and image-to-video templates use five
assets in the shared ComfyUI model directory. See the
[LTX 2.3 model inventory](../models/comfyui-ltx-2.3.md) for pinned
sources, checksums, and restore commands.

The same ComfyUI container discovers the manually downloaded YuE2 3B INT8
ConvRot music checkpoint. The checksum and checkpoint listing through
llama-swap passed verification. Music generation remains unverified.
[Pinned source and restore command](../models/README.md#yue2-music-generation).

The installed suspend guard checks queued/running image jobs and recent
completion timestamps. An idle ComfyUI browser does not prevent suspend.
Compose validation and all 28 guard regression tests pass. Container build,
CUDA access, browser workflow loading and all three model hashes passed.
A 1024 by 1024 BF16 image at seed 42 and 25 steps completed in 29.257 seconds
and was visually inspected. Live image activity detection and model release
passed; the existing Strata chat backend was restored afterwards. Editing,
higher resolutions and sustained performance remain unverified.

The container exposes both RTX 3090s. A third-party Qwen sequence-parallel
extension is pinned at `081b20eedf57cbaa6cb1dd3cab0434914f625a00`, with the
retained attention-container compatibility patch and a separate two-GPU
workflow. Three warm 1024-square, 25-step BF16 jobs averaged 12.057 seconds,
versus 15.979 seconds on one GPU (24.54% less time); cold jobs took 30.896 and
30.285 seconds respectively. Warm runs reuse prompt conditioning. Both GPUs
were active, the paired outputs looked consistent, and distributed job draining,
chat inference and result retrieval after restart passed. Source, weights,
benchmark JSON and generated images stay under `~/.local/share/comfyui`.
A fresh two-GPU rerender at fixed seed 424200, after container restart and with
no cached nodes, produced pixel-identical decoded output. Both saved workflows
use fixed seed control; equivalence across GPU counts or versions is not assumed.
The two-GPU browser workflow opens in App Mode with prompt and seed controls
and the generated image output. Its backend inputs match the retained API
workflow. Loading the saved layout and generating/displaying a 1024-square
image through the App Mode Run button passed verification. The layout is
retained as `qwen-image-2.1-2gpu.app.json`, which appears in the Apps sidebar;
a fresh-browser check verified listing and opening it from that menu. Restore
it by copying the workflow template. The canonical app also lives in the local
extension's `example_workflows/` directory, with a relative symlink from
`system/comfyui/workflows/`. A verified native template link loads the app
automatically; its full URL is retained in the setup guide.
[Working setup and restore commands](../system/comfyui/README.md) and
[pinned model provenance](../models/qwen-image-2.1.json) are retained; weights
and generated images stay outside Git.

## Consolidated Strata 0.2.48

One Strata installation serves the Flash Next, Qwen4, DeepSeek, Hy4 and
Inkling profiles with version-free model IDs. The runtime shares the
existing weights, tokenizers and prepared packs. llama-swap preloads the
dual-GPU IQ3_S profile at boot and serves the model UI and Monitor on LAN
port 8000. Older runtime builds, Docker routes and duplicate configurations
have been retired. The [Strata profile guide](../system/local-ai/strata-0.2.48.md)
records the installed profiles, pinned engines and validation.

## Dual RTX 3090 recipes

Prepared [dual-GPU profiles](../system/local-ai/dual-3090/README.md) for
HyperQwen AutoRound-fast and official Inkling 2 Mini with patched vLLM,
alongside the staged Strata 1M profile. The pinned Inkling Ampere overlay
source is present under `~/Projects/inkling2-mini-3090-recipe`. The new
live selector and idle guard include the 64-stream HyperQwen batch profiles
on one and two GPUs. The containers and pinned model assets are provisioned.
Live checks and remaining verification are recorded with the recipes.

## Qwen4 35B-A3B Q6 XL

Created the CUDA llama.cpp container and added its 512K FP16 route to the
exclusive GPU group. Reloaded llama-swap and added the backend port to the
suspend guard. Enabled image input with the pinned BF16 vision projector and
verified it through llama-swap. [Restore and verification](../system/local-ai/README.md#qwen4-35b-a3b-q6-xl).

## Qwen4 35B-A3B official FP8 on vLLM

Created the dual-GPU vLLM container and added its 48K FP8-KV route to the
exclusive GPU group. Reloaded llama-swap and added the backend port to the
suspend guard. [Restore and verification](../system/local-ai/README.md#qwen4-35b-a3b-official-fp8-on-vllm).

## Qwen4 35B-A3B Tech2wild W4A16 on vLLM

Added the 256K BF16-KV route to the exclusive GPU group and suspend guard.
Verified four overlapping requests and LAN-proxied metrics.
[Restore and verification](../system/local-ai/README.md#qwen4-35b-a3b-tech2wild-w4a16-on-vllm).

Added the 256K DFlash2 profile using the pinned RadixArk drafter and read-only
Qwen4 vLLM overlay. Verified draft acceptance, four concurrent coding requests,
a near-limit prompt, LAN-proxied metrics, and Prefill and Decode rates for
both streaming and non-streaming requests.
[DFlash2 restore and verification](../system/local-ai/README.md#dflash2-profile).

## Qwen4 35B-A3B Q4 XL and Q8 XL

Strata 0.2.48 serves Q4 XL across both RTX 3090s in single-request, Parallel 2
and Parallel 4 profiles with a reported 512K context per slot. The exclusive
GPU group and suspend guard cover these profiles and the llama.cpp Q8 XL
profile, which also passed image input.
[Canonical IDs, restore and verification](../system/local-ai/strata-0.2.46.md)

[Q8 XL restore and verification](../system/local-ai/README.md#qwen4-35b-a3b-q8-xl)

## PixelArtistry workflows in ComfyUI

Added the seven original PixelArtistry workflow files and native Linux
adaptations to the Direct3D-V3 workflow browser. Verified the bundled
sample through the LAN frontend, including a textured GLB and the clay
image helper. [Workflow and restore details](../system/comfyui/PIXELARTISTRY.md).

## Qwen Image 2.1 Edit in ComfyUI

Installed the three INT8 ConvRot weights in the shared model library and
the official image-edit workflow in ComfyUI 0.47.0 and the Direct3D-V3
preview. Verified all three published checksums and LAN workflow runs
with Prompt Enhancer enabled on both routes.
[Model sources and restoration](../models/qwen-image-2.1-edit.md).

## Game Assets on ComfyUI 0.50.0

The Game Assets workspace runs Qwen Image 2.1, VecShape, Direct3D-V3,
UltraTex, SkinToken, and UniMate on GPU 0 through llama-swap. It uses
the shared model library and keeps its workflows and outputs in
`~/.local/share/comfyui-texture-v050`.
The same workspace serves Qwen Image App Mode, LTX 2.3 video, YuE2 audio,
and Pixal3D or TRELLIS.2. The migrated presets passed short image, video,
audio, and 3D runs with only GPU 0 visible to ComfyUI.
[Workspace and restore details](../system/comfyui/README.md#game-assets-on-comfyui-0500).

## UltraTex and VecShape in the Direct3D-V3 preview

The headless UltraTex and VecShape container runs on the Direct3D-V3
LAN route on one RTX 3090. The Linux default textured and low-poly
presets run VecShape, native refinement, solid remesh, decimation and
UltraTex. Both defaults passed with the bundled viking sample. The
low-poly dinosaur passed at 19,992 triangles without open boundary or
non-manifold edges. The texture-only workflow also passed on the
existing repaired mesh.
[Setup, model sources and restore commands](../system/comfyui/vecshape/README.md).

## SkinToken automatic rigging in ComfyUI

Added SkinToken and headless Blender 5.3.0 to the Direct3D-V3 preview.
The dinosaur test exported 57 predicted joints, normalized skin weights,
and the same 19,992 triangles and embedded color texture. Verified the
workflow and GLB download through the LAN frontend.
[Setup and model provenance](../system/comfyui/skintoken/README.md).

## UniMate skeletal animation in ComfyUI

Added UniMate to the Direct3D-V3 preview using the existing GPU queue and
headless Blender. The workflow uses the standard Load 3D file picker and
starts with automatic joint labeling. The reviewed T-Rex annotation can
be selected for that rig. Verified preparation, sampling, Preview 3D, and
GLB download through the LAN route for the T-Rex and the 51-joint
Brachiosaurus. The T-Rex walk clip retained 57 joints,
19,992 triangles and the embedded texture. [Setup and pinned model sources](../system/comfyui/unimate/README.md).

## Game asset automation skills

Installed three user-level Codex skills for generating a textured rig and
separate motion clips through ComfyUI, bundling compatible GLB animations,
and directing cleanup through Blender MCP. A character prompt defaults to
seven grounded animations bundled in one GLB. The image stage adds
3D reference framing to short briefs. The live test ran
from a text prompt through Qwen, the Linux low-poly workflow, SkinToken and
two UniMate clips. The resulting 19,998-triangle, 38-joint asset imported
into Blender with both named actions. A separate local Blender MCP test
damped a joint in the idle action and kept the other curves and clips.
[Skill sources and restoration](../system/comfyui/README.md#game-asset-skills).
