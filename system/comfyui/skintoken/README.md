# SkinToken automatic rigging in ComfyUI

Open **Workflows → PixelArtistry → SkinToken → 01_SkinToken_Auto_Rig_GLB**
in the Direct3D-V3 preview. Select or upload a textured GLB in **Load 3D**,
then run the workflow. **Use Transfer** fits the predicted rig to the
source mesh and carries its material into the output. The preset keeps
the predicted joint names and saves a rigged GLB to
`~/.local/share/comfyui-direct3d-v3/output/3d/SkinToken/`.

The container uses ComfyUI-SkinToken at
[`4a83157322d222b2e8e0f05acc9dff0daae567ce`](https://github.com/Rizzlord/ComfyUI-SkinToken/tree/4a83157322d222b2e8e0f05acc9dff0daae567ce)
and Blender 5.3.0 in background mode. The local adapter passes the
textured GLB from ComfyUI to the node's Trimesh socket and returns the
saved model to the ComfyUI viewer.

## Restore

Restore the [Direct3D-V3 preview](../README.md#direct3d-v3-preview), apply
the dotfiles, and restore the
[SkinTokens model files](../../../models/comfyui-3d.md#skintokens-automatic-rigging-assets).
Download the pinned Blender archive before building the image.

```bash
(
  set -euo pipefail
  archive_dir="$HOME/.cache/skintoken/blender"
  filename=blender-5.3.0-linux-x64.tar.xz
  sha256=dacb8264197a3f7fda6001285a5a506fc97ee943881261c2c3bd63c882f22e05
  mkdir -p "$archive_dir"
  cd "$archive_dir"
  if [[ ! -f "$filename" ]]; then
    curl -fL --retry 4 -C - "https://download.blender.org/release/Blender5.3/$filename" -o "$filename.part"
    printf '%s  %s\n' "$sha256" "$filename.part" | sha256sum --check
    mv -n "$filename.part" "$filename"
  fi
  printf '%s  %s\n' "$sha256" "$filename" | sha256sum --check
)
```

From `system/comfyui`, build the combined image and replace the preview
container. Open the LAN browser route to start it on demand.

```bash
preview_compose=(docker compose -f compose.direct3d-v3.yaml
  -f compose.direct3d-v3.ultratex.yaml -f compose.direct3d-v3.vecshape.yaml
  -f compose.direct3d-v3.skintoken.yaml)
sudo "${preview_compose[@]}" build comfyui
sudo /usr/local/libexec/comfyui-lifecycle.py stop --direct3d-v3
sudo "${preview_compose[@]}" create --force-recreate comfyui
```

## Validation

The workflow passed through the LAN frontend on one RTX 3090. The output
had 57 predicted joints, normalized skin weights, 19,992 triangles,
and the same 2048 × 2048 color texture pixels as the input. The output
had zero open boundary edges and zero non-manifold edges. The 25-second
run included automatic rig prediction and headless Blender export.

The existing **Default Textured 512** workflow also passed on the bundled
sample after rigging in the same container.
