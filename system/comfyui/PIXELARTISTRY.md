# PixelArtistry workflows in ComfyUI

Use [Game Assets on ComfyUI 0.50.0](README.md#game-assets-on-comfyui-0500)
for the Linux workflows, including **04 Low Poly Textured 512** and
**00 UltraTex Retexture**.

Open [Direct3D-V3 ComfyUI](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/)
and select **Workflows → PixelArtistry**. **Originals** contains the seven
unchanged JSON files from [PixelArtistry at revision `9cae180`](https://github.com/pixelartistry/PixelArtistry-Direct3D-V3/tree/9cae18010b6b93785871575ea63e526d9921c384/workflows).
Workflows 01–06 in that folder depend on the pack's Windows Direct3D-V3 nodes.
The upstream MIT license is captured with the workflows.

## Linux workflows

- **01 Default Textured 1536** builds a VecShape coarse mesh, runs the
  native 512 → 1024 → 1536 refinement cascade, then uses solid remeshing
  and a 300,000-triangle decimation target before baking with UltraTex.
- **01 Default Textured 512** uses the same repair, 300,000-triangle
  target and UltraTex bake with a single native 512 refinement stage.
- **02 Max Detail Geometry** feeds the raw TRELLIS.2 mesh into the single
  1536 refinement stage. Use an aligned clay image for maximum surface
  detail. This version uses native CFG and exports geometry.
- **03 Multiview 512** accepts left, back and right images in addition to
  the front view. Set the image and mask nodes for each available view to
  **Always** and upload an aligned image. The default sample runs with
  the front view.
- **04 Low Poly Textured 512** uses VecShape and native 512 refinement,
  then uses solid remeshing and a 20,000-triangle decimation target
  before unwrapping and baking with UltraTex.
- **05 Low VRAM 512 Geometry** uses the smaller refinement stage and exports
  the geometry as a GLB.
- **06 Your Mesh** refines an existing mesh at 1536. The supplied OBJ and
  normal map are a matched upstream pair. For your own mesh, select it
  and a front normal map or matching clay render.
- **07 Clay Image** uses the installed BF16 Qwen Image 2.1 weights and the
  author's clay prompt. Upload the source image, run the workflow, and use
  the resulting PNG as the matching clay image in a geometry workflow.
- **07 Clay Image INT8** uses the Windows workflow’s original Qwen Image
  2.1 INT8 denoiser and Qwen3-VL INT8 encoder, with the original prompt
  and sampler. It reuses weights from the
  [Qwen Image 2.1 Edit installation](../../models/qwen-image-2.1-edit.md).
  The viking sample passed on the Direct3D-V3 preview.

The two default textured presets and the low-poly preset require the
[VecShape and UltraTex overlay](vecshape/README.md). Put your original
image in **Source color image for geometry and texture**. Put the aligned
clay render in **Matching clay render or source image**, or use the same
source image in both loaders. These graphs export GLBs with an embedded
UltraTex color texture under
`~/.local/share/comfyui-texture-v050/output/3d/UltraTex/` in Game Assets.

The native workflows use Direct3D-V3 from ComfyUI 0.50.0. The two default
textured presets passed on the bundled viking sample through the LAN frontend
of [the earlier preview](https://github.com/Comfy-Org/ComfyUI/pull/18144)
at `59789a7f786c4dcee4926556472810861aee3c90`.
Both exports had zero open boundary edges. The 512 export had 298,012
triangles and eight non-manifold edges. The 1536 export had 297,978
triangles and eleven non-manifold edges. The low-poly dinosaur test
exported 19,992 triangles, zero open boundary edges, and zero non-manifold
edges. These checks weld coincident positions across UV seams.

The viking sample also passed the Max Detail and Low VRAM geometry
presets. The matched OBJ and normal map passed the 1536 Your Mesh workflow.
Native multiview conditioning passed with three additional normal-map
views from the sample's coarse mesh. The geometry presets export to
`~/.local/share/comfyui-direct3d-v3/output/3d/PixelArtistry/` and the
clay workflows export to `~/.local/share/comfyui-direct3d-v3/output/clay/`.

## Restore

With the native preview installed, apply the dotfiles with chezmoi. Fetch the
sample input from the pinned ComfyUI workflow templates revision and check
its digest. The preview reads the existing TRELLIS.2, Qwen Image 2.1,
BiRefNet, DINOv3 and Direct3D-V3 weights from the shared model library.

```bash
preview_input="$HOME/.local/share/comfyui-direct3d-v3/input"
mkdir -p "$preview_input"
curl -fL 'https://raw.githubusercontent.com/Comfy-Org/workflow_templates/332f91f2ffd7a22f69fe3fd253d3c9244e905d83/input/viking_wolf_rune_axe.png' \
  -o "$preview_input/viking_wolf_rune_axe.png"
(
  cd "$preview_input"
  sha256sum --check <<'CHECKSUM'
aaf42f16e262e88bef7c947771a745e817cc0b533922a8388b51165ede091fce  viking_wolf_rune_axe.png
CHECKSUM
)
```

The 1024 and 1536 workflows use the authors’ public FP32 checkpoints from
[Direct3D-V3 at revision `eb07ea6`](https://huggingface.co/wushuang98/Direct3D-V3/tree/eb07ea6f671a7424d365b41ca0119cb981c158b3).
The following commands restore those checkpoints. ComfyUI scans the model
directory when the workflow is opened.

```bash
(
  set -e
  diffusion_models="$HOME/.local/share/comfyui/models/diffusion_models"
  source_url='https://huggingface.co/wushuang98/Direct3D-V3/resolve/eb07ea6f671a7424d365b41ca0119cb981c158b3'
  mkdir -p "$diffusion_models"
  cd "$diffusion_models"
  while read -r stage digest; do
    filename="direct3d_v3_${stage}_fp32.safetensors"
    if [[ -f "$filename" ]]; then
      printf '%s  %s\n' "$digest" "$filename" | sha256sum --check
      continue
    fi
    curl -fL --retry 4 -C - "$source_url/shape_transformers_$stage/model.safetensors?download=true" \
      -o "$filename.part"
    printf '%s  %s\n' "$digest" "$filename.part" | sha256sum --check
    mv "$filename.part" "$filename"
  done <<'CHECKSUM'
1024 f50d12a8c519f9a7b48d1c36938497b57e28139f8b68cde77ccf80f0944f4494
1536 0088e9a74443afbac3c6fa8d5b1f170d2f663c428343a9ccc4b00525a372fb81
CHECKSUM
)
```
