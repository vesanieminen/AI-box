# PixelArtistry workflows in ComfyUI

Open [Direct3D-V3 ComfyUI](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/)
and select **Workflows → PixelArtistry**. **Originals** contains the seven
unchanged JSON files from [PixelArtistry at revision `9cae180`](https://github.com/pixelartistry/PixelArtistry-Direct3D-V3/tree/9cae18010b6b93785871575ea63e526d9921c384/workflows).
Workflows 01–06 in that folder depend on the pack's Windows Direct3D-V3 nodes.
The upstream MIT license is captured with the workflows.

## Linux workflows

- **01 Default Textured 512** makes a coarse mesh from a source image, refines
  it with the native Direct3D-V3 512 checkpoint, and bakes TRELLIS.2 colors
  onto the refined mesh. Use the same image in both image loaders to get
  started, or supply an aligned clay image in the refinement loader.
- **05 Low VRAM 512 Geometry** uses the smaller refinement stage and exports
  the geometry as a GLB.
- **07 Clay Image** uses the installed BF16 Qwen Image 2.1 weights and the
  author's clay prompt. Upload the source image, run the workflow, and use
  the resulting PNG as the matching clay image in a geometry workflow.

The native workflows combine the upstream graphs with
[ComfyUI's Direct3D-V3 preview](https://github.com/Comfy-Org/ComfyUI/pull/18144)
at `59789a7f786c4dcee4926556472810861aee3c90`. TRELLIS.2 supplies the coarse
mesh, ComfyUI's solid remesh handles mesh cleanup, and the textured workflow
uses TRELLIS.2 color and ComfyUI's native baker.

The included viking sample passed all three workflows through the LAN
frontend. The textured GLB contains UVs and embedded base-color and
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
