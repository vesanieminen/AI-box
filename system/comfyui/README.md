# Local Qwen image generation

ComfyUI 0.43.0 runs on demand in Docker with PyTorch 2.13.0 / CUDA 13.0.
The Dockerfile pins the base image digest and verifies the ComfyUI source
archive. No ComfyUI host package or Python environment is required.
Dependencies use a virtual environment inside the image, sharing the base
image's PyTorch installation. CUDA and Triton caches stay in the data directory.

All persistent application data lives in `~/.local/share/comfyui`: models,
input, output, user workflows, temporary images and caches. Docker retains
the image and bounded container logs in its normal storage. Model weights,
runtime data and generated images stay outside Git.

Open the [Qwen Image app](http://192.168.0.181:8000/comfyui/?template=qwen-image-2.1-2gpu.app&source=local_ai_queue_guard)
from the home LAN. This native template link explicitly loads the two-GPU app,
including when a browser restores an empty tab. The llama-swap `/comfyui/`
route starts the container and unloads the active chat backend.
The interface also listens on `0.0.0.0:8188` while the container is running;
use the port 8000 route for automatic startup and GPU switching. Direct port
8188 does not start the container. Docker's published port is reachable on
all host IPv4 interfaces; it is not restricted by the existing UFW port 8000 rule.

The container configuration exposes both RTX 3090 GPUs as UID/GID 1000, with
automatic memory offloading and a 1 GB VRAM reserve. The ordinary workflow uses
GPU 0; the separate two-GPU workflow uses sequence parallelism. Its root
filesystem is read-only. Partner nodes and other custom nodes are disabled;
only the retained queue guard and pinned Qwen sequence-parallel loader are
whitelisted. The Pi can keep hosting LiteLLM/Open WebUI while GPU execution
stays on this AI box.

## ComfyUI 0.47.0

Open the [0.47.0 two-GPU Qwen Image app](http://192.168.0.181:8000/upstream/comfyui-v047/?template=qwen-image-2.1-2gpu.app&source=local_ai_queue_guard).
The llama-swap matrix runs `comfyui-v047` alone. Its loopback backend is on
port 8189, and the linked Qwen sequence-parallel workflow uses both RTX 3090s.
The existing [0.43.0 app](http://192.168.0.181:8000/comfyui/) remains available
as the rollback option.

The containers share the model weights and pinned custom nodes. The 0.47.0
container mounts the weights read-only and keeps its output, workflows, cache,
and queue history under `~/.local/share/comfyui-0.47.0`. The suspend guard checks
both versions for active work and recent jobs.

Verified on 2026-12-03 through the LAN route with a matching browser Origin.
The page, JavaScript, CSS, two-GPU workflow template, and WebSocket loaded.
The 1024-square, 25-step BF16 benchmark took 35.470 s cold and 12.031 / 12.065 s
warm with reused prompt conditioning. Both 3090s reached 100% utilization.
The suspend guard detected the running image job, and a YuE2 test also rendered
audio. An open WebSocket permits switching backends in an isolated test with
the installed selector binary. Polling jobs on the inactive 0.47.0 live route
left the boot chat model selected.

After restoring the base ComfyUI setup below, provision 0.47.0 from this directory:

```bash
mkdir -p "$HOME/.local/share/comfyui-0.47.0"/{cache,input,output,runtime,temp,user/default/workflows}
cp queue_guard/example_workflows/qwen-image-2.1-2gpu.app.json "$HOME/.local/share/comfyui-0.47.0/user/default/workflows/"
sudo docker compose -f compose.v047.yaml build
sudo docker compose -f compose.v047.yaml create
sudo install -Dm755 usr/local/libexec/comfyui-lifecycle.py /usr/local/libexec/comfyui-lifecycle.py
sudo install -Dm755 ../local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo install -Dm644 ../local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo llama-swap -config /etc/llama-swap/config.yaml -validate
sudo systemctl restart ollama-idle-suspend.service llama-swap.service
```

The benchmark script accepts `--route /upstream/comfyui-v047` to target the newer
container. Store its results in `~/.local/share/comfyui-0.47.0/runtime`.

## Game asset skills

Use the [game asset skills guide](../../docs/game-asset-skills.md) to generate,
bundle, review, and clean up game assets from OpenCode or Codex. It explains
when to use each skill and how to install the set in another project.

<a id="textured-models-on-comfyui-0500"></a>

## Game Assets on ComfyUI 0.50.0

Open [Game Assets](http://192.168.0.181:8000/upstream/comfyui-texture-v050/)
and use these workflows in order.

1. **Qwen Image 2.1 Character** generates the color reference from a prompt.
2. **PixelArtistry → Linux → 07 Clay Image** makes an aligned gray reference.
3. **PixelArtistry → Linux → 04 Low Poly Textured 512** takes the clay and
   color references and exports a textured GLB. Set the triangle target
   in this graph. **PixelArtistry → UltraTex → 00 UltraTex Retexture**
   also accepts a mesh you already have.
4. **PixelArtistry → SkinToken → 01 SkinToken Auto Rig GLB** takes the
   textured GLB and adds the skeleton and weights.
5. **PixelArtistry → UniMate → 01 UniMate Animate Rigged GLB** takes the
   rigged GLB and an action prompt. To bundle multiple clips into one file,
   use the [game asset skills](../../docs/game-asset-skills.md).

The container uses local Qwen Image 2.1, native Direct3D-V3, VecShape,
UltraTex with EGL, SkinToken with headless Blender, and UniMate. It reads
the shared model library and keeps its input, output, cache, and queue history in
`~/.local/share/comfyui-texture-v050`. Llama-swap runs it on GPU 0 through
the queue-aware lifecycle. The separate [two-GPU Qwen Image workspace](#comfyui-0470)
serves the distributed image-generation preset.

The workflow browser also includes Qwen Image 2.1 Edit and the other
PixelArtistry Linux presets for high-detail geometry, multiview input,
and supplied meshes.

The combined v0.50.0 container passed a prompt-to-GLB T-Rex run with local
color and clay generation, mesh and texture generation, rigging, and seven
UniMate actions. Blender imported the browser export with 7,998 triangles,
54 joints, one embedded JPEG texture, and all seven named clips.

### Image, video, audio, and other 3D presets

The same workspace lists the migrated presets under **Image**, **Video**,
**Audio**, and **3D**.

| Folder | Saved presets |
| --- | --- |
| **Image** | Qwen Image 2.1 Text to Image, Qwen Imagine 2.1, and Qwen Image 2.1 App Mode |
| **Video** | LTX 2.3 I2V, Context Windows, and Single GPU Encoding and Decode |
| **Audio** | YuE2 Text to Music |
| **3D** | Pixal3D or TRELLIS.2 Image to Model and Direct3D-V3 512 Mesh Refinement |

Keep the saved JSONs and their referenced input images with your ComfyUI
data backup. The LTX preset formerly labeled **GPU 1 Encoding and Decode**
uses `default` for both **Select CLIP Device** and **Select VAE Device**.
The migrated Direct3D-V3 512 graph uses **Load 3D (Advanced)** and connects
its `model_3d` output to **Get 3D Components**. The checkpoint is
`direct3d_v3_512_fp32.safetensors`.
The single-GPU Qwen app retains the prompt and seed controls and uses
ComfyUI's native `UNETLoader`.
To restore it from this repository, copy
[`qwen-image-2.1.app.json`](workflows/qwen-image-2.1.app.json) into the
workspace's `user/default/workflows/Image/` directory.

Validation on one RTX 3090 covered the two Qwen text-to-image presets,
App Mode, Qwen image edit, an eight-second YuE2 FLAC, both modes of the
Pixal3D or TRELLIS.2 workflow, and Direct3D-V3 mesh refinement. The three
LTX presets produced playable 512 × 320 video with audio at 24 fps using
one-second test settings. Their longer saved settings were kept.

Restore the [shared models](PIXELARTISTRY.md#restore), [VecShape weights](vecshape/README.md#models),
and [UltraTex weights](ultratex/README.md#restore-model-weights). Restore the
[Qwen Image 2.1 BF16 weights](../../models/qwen-image-2.1.json),
[SkinToken weights and Blender archive](skintoken/README.md#restore), and
[UniMate models](unimate/README.md#restore). Use the Game Assets data
directory for the UniMate encoder cache. Apply the dotfiles to restore the
workflow sources, then run these commands from `system/comfyui`.

```bash
texture_data="$HOME/.local/share/comfyui-texture-v050"
source_data="$HOME/.local/share/comfyui-direct3d-v3"
workflows="$texture_data/user/default/workflows"
mkdir -p "$texture_data"/{cache,input/3d,output,runtime,temp}
mkdir -p "$workflows/PixelArtistry"/{Linux,UltraTex,SkinToken,UniMate}
cp -n "$source_data/input/viking_wolf_rune_axe.png" "$texture_data/input/"
cp -n "$source_data/input/direct3d_6_normal.png" "$texture_data/input/"
cp -n "$source_data/input/3d/direct3d_6.obj" "$texture_data/input/3d/"
source_workflows="$source_data/user/default/workflows"
cp -n workflows/qwen-image-2.1-character.json "$workflows/Qwen Image 2.1 Character.json"
cp -n "$source_workflows/Qwen Image 2.1 Edit.json" "$workflows/"
cp -n "$source_workflows/PixelArtistry/Linux/"*.json "$workflows/PixelArtistry/Linux/"
cp -n "$source_workflows/PixelArtistry/UltraTex/"*.json "$workflows/PixelArtistry/UltraTex/"
cp -n "$source_workflows/PixelArtistry/SkinToken/01_SkinToken_Auto_Rig_GLB.json" "$workflows/PixelArtistry/SkinToken/"
cp -n unimate/01_UniMate_Animate_Rigged_GLB.json "$workflows/PixelArtistry/UniMate/"
texture_compose=(docker compose --project-name comfyui-texture-v050
  -f compose.direct3d-v3.yaml -f compose.direct3d-v3.ultratex.yaml
  -f compose.direct3d-v3.unimate.yaml -f compose.texture-v050.yaml)
sudo "${texture_compose[@]}" build
sudo "${texture_compose[@]}" create
```

For the optional sample in Qwen Image 2.1 Edit, follow
[the image-edit restore guide](../../models/qwen-image-2.1-edit.md#restore-the-workflow-and-sample-images)
using the Game Assets input directory.

Install the repository versions of `comfyui-lifecycle.py`,
`ollama-idle-suspend.py`, and the llama-swap configuration using the
deployment steps above. When replacing an existing container, drain it
through llama-swap before running Compose with `create --force-recreate`.

## Direct3D-V3 preview

The [Direct3D-V3 route](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/)
uses the native preview from [ComfyUI PR #18144](https://github.com/Comfy-Org/ComfyUI/pull/18144)
at commit `59789a7f786c4dcee4926556472810861aee3c90`. The container uses
GPU 0, and llama-swap can keep it loaded with
[single-GPU Strata 0.2.48 on GPU 1](../local-ai/strata-0.2.48.md). The browser
route starts it on demand and proxies the loopback backend on port 8190.
The queue guard drains jobs before a GPU handover, and the suspend service
checks the same backend.

The [512-stage workflow](workflows/direct3d-v3-512.json) adapts the PR example
to the authors' public FP32 checkpoint. It takes an aligned coarse mesh and
front normal map, uses the installed BiRefNet for the foreground mask, and
saves its output as a GLB in `~/.local/share/comfyui-direct3d-v3/output/3d`.
The 1024 and 1536 stages are omitted from this sample. The preview has
passed LAN browser and GPU inference tests. The active deployment includes
[VecShape and UltraTex](vecshape/README.md) for textured generation,
[SkinToken](skintoken/README.md) for automatic rigging, and
[UniMate](unimate/README.md) for prompt-driven skeletal animation.

After restoring the base ComfyUI setup, run the following from this directory.
The model files are kept in the shared read-only library, and the matching
sample and workflow are kept with the preview's own application data.

```bash
trial_data="$HOME/.local/share/comfyui-direct3d-v3"
model_root="$HOME/.local/share/comfyui/models"
mkdir -p "$trial_data"/{cache,input/3d,output,runtime,temp,user/default/workflows}
mkdir -p "$model_root"/{diffusion_models,clip_vision}
cp workflows/direct3d-v3-512.json "$trial_data/user/default/workflows/"
sample_source=https://raw.githubusercontent.com/DreamTechAI/Direct3D-V3/d18f498943257c430258dca739fa99824a43fb5a/assets
curl -fL "$sample_source/coarse_meshes/6.obj" -o "$trial_data/input/3d/direct3d_6.obj"
curl -fL "$sample_source/input_imgs/6_normal.png" -o "$trial_data/input/direct3d_6_normal.png"
(
  set -e
  cd "$model_root"
  curl -fL --retry 4 -C - 'https://huggingface.co/wushuang98/Direct3D-V3/resolve/eb07ea6f671a7424d365b41ca0119cb981c158b3/shape_transformers_512/model.safetensors?download=true' -o diffusion_models/direct3d_v3_512_fp32.safetensors.part
  curl -fL --retry 4 -C - 'https://huggingface.co/VAST-AI/TripoSplat/resolve/56a96e603204ec410c4da60c13ea4fa09a2169a9/clip_vision/dino_v3_vit_h.safetensors?download=true' -o clip_vision/dino_v3_vit_h.safetensors.part
  sha256sum --check <<'EOF'
31d5817c6b714eb986c2be8c8fec459d4ac3895f0a700d4b7681190ac43059b0  diffusion_models/direct3d_v3_512_fp32.safetensors.part
a29ef35101a16966972a0d50732a6f3a608ff7cfffb2afa9bbe9007cb842cc53  clip_vision/dino_v3_vit_h.safetensors.part
EOF
  mv diffusion_models/direct3d_v3_512_fp32.safetensors{.part,}
  mv clip_vision/dino_v3_vit_h.safetensors{.part,}
)
sudo docker compose -f compose.direct3d-v3.yaml build
sudo docker compose -f compose.direct3d-v3.yaml create
sudo install -Dm755 usr/local/libexec/comfyui-lifecycle.py /usr/local/libexec/comfyui-lifecycle.py
sudo install -Dm755 ../local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo install -Dm644 ../local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo llama-swap -config /etc/llama-swap/config.yaml -validate
sudo systemctl restart ollama-idle-suspend.service llama-swap.service
```

## Restore

Docker and NVIDIA Container Toolkit use the existing
[AI service installation](../local-ai/README.md). Commands below run from
`~/Projects/dotfiles/system/comfyui`.

```bash
mkdir -p "$HOME/.local/share/comfyui"/{models,input,output,temp,cache,user/default/workflows}
sudo docker compose build
```

Download just the three core BF16 files (32,440,124,920 bytes), using the same
temporary download helper verified during installation. It is removed after
the transfer; ComfyUI itself runs entirely in Docker. Downloading can take a
substantial time; rerunning the download reuses completed files and cached
chunks. The weights are repackaged by Comfy-Org from
[Qwen/Qwen-Image-2.1](https://huggingface.co/Qwen/Qwen-Image-2.1), under the
Qwen Research License for noncommercial use.

```bash
comfy_download_tools="$(mktemp -d)"
python -m venv "$comfy_download_tools"
"$comfy_download_tools/bin/pip" --disable-pip-version-check --no-cache-dir install huggingface_hub==2.4.0 hf_xet==1.7.1
HF_HUB_DISABLE_TELEMETRY=1 HF_XET_HIGH_PERFORMANCE=1 HF_XET_CACHE="$HOME/.local/share/comfyui/cache/xet" "$comfy_download_tools/bin/hf" download Comfy-Org/Qwen-Image-2.1 diffusion_models/qwen_image_2.1_bf16.safetensors text_encoders/qwen3vl_8b_bf16.safetensors vae/qwen_image_2.1_vae_bf16.safetensors --revision 0217efd1d9c9452e84f6448903d6e21bfa171ffd --local-dir "$HOME/.local/share/comfyui/models"
rm -rf -- "$comfy_download_tools"
unset comfy_download_tools
cp workflows/qwen-image-2.1.json "$HOME/.local/share/comfyui/user/default/workflows/"
```

Pinned model sizes and SHA-256 values are in
[the model manifest](../../models/qwen-image-2.1.json). The workflow uses
the standard model, 1024 by 1024 pixels, 25 Euler/simple steps and CFG 1.
It accepts a detailed English scene description directly; no separate prompt
enhancer model is installed. Start with this size before trying larger images.

## Two-GPU extension and benchmark

The separate `qwen-image-2.1-2gpu.app.json` browser workflow and
`qwen-image-2.1-2gpu-api.json` API workflow replace only the diffusion loader
with `QwenImage21SPUNETLoader`, `world_size=2`, `devices=0,1`. It distributes
attention and token computation using NCCL/Ulysses sequence parallelism. Each
GPU keeps a copy of the BF16 diffusion model; this does not combine the cards
into a single 48 GB memory pool. The standard workflow remains available for
one-GPU operation. Both use the same model files, 25 steps and CFG 1.

The extension is a third-party community project, not an official Qwen or
ComfyUI extension. Its source is
[buqi-qwen-image-2.1-multigpu](https://github.com/buqi-code/buqi-qwen-image-2.1-multigpu/tree/081b20eedf57cbaa6cb1dd3cab0434914f625a00),
pinned at `081b20eedf57cbaa6cb1dd3cab0434914f625a00`. Its archive SHA-256 is
`2d3b6972c93e46fb296c49983f282653da7f1a9dff596aa492bdfd69ad8564b6`.
A retained [compatibility patch](patches/attention-container.patch) consumes
ComfyUI 0.43's attention tensor containers before the distributed collectives.
Source stays under the ComfyUI data directory and is mounted read-only;
no host Python packages or additional model weights are installed.

Restore the source before creating/recreating the container:

```bash
comfy_sp_archive="$(mktemp)"
curl --fail --location https://github.com/buqi-code/buqi-qwen-image-2.1-multigpu/archive/081b20eedf57cbaa6cb1dd3cab0434914f625a00.tar.gz --output "$comfy_sp_archive"
printf '%s  %s\n' 2d3b6972c93e46fb296c49983f282653da7f1a9dff596aa492bdfd69ad8564b6 "$comfy_sp_archive" | sha256sum --check
mkdir -p "$HOME/.local/share/comfyui/extensions/qwen-image21-sp"
tar -xzf "$comfy_sp_archive" --strip-components=1 -C "$HOME/.local/share/comfyui/extensions/qwen-image21-sp"
patch --directory="$HOME/.local/share/comfyui/extensions/qwen-image21-sp" -p1 < patches/attention-container.patch
rm -- "$comfy_sp_archive"
unset comfy_sp_archive
cp workflows/qwen-image-2.1-2gpu.app.json "$HOME/.local/share/comfyui/user/default/workflows/"
```

After restoring the extension and workflows, create the container and install
the lifecycle helper and selector:

```bash
mkdir -p "$HOME/.local/share/comfyui/runtime"
sudo install -Dm755 usr/local/libexec/comfyui-lifecycle.py /usr/local/libexec/comfyui-lifecycle.py
sudo docker compose create
sudo install -Dm644 ../local-ai/etc/llama-swap/config.yaml /etc/llama-swap/config.yaml
sudo systemctl restart llama-swap.service
```

Benchmark from this directory with no other GPU work or dashboards polling
upstream chat model endpoints:

```bash
python benchmark.py workflows/qwen-image-2.1-api.json --label single-gpu-bf16 --output "$HOME/.local/share/comfyui/runtime/benchmark-single-gpu.json"
python benchmark.py workflows/qwen-image-2.1-2gpu-api.json --label two-gpu-bf16 --output "$HOME/.local/share/comfyui/runtime/benchmark-two-gpu.json"
```

Each command restarts ComfyUI through llama-swap, runs one cold job and three
warm jobs with seeds 424200–424203, and records ComfyUI execution timestamps,
request elapsed time and sampled GPU memory/utilization. Changing the seed
forces actual sampling on every run. Model loading is included in the cold
execution time; container startup is measured separately. Raw results and
benchmark images stay outside Git. BF16 kernel layouts can produce small pixel
differences between GPU counts, so bit-identical images are not assumed.

Verified on 2026-10-29 with two RTX 3090 24 GB cards over PCIe/PHB, without
NVLink. Times include 1024-square BF16 sampling, VAE decode and PNG save:

| Configuration | Cold job | Warm jobs | Warm mean |
| --- | ---: | --- | ---: |
| One GPU | 30.285 s | 15.938 / 15.977 / 16.022 s | 15.979 s |
| Two GPUs, sequence parallel | 30.896 s | 12.004 / 12.068 / 12.100 s | 12.057 s |

Two GPUs reduced warm execution time by 24.54% (1.325 times the throughput);
cold generation time was similar. Warm runs reuse the same prompt conditioning
and vary the seed; changed-prompt performance was not separately benchmarked.
Sampled memory peaks were 23,670 MiB on GPU 0 with one GPU, and 23,922 /
14,781 MiB on GPUs 0 / 1 with two GPUs. Both cards reached 100% utilization
in the two-GPU runs. These are sampled observations, not guaranteed peak bounds.

The paired seed-424201 outputs were visually inspected and looked consistent.
Across all four identical-seed pairs, mean absolute RGB channel differences
were 0.485–0.796 on the 0–255 scale; these outputs are not pixel-identical.
The two-GPU workflow is the preferred option for repeated image generation;
load `qwen-image-2.1-2gpu.app.json` from ComfyUI's workflow browser. Keep
`qwen-image-2.1.json` for single-GPU use. The alternative of placing the text
encoder/VAE on one card and diffusion on the other is not installed or tested.

A real distributed image job also passed the queue-safe chat handover test:
new submissions received HTTP 503 during draining, the accepted image finished,
the container and distributed worker stopped, chat returned `4` for `2+2`,
and restarting ComfyUI restored successful history and served the resulting PNG.

## App Mode interface

The saved `qwen-image-2.1-2gpu.app.json` browser workflow opens directly in App Mode
at <http://192.168.0.181:8000/comfyui/>. Open Apps in the left sidebar and select
`qwen-image-2.1-2gpu`. The `.app.json` suffix makes it appear in the Apps list.
Refresh the page if the list was already open. The interface exposes the
scene prompt (node 4), seed (node 7), standard Run controls and generated image
output (node 9). The default seed is fixed at 42. Resolution remains 1024 square
with 25 Euler/simple steps, CFG 1 and both GPUs. Select Graph when advanced
workflow editing is needed. ComfyUI may show its first-use App Mode tour.

The layout is stored in the workflow's `extra.linearMode` and
`extra.linearData` metadata. The canonical template is
`queue_guard/example_workflows/qwen-image-2.1-2gpu.app.json`; the file under
`workflows/` is a relative symlink to it. The existing queue-guard mount exposes
this template through ComfyUI's native custom-node template route. This enables
the direct link above without a frontend patch or extra service. ComfyUI removes
the template query after loading; bookmarks must retain the full link above.
Restore it with the workflow copy command above;
no image rebuild or service change is required. The API workflow used by
Open WebUI remains the same.

Verified on 2026-10-29: a fresh browser listed the saved app in the Apps
sidebar, and clicking its entry loaded it through the LAN proxy in App Mode
with exactly the prompt/seed selections and SaveImage output. Its nine
backend node types and inputs matched the retained two-GPU API workflow. A real
Run-button submission at seed 20261029 completed successfully and displayed its
1024-square result in the app. The saved default remains fixed seed 42. The full
template URL was separately verified in a fresh browser: it loaded the app with
both exposed controls, output node 9 and the unchanged two-GPU API graph,
without a menu click or injected workflow loading.

## Repeatable images

Both saved browser workflows set KSampler's seed control to `fixed` (seed 42
by default). Keep the seed, prompt, negative prompt, workflow, resolution,
sampler, scheduler, steps, CFG, model files, GPU count and software versions
unchanged to reproduce a render. Save the workflow JSON with the seed.

Verified on 2026-10-29: the two-GPU BF16 workflow at seed 424200 was generated
again after a container restart. ComfyUI reported no cached nodes, and the
result had pixel-identical decoded output to the original cold benchmark
image. PNG file bytes need not match because metadata can differ. This is a
verified repeat on this pinned setup, not a guarantee across versions, hardware,
GPU counts or all possible workflows. The one-versus-two-GPU comparison above
showed small pixel differences even with identical seeds.

## GPU use and suspend

The matrix runs `comfyui_auto` alone. An image request unloads chat, and a chat
request drains and stops the image container before loading chat. The boot
service preloads Strata 0.2.8 Flash Next IQ3_S. Idle browser WebSockets do not
keep the image backend active or restart it after a switch.

The lifecycle helper sets a drain marker before shutdown. The local extension
rejects new prompt submissions with HTTP 503 while draining, counts accepted
submissions still being parsed, and waits for queued/running work and history
writes to finish. It then requires five seconds of idle before stopping Docker.
An unavailable queue check or failed history write prevents shutdown. The last
20 completed jobs are saved in `runtime/history.json` so results remain
available after a restart. Generated PNG files remain in `output/`.

ComfyUI has no idle TTL because submissions return before generation finishes.
It stops when an incompatible GPU backend is selected or all models are unloaded:

```bash
curl --fail -X POST http://127.0.0.1:8000/api/models/unload
```

The ComfyUI unload timeout is 24 hours to allow image queues to drain. Avoid
queues that take longer than this. Direct `docker stop`, service shutdown,
forced termination and power loss do not receive this queue protection.
Do not start the container manually alongside a chat model; use the proxy.

The suspend guard checks ComfyUI's queue and latest execution timestamps.
Queued/running images prevent suspend, and completed jobs reset the existing
15-minute idle grace. Merely opening the UI does not count as generation.
Install the retained guard with:

```bash
sudo install -Dm755 ../local-ai/usr/local/libexec/ollama-idle-suspend.py /usr/local/libexec/ollama-idle-suspend.py
sudo systemctl restart ollama-idle-suspend.service
python3 /usr/local/libexec/ollama-idle-suspend.py --check
```

## Stop and remove

```bash
sudo docker compose down
sudo docker image rm local-ai/comfyui:0.43.0-cu130
```

The data directory remains available for reuse. Delete
`~/.local/share/comfyui` only when its models and generated images are no
longer wanted. No AUR package, dedicated system account or `/opt/comfyui`
directory is used by this Docker installation.

## Verification

Verified on 2026-10-29: container build and localhost API, PyTorch
2.13.0+cu130 on an RTX 3090, all nine workflow nodes in the browser, and all
three model SHA-256 hashes. A cold 1024 by 1024 BF16 generation with the saved
workflow, seed 42 and 25 Euler/simple steps completed successfully in 29.257
seconds according to ComfyUI's execution timestamps. The resulting cabin
still-life PNG was visually inspected. GPU memory polling observed 22,362 MiB
in use; this is a sampled observation, not a guaranteed peak bound.

Live image activity was detected by the installed suspend guard; all 28 guard
regression tests pass. Image models were released afterwards and the existing
Strata chat backend restored. Higher resolutions, editing and sustained performance remain unverified. The container has no independent boot restart policy.

The installed llama-swap integration and LAN port publication were verified on
2026-10-29. The browser loaded all nine workflow nodes through the LAN proxy;
the host listener was `0.0.0.0:8188`. A real 1024-square image completed in
29.754 seconds while a simultaneous chat request waited. The drain guard
rejected new submissions with HTTP 503, stopped the container after completion,
and chat inference succeeded with its GPU memory released. Restarting ComfyUI
restored that job's successful history and served its PNG through the proxy.
The installed helper and selector match these templates. Compose/selector
validation and all 36 regression tests passed.
