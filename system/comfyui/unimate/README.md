# UniMate animation in ComfyUI

In [Game Assets](../README.md#game-assets-on-comfyui-0500), open
**Workflows → PixelArtistry → UniMate → 01_UniMate_Animate_Rigged_GLB**.
In **Select a rigged GLB**, choose a saved input or click **Upload 3D Model**
to add one. This is the same ComfyUI file picker used by SkinToken.
Enter an action in **UniMate Mesh Sampler** and queue the graph.
The animated GLB appears in the preview and under
`output/3d/Animations/`. A single prompt gives a 60-frame clip at 30 fps.
Use one prompt per line to chain motions.

SkinToken's `rigged_path` can also connect directly to **UniMate Mesh
Preparation**. Leave **annotation** blank for automatic offline joint
labeling. Use the reviewed JSON for the matching rig when available. Rig
preparation caches the canonical mesh and joint conditioning. The v3 model
accepts up to 71 joints.

The container includes pinned [ComfyUI-UniMate](https://github.com/visualbruno/ComfyUI-UniMate/tree/a9cb6a433677ddc0ff2d5c46b1074b372f65d964),
[UniMate](https://github.com/Friedrich-M/UniMate/tree/b78c7807df7cf4231d4e67f8d0ece29c5e11025b),
and [Motion](https://github.com/inbar-2344/Motion/tree/ac236251f90e5ca37c444c53ad383fc85de6d833)
revisions. It reuses the SkinToken image's headless Blender for preparation.
The sampler runs under ComfyUI's queue on GPU 0 through the existing
Direct3D-V3 lifecycle. The released [UniMate weights](https://huggingface.co/Linzhan/UniMate)
carry a CC BY-NC 4.0 license.

## Restore

Restore the [SkinToken base image and pinned Blender archive](../skintoken/README.md).
Keep the weights outside Git. From `system/comfyui`, restore the pinned model
run and FLAN-T5 files if they are missing.

```bash
(
  set -euo pipefail
  # For the older preview, set COMFYUI_GAME_ASSET_DATA to its data directory.
  data="${COMFYUI_GAME_ASSET_DATA:-$HOME/.local/share/comfyui-texture-v050}"
  run=unimate_uniml3d_f60_v3
  model_revision=174fc755ec248d0c98f27759b7a95648e7f05905
  encoder_revision=7bcac572ce56db69c1ea7c8af255c5d7c9672fc2
  model_dir="$HOME/.local/share/comfyui/models/unimate/$run"
  encoder="$data/cache/huggingface/hub/models--google--flan-t5-base"
  mkdir -p "$model_dir/checkpoints" "$encoder/snapshots/$encoder_revision" "$encoder/refs"
  fetch() {
    local url="$1" destination="$2"
    [[ -f "$destination" ]] && return 0
    curl -fL --retry 4 -C - "$url" -o "$destination.part"
    mv "$destination.part" "$destination"
  }
  for file in config.json dataset_stats.npy checkpoints/checkpoint_step_150000.pt; do
    fetch "https://huggingface.co/Linzhan/UniMate/resolve/$model_revision/$run/$file" "$model_dir/$file"
  done
  for file in config.json model.safetensors special_tokens_map.json spiece.model tokenizer.json tokenizer_config.json; do
    fetch "https://huggingface.co/google/flan-t5-base/resolve/$encoder_revision/$file" \
      "$encoder/snapshots/$encoder_revision/$file"
  done
  printf '%s  %s\n' \
    f991ddd87262c251f4681d18297a6163ab4f139daa28c86d5ef0a66771df7bc6 "$model_dir/checkpoints/checkpoint_step_150000.pt" \
    1dfb70afdcedceb9f9fae2f9b68e004ad934361fb35b9b2bd50b45ea90790fc8 "$encoder/snapshots/$encoder_revision/model.safetensors" \
    | sha256sum --check
  printf '%s' "$encoder_revision" > "$encoder/refs/main"
  install -Dm644 unimate/01_UniMate_Animate_Rigged_GLB.json \
    "$data/user/default/workflows/PixelArtistry/UniMate/01_UniMate_Animate_Rigged_GLB.json"
)
```

For the original T-Rex, select `3d/skintoken_trex.glb` and optionally set
**annotation** to `3d/skintoken_trex.annotation.json` in **UniMate Mesh
Preparation**. Leave the annotation blank for other characters unless you
have a reviewed file for that exact skeleton.

Build and serve the [Game Assets container](../README.md#game-assets-on-comfyui-0500)
to use UniMate there. To update the older Direct3D-V3 preview instead, run the
preview Compose stack.

```bash
preview_compose=(docker compose -f compose.direct3d-v3.yaml
  -f compose.direct3d-v3.ultratex.yaml -f compose.direct3d-v3.vecshape.yaml
  -f compose.direct3d-v3.skintoken.yaml -f compose.direct3d-v3.unimate.yaml)
sudo "${preview_compose[@]}" build comfyui && \
  sudo /usr/local/libexec/comfyui-lifecycle.py stop --direct3d-v3 && \
  sudo "${preview_compose[@]}" create --force-recreate comfyui
```

Open the [Direct3D-V3 LAN route](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/)
to start the preview and queue the example.

## Validation

A LAN queue run prepared the existing T-Rex from its reviewed annotation,
sampled a walk in place, and returned an animated GLB to Preview 3D. The
run took about 19 seconds. The downloaded file matched the server copy and
contained 60 frames at 30 fps, 57 joints, 19,992 triangles and one embedded
texture.
