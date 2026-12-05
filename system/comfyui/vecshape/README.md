# VecShape and UltraTex on the Direct3D-V3 preview

This experimental overlay uses the VecShape node revision pinned by
[PixelArtistry’s Windows installer](https://github.com/pixelartistry/PixelArtistry-Direct3D-V3/blob/9cae18010b6b93785871575ea63e526d9921c384/Install-Direct3D-V3-UltraTex.bat).
Open **PixelArtistry → UltraTex → 01_VecShape_Direct3D_UltraTex_1536**
in the Direct3D-V3 preview. The bundled viking image is selected in both
image loaders. For your own model, set **Source color image for geometry
and texture** to the color reference, and **Matching clay render or source
image** to the aligned clay render or the same color image.

The graph follows the Windows preset's default VecShape path, with the
same seed, 50 sampling steps, 4,096 latents, and a 512 decode. It then
uses the native 512 → 1024 → 1536 cascade at 16 steps per stage and the
original UltraTex texture nodes and settings. The 500,000-face QEM target
is preserved.

The Windows pack uses its own INT8 Direct3D-V3 worker. This preview uses
the native ComfyUI implementation and public FP32 checkpoint files. It
also uses native solid remesh on the alternate TRELLIS.2 coarse-mesh path
while the WTiVo backend is being evaluated. The VecShape node attempts
the original attention selection and falls back to PyTorch SDPA when
the SageAttention kernel is unavailable.

## Models

The [manifest](models.json) pins the original VecShape weights and
DINOv2-large encoder. It is for the shared ComfyUI model directory. The
original VecShape weights total 17.4 GB with about 1.2 GB for DINOv2.
The Windows installer’s already-converted `models/VecShape_int8` folder
can be reused with the same VecShape node revision. Keep a DINOv2
snapshot under `models/facebook/dinov2-large` for offline use.

For a fresh installation, run the download and checksum loop from the
[UltraTex guide](../ultratex/README.md#restore-model-weights) with
`vecshape/models.json` as its manifest. Then use the original converter
with PyTorch and NumPy installed. The manifest maps the decoder files
to `vea`, the directory name expected by the converter.

```bash
model_dir="$HOME/.local/share/comfyui/models"
python /path/to/VecShape-ComfyUI-nodes/tools/quantize_vecshape.py \
  "$model_dir/_VecShape_original" "$model_dir/VecShape_int8"
```

## Restore the combined deployment

Restore the [Direct3D-V3 preview](../README.md#direct3d-v3-preview), the
[PixelArtistry sample and refinement models](../PIXELARTISTRY.md#restore),
and the [UltraTex weights](../ultratex/README.md#restore-model-weights).
Apply the dotfiles to restore the workflow files. From `system/comfyui`,
run the following commands to build the combined image and recreate the
preview container. Open the LAN browser route to start it on demand.

```bash
preview_compose=(docker compose -f compose.direct3d-v3.yaml
  -f compose.direct3d-v3.ultratex.yaml -f compose.direct3d-v3.vecshape.yaml)
sudo "${preview_compose[@]}" build
sudo /usr/local/libexec/comfyui-lifecycle.py stop --direct3d-v3
sudo "${preview_compose[@]}" create --force-recreate comfyui
```

## Validation

The original converter produced a verified INT8 DiT and FP16 decoder.
The default VecShape → Direct3D-V3 → UltraTex path completed in 215 seconds
on a single RTX 3090 when queued from the LAN browser. Its viking GLB
contains an embedded texture, 494,420 triangles and 208 open boundary
edges. If closed geometry is required, the UltraTex retexture workflow
can use a repaired input mesh.
