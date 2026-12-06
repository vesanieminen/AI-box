# UltraTex for the native Direct3D-V3 preview

This optional overlay builds the pinned native Direct3D-V3 preview and
UltraTex from a single Dockerfile.
It loads the UltraTex Modular and ComfyUI-GGUF revisions from
[PixelArtistry’s Linux installer](https://github.com/pixelartistry/PixelArtistry-Direct3D-V3/blob/9cae18010b6b93785871575ea63e526d9921c384/install_ultratex_linux.sh).
The overlay enables EGL for headless rendering and adds only those two
packs to the existing custom-node allowlist. The Direct3D-V3 route and
shared model mount use the existing machine setup.

Open **PixelArtistry → UltraTex → 00_UltraTex_Retexture** in the
[Direct3D-V3 preview](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/).
Select a GLB or OBJ and the matching original color image. UltraTex generates
views and bakes them onto the supplied geometry. It saves a textured GLB under
`~/.local/share/comfyui-direct3d-v3/output/3d/UltraTex/`.

## Restore model weights

The [model manifest](models.json) records the destination under the
shared library, pinned source, and SHA-256 for each weight. The FLUX.2
Klein base 9B checkpoint has its own license.
[FLUX.2 Klein base 9B model card](https://huggingface.co/black-forest-labs/FLUX.2-klein-base-9B).

From the parent `system/comfyui` directory, with `jq` and `curl` installed:

```bash
(
  set -euo pipefail
  model_dir="$HOME/.local/share/comfyui/models"
  jq -r '.[] | @tsv' ultratex/models.json | while IFS=$'\t' read -r path source_url digest; do
    destination="$model_dir/$path"
    mkdir -p "$(dirname "$destination")"
    if [[ -f "$destination" ]]; then
      printf '%s  %s\n' "$digest" "$destination" | sha256sum --check
      continue
    fi
    curl -fL --retry 4 -C - "$source_url" -o "$destination.part"
    printf '%s  %s\n' "$digest" "$destination.part" | sha256sum --check
    mv "$destination.part" "$destination"
  done
)
```

## Build the overlay

From `system/comfyui`, build the UltraTex image:

```bash
sudo docker compose -f compose.direct3d-v3.yaml \
  -f compose.direct3d-v3.ultratex.yaml build
```

The [active SkinToken image](../skintoken/README.md) includes the
[combined VecShape and UltraTex runtime](../vecshape/README.md). The texture-only workflow was tested from the LAN browser
on an RTX 3090. The exported GLB has an embedded texture and the same 299,886
triangles and zero open boundary edges as the repaired input mesh.
