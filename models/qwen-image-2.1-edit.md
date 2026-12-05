# Qwen Image 2.1 Edit in ComfyUI

Open [ComfyUI 0.47.0](http://192.168.0.181:8000/upstream/comfyui-v047/) or the
[Direct3D-V3 preview](http://192.168.0.181:8000/upstream/comfyui-direct3d-v3/)
and select **Workflows → Qwen Image 2.1 Edit**. The official template uses
the INT8 ConvRot diffusion model and Qwen3-VL text encoder. Its optional
**Prompt Enhancer** uses the Qwen 3.5 image-edit encoder. It reuses the
existing Qwen Image 2.1 BF16 VAE.

The three INT8 files are in the shared model library at
`~/.local/share/comfyui/models`. They total 26,078,653,676 bytes. All three
match the publisher’s SHA-256 digests at
[Comfy-Org/Qwen-Image-2.1 revision `aacf31a`](https://huggingface.co/Comfy-Org/Qwen-Image-2.1/tree/aacf31a6d48e707f352ecba714cee0680da3479b).

## Restore weights

With ComfyUI set up, restore the BF16 VAE if needed using the VAE entry
in [the existing model inventory](qwen-image-2.1.json). Then restore the
three INT8 weights.

```bash
(
  set -e
  model_root="$HOME/.local/share/comfyui/models"
  source_url='https://huggingface.co/Comfy-Org/Qwen-Image-2.1/resolve/aacf31a6d48e707f352ecba714cee0680da3479b'
  mkdir -p "$model_root"/{text_encoders,diffusion_models}
  cd "$model_root"
  while read -r digest model; do
    if [[ -f "$model" ]]; then
      printf '%s  %s\n' "$digest" "$model" | sha256sum --check
      continue
    fi
    curl -fL --retry 4 -C - "$source_url/$model?download=true" -o "$model.part"
    printf '%s  %s\n' "$digest" "$model.part" | sha256sum --check
    mv "$model.part" "$model"
  done <<'CHECKSUM'
32707d01b427e488af252b95c551989aad59f9fec611a694f5db6bde7f0f1f6c  text_encoders/qwen3.5_9b_qwen_image_2.1_pe_i2i.int8_convrot.safetensors
8bfd0f6e12abf2d2d697ecc888e5e90b0d6741d6708f05799f53afa560452e8f  text_encoders/qwen3vl_8b_int8_convrot.safetensors
cb74113cb03faecd79611b01fd7fd642f0aa60d6f0b95086abee214d75eaa57d  diffusion_models/qwen_image_2.1_int8_convrot.safetensors
CHECKSUM
)
```

## Restore the workflow and sample images

Apply the captured workflow with chezmoi. It is the original
[Comfy Org image-edit template at revision `332f91f`](https://github.com/Comfy-Org/workflow_templates/blob/332f91f2ffd7a22f69fe3fd253d3c9244e905d83/templates/image_qwen_image_2_1_image_edit.json).
The [template’s MIT license](../system/comfyui/workflows/qwen-image-2.1-edit.LICENSE)
is retained with the dotfiles. Download the example images if you want to
run the template as shipped.

```bash
(
  set -e
  # Use comfyui-direct3d-v3 here for the Direct3D-V3 preview.
  input_dir="$HOME/.local/share/comfyui-0.47.0/input"
  source_url='https://raw.githubusercontent.com/Comfy-Org/workflow_templates/332f91f2ffd7a22f69fe3fd253d3c9244e905d83/input'
  mkdir -p "$input_dir"
  cd "$input_dir"
  while read -r digest image; do
    if [[ ! -f "$image" ]]; then
      curl -fL --retry 4 "$source_url/$image" -o "$image.part"
      printf '%s  %s\n' "$digest" "$image.part" | sha256sum --check
      mv "$image.part" "$image"
    else
      printf '%s  %s\n' "$digest" "$image" | sha256sum --check
    fi
  done <<'CHECKSUM'
d888e9396587a3fd4ad500bbf5988fed0f7ba60ffa71628c29fced78bece3ac6  portrait_model_denim.png
5f8d348aa0079922743e53ab687ba5661c57696d373a0113cc61dae9a36761a3  clothing_light_blue_denim_shirt.png
CHECKSUM
)
```

## Verification

ComfyUI 0.47.0 listed all three INT8 files and the existing VAE through
the LAN route. The bundled two-image example completed in 47 seconds with
Prompt Enhancer enabled and wrote an 896 × 1152 PNG.
The same sample passed on the Direct3D-V3 preview in 55 seconds on one
RTX 3090, also with Prompt Enhancer enabled. Both routes use the same
shared weights.
