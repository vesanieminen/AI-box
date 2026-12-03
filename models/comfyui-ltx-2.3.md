# LTX 2.3 for ComfyUI

The five local assets below match the native ComfyUI 0.47.0 LTX 2.3
text-to-video and image-to-video templates. The shared model directory
is `~/.local/share/comfyui/models` on the system SSD.

| Path under `models/` | Bytes | Published SHA-256 |
| --- | ---: | --- |
| [`checkpoints/ltx-2.3-22b-dev-fp8.safetensors`](https://huggingface.co/Lightricks/LTX-2.3-fp8/blob/91eda216f820e5ecb3d17dc9fe3b7cdaf56b587d/ltx-2.3-22b-dev-fp8.safetensors) | 29,145,431,166 | `28606c5b5a06ce56f896d4dfcb20f212739e07a68fbe48e53638188449d26450` |
| [`loras/gemma-3-12b-it-abliterated_lora_rank64_bf16.safetensors`](https://huggingface.co/Comfy-Org/ltx-2/blob/ccde4ba417d7900669fd56dd292a883cee11ff37/split_files/loras/gemma-3-12b-it-abliterated_lora_rank64_bf16.safetensors) | 628,203,616 | `87bcabeac9bec9f374232b5122d6511c2b2112d479e50176149e944b3712eb4a` |
| [`text_encoders/gemma_3_12B_it_fp4_mixed.safetensors`](https://huggingface.co/Comfy-Org/ltx-2/blob/ccde4ba417d7900669fd56dd292a883cee11ff37/split_files/text_encoders/gemma_3_12B_it_fp4_mixed.safetensors) | 9,447,702,218 | `aaca463d11e6d8d2a4bdb0d6299214c15ef78a3f73e0ef8113d5a9d0219b3f6d` |
| [`loras/ltx_2.3_22b_distilled_1.1_lora_dynamic_fro09_avg_rank_111_bf16.safetensors`](https://huggingface.co/Comfy-Org/ltx-2.3/blob/f20f3a54378001e5e6d642acc84719cc78addf4b/split_files/loras/ltx_2.3_22b_distilled_1.1_lora_dynamic_fro09_avg_rank_111_bf16.safetensors) | 2,741,024,390 | `31e0c0195fb841bf31af78e8b60858f489e87ddcea4a5239abc80943da65e3ac` |
| [`latent_upscale_models/ltx-2.3-spatial-upscaler-x2-1.1.safetensors`](https://huggingface.co/Lightricks/LTX-2.3/blob/c1521179de480464f366a98a9d9b2acc4cc097b9/ltx-2.3-spatial-upscaler-x2-1.1.safetensors) | 995,743,560 | `5f416311fa8172b65af67530758964708d29a317b830d689a51143b7f91913ed` |

Run the following on the host to restore these exact files.

```bash
(
  set -euo pipefail
  model_root="$HOME/.local/share/comfyui/models"
  download_model() {
    local repo="$1" revision="$2" source="$3" folder="$4" sha256="$5"
    local destination="$model_root/$folder/${source##*/}"
    mkdir -p "$model_root/$folder"
    if [[ -f "$destination" ]]; then
      printf '%s  %s\n' "$sha256" "$destination" | sha256sum --check
      return
    fi
    curl --fail --location --retry 4 --continue-at - --output "$destination.part" \
      "https://huggingface.co/$repo/resolve/$revision/$source"
    printf '%s  %s\n' "$sha256" "$destination.part" | sha256sum --check
    mv --no-clobber "$destination.part" "$destination"
  }

  download_model Lightricks/LTX-2.3-fp8 91eda216f820e5ecb3d17dc9fe3b7cdaf56b587d \
    ltx-2.3-22b-dev-fp8.safetensors checkpoints \
    28606c5b5a06ce56f896d4dfcb20f212739e07a68fbe48e53638188449d26450
  download_model Comfy-Org/ltx-2 ccde4ba417d7900669fd56dd292a883cee11ff37 \
    split_files/loras/gemma-3-12b-it-abliterated_lora_rank64_bf16.safetensors loras \
    87bcabeac9bec9f374232b5122d6511c2b2112d479e50176149e944b3712eb4a
  download_model Comfy-Org/ltx-2 ccde4ba417d7900669fd56dd292a883cee11ff37 \
    split_files/text_encoders/gemma_3_12B_it_fp4_mixed.safetensors text_encoders \
    aaca463d11e6d8d2a4bdb0d6299214c15ef78a3f73e0ef8113d5a9d0219b3f6d
  download_model Comfy-Org/ltx-2.3 f20f3a54378001e5e6d642acc84719cc78addf4b \
    split_files/loras/ltx_2.3_22b_distilled_1.1_lora_dynamic_fro09_avg_rank_111_bf16.safetensors loras \
    31e0c0195fb841bf31af78e8b60858f489e87ddcea4a5239abc80943da65e3ac
  download_model Lightricks/LTX-2.3 c1521179de480464f366a98a9d9b2acc4cc097b9 \
    ltx-2.3-spatial-upscaler-x2-1.1.safetensors latent_upscale_models \
    5f416311fa8172b65af67530758964708d29a317b830d689a51143b7f91913ed
)
```

Verified all five installed files against the published sizes and SHA-256
hashes. ComfyUI 0.47.0 listed each in its expected folder through llama-swap,
and the native text-to-video and image-to-video templates reference all five.
A video generation run remains unverified.
