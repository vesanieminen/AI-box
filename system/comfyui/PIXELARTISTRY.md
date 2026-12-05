# PixelArtistry workflows in ComfyUI

Open [Direct3D-V3 ComfyUI](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/)
and select **Workflows → PixelArtistry**. **Originals** contains the seven
unchanged JSON files from [PixelArtistry at revision `9cae180`](https://github.com/pixelartistry/PixelArtistry-Direct3D-V3/tree/9cae18010b6b93785871575ea63e526d9921c384/workflows).
Workflows 01–06 in that folder depend on the pack's Windows Direct3D-V3 nodes.
The upstream MIT license is captured with the workflows.

## Linux workflows

- **01 Default Textured 1536** runs the native 512 → 1024 → 1536
  refinement cascade and bakes the TRELLIS.2 texture onto the refined
  mesh. It starts with the included sample. For your own subject, load
  your original image for TRELLIS.2 and a matching clay render or the
  same image for Direct3D-V3.
- **01 Default Textured 512** makes a coarse mesh from a source image, refines
  it with the native Direct3D-V3 512 checkpoint, and bakes TRELLIS.2 colors
  onto the refined mesh. Use the same image in both image loaders to get
  started, or supply an aligned clay image in the refinement loader.
- **02 Max Detail Geometry** feeds the raw TRELLIS.2 mesh into the single
  1536 refinement stage. Use an aligned clay image for maximum surface
  detail. This version uses native CFG and exports geometry.
- **03 Multiview 512** accepts left, back and right images in addition to
  the front view. Set the image and mask nodes for each available view to
  **Always** and upload an aligned image. The default sample runs with
  the front view.
- **04 Low Poly Textured 512** caps the refined geometry at 20,000
  triangles before unwrapping it and baking the TRELLIS.2 texture.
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

The native workflows combine the upstream graphs with
[ComfyUI's Direct3D-V3 preview](https://github.com/Comfy-Org/ComfyUI/pull/18144)
at `59789a7f786c4dcee4926556472810861aee3c90`. TRELLIS.2 supplies the coarse
mesh, ComfyUI's solid remesh handles mesh cleanup, and the textured workflow
uses TRELLIS.2 color and ComfyUI's native baker.

The included viking sample passed the 512-stage workflows, the 1536
Max Detail workflow and the full 512 → 1024 → 1536 textured cascade
through the LAN frontend. The matched OBJ and normal map passed the 1536
Your Mesh workflow. Native multiview conditioning also passed with three additional
normal-map views from the sample’s coarse mesh. The low-poly export has
19,983 triangles. The textured GLB contains UVs and embedded base-color and
metallic-roughness textures. The preview saves GLBs under
`~/.local/share/comfyui-direct3d-v3/output/3d/PixelArtistry/` and clay images
under `~/.local/share/comfyui-direct3d-v3/output/clay/`.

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
