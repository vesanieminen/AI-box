# Pixal3D and TRELLIS.2 for ComfyUI

The **Pixal3D & TRELLIS.2: Image to Model** template in ComfyUI 0.47.0
uses the seven files below. The shared model directory on this machine is
`~/.local/share/comfyui/models`. ComfyUI mounts it read-only.

| Path under `models/` | Bytes | Published SHA-256 |
| --- | ---: | --- |
| [`vae/trellis_2_shape_vae_bf16.safetensors`](https://huggingface.co/Comfy-Org/Pixal3D/blob/18e1dedea2294d98e81a74897e6e760fb268ac07/vae/trellis_2_shape_vae_bf16.safetensors) | 1,095,844,024 | `de0cb4949a76c59ee5c091a995a69bcc8c51d5aeda939f0c641a50d2a72341f4` |
| [`vae/trellis_2_texture_vae_bf16.safetensors`](https://huggingface.co/Comfy-Org/Pixal3D/blob/18e1dedea2294d98e81a74897e6e760fb268ac07/vae/trellis_2_texture_vae_bf16.safetensors) | 948,461,364 | `714e5ebf094a610e12a8e3b5175c18a62f37f6ea4218acb6073644456b73ab0e` |
| [`diffusion_models/pixal3d_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/Pixal3D/blob/18e1dedea2294d98e81a74897e6e760fb268ac07/diffusion_models/pixal3d_int8_convrot.safetensors) | 5,584,555,824 | `4621eac3b715484f79303c7152af641fe0b2b14f4d0e3d394fd6922d00f955ec` |
| [`clip_vision/dino_v3_L_naf_fp32.safetensors`](https://huggingface.co/Comfy-Org/Pixal3D/blob/18e1dedea2294d98e81a74897e6e760fb268ac07/clip_vision/dino_v3_L_naf_fp32.safetensors) | 1,215,214,176 | `4ad2ec4e0879a5b5b04cd97325cc37da954a7b6edca5170b86510f17f2b2290f` |
| [`diffusion_models/trellis_2_int8_convrot.safetensors`](https://huggingface.co/Comfy-Org/TRELLIS.2/blob/430a9d09b2416687018c8fe8edced2ad4858a439/diffusion_models/trellis_2_int8_convrot.safetensors) | 5,253,048,192 | `d01952ad137213f6a868f86b6b877026276f84af5eec23069217475a0bad3a31` |
| [`background_removal/birefnet.safetensors`](https://huggingface.co/Comfy-Org/BiRefNet/blob/884af709e9b795d89dafbf97f29c8d6a2386f5c6/background_removal/birefnet.safetensors) | 444,473,596 | `9ab37426bf4de0567af6b5d21b16151357149139362e6e8992021b8ce356a154` |
| [`geometry_estimation/moge_2_vitl_normal_fp16.safetensors`](https://huggingface.co/Comfy-Org/MoGe/blob/1484985258ba7ef45c314144fcf0e90924ffbf44/geometry_estimation/moge_2_vitl_normal_fp16.safetensors) | 661,859,924 | `cb1a692d03235671e959e81360d7b4d9f44aefadb1f852d6ca6aa17799d5e31f` |

Run the following on the host to restore the pinned model files. Downloads
are resumable and are moved into their final locations after verification.

```bash
(
  set -euo pipefail
  model_root="$HOME/.local/share/comfyui/models"
  download_model() {
    local repo="$1" revision="$2" relative="$3" sha256="$4"
    local destination="$model_root/$relative"
    mkdir -p "$(dirname "$destination")"
    if [[ -f "$destination" ]]; then
      printf '%s  %s\n' "$sha256" "$destination" | sha256sum --check
      return
    fi
    curl --fail --location --retry 4 --continue-at - --output "$destination.part" \
      "https://huggingface.co/$repo/resolve/$revision/$relative"
    printf '%s  %s\n' "$sha256" "$destination.part" | sha256sum --check
    mv --no-clobber "$destination.part" "$destination"
  }

  download_model Comfy-Org/Pixal3D 18e1dedea2294d98e81a74897e6e760fb268ac07 \
    vae/trellis_2_shape_vae_bf16.safetensors \
    de0cb4949a76c59ee5c091a995a69bcc8c51d5aeda939f0c641a50d2a72341f4
  download_model Comfy-Org/Pixal3D 18e1dedea2294d98e81a74897e6e760fb268ac07 \
    vae/trellis_2_texture_vae_bf16.safetensors \
    714e5ebf094a610e12a8e3b5175c18a62f37f6ea4218acb6073644456b73ab0e
  download_model Comfy-Org/Pixal3D 18e1dedea2294d98e81a74897e6e760fb268ac07 \
    diffusion_models/pixal3d_int8_convrot.safetensors \
    4621eac3b715484f79303c7152af641fe0b2b14f4d0e3d394fd6922d00f955ec
  download_model Comfy-Org/Pixal3D 18e1dedea2294d98e81a74897e6e760fb268ac07 \
    clip_vision/dino_v3_L_naf_fp32.safetensors \
    4ad2ec4e0879a5b5b04cd97325cc37da954a7b6edca5170b86510f17f2b2290f
  download_model Comfy-Org/TRELLIS.2 430a9d09b2416687018c8fe8edced2ad4858a439 \
    diffusion_models/trellis_2_int8_convrot.safetensors \
    d01952ad137213f6a868f86b6b877026276f84af5eec23069217475a0bad3a31
  download_model Comfy-Org/BiRefNet 884af709e9b795d89dafbf97f29c8d6a2386f5c6 \
    background_removal/birefnet.safetensors \
    9ab37426bf4de0567af6b5d21b16151357149139362e6e8992021b8ce356a154
  download_model Comfy-Org/MoGe 1484985258ba7ef45c314144fcf0e90924ffbf44 \
    geometry_estimation/moge_2_vitl_normal_fp16.safetensors \
    cb1a692d03235671e959e81360d7b4d9f44aefadb1f852d6ca6aa17799d5e31f
)
```

Select **Switch to Trellis2** to use the TRELLIS.2 branch. The stock
template may validate both diffusion checkpoints even with this switch
enabled. See the [official workflow](https://comfy.org/hub/workflows/pixal3d-trellis-2-image-to-model-920c795f693a/).

Verified all seven installed files against the published sizes and SHA-256
hashes, and confirmed ComfyUI 0.47.0 lists them in the expected model folders
through llama-swap. A 3D generation run remains unverified.

## SkinTokens automatic rigging assets

[ComfyUI-SkinToken](https://github.com/Rizzlord/ComfyUI-SkinToken/tree/4a83157322d222b2e8e0f05acc9dff0daae567ce)
looks for these assets under `~/.local/share/comfyui/models/skintoken`.
The two SkinTokens checkpoints total 1,618,915,724 bytes. The five Qwen
configuration and tokenizer files add 15,881,798 bytes. TokenRig loads
its trained parameters from the SkinTokens checkpoint.

Restore the pinned assets on the host. Existing files are checked and
partial downloads are resumed. Only verified files go into the final
paths.

```bash
(
  set -euo pipefail
  skintoken_root="$HOME/.local/share/comfyui/models/skintoken"
  rig_source="https://huggingface.co/VAST-AI/SkinTokens/resolve/79736cad0fd84de384d5eede659b4ebd24effe33"
  qwen_source="https://huggingface.co/Qwen/Qwen3-0.6B/resolve/c1899de289a04d12100db370d81485cdf75e47ca"

  while read -r sha256 relative; do
    destination="$skintoken_root/$relative"
    mkdir -p "$(dirname "$destination")"
    if [[ -f "$destination" ]]; then
      printf '%s  %s\n' "$sha256" "$destination" | sha256sum --check
      continue
    fi
    case "$relative" in
      Qwen3-0.6B/*) url="$qwen_source/${relative#Qwen3-0.6B/}" ;;
      *) url="$rig_source/$relative?download=true" ;;
    esac
    curl -fL --retry 4 -C - "$url" -o "$destination.part"
    printf '%s  %s\n' "$sha256" "$destination.part" | sha256sum --check
    mv -n "$destination.part" "$destination"
  done <<'CHECKSUM'
f4e4706a11cfb520cdde65156a0358545e4fbf8f36237aca01ea5e79d5cb5692  experiments/articulation_xl_quantization_256_token_4/grpo_1400.ckpt
4843f49e58afff88345806b94ca82e6cc9d8def6e7432e2853c677b154de0ed4  experiments/skin_vae_2_10_32768/last.ckpt
660db3b73d788119c04535e48cf9be5f55bc3100841a718637ae695b442f27dd  Qwen3-0.6B/config.json
8831e4f1a044471340f7c0a83d7bd71306a5b867e95fd870f74d0c5308a904d5  Qwen3-0.6B/merges.txt
aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4  Qwen3-0.6B/tokenizer.json
d5d09f07b48c3086c508b30d1c9114bd1189145b74e982a265350c923acd8101  Qwen3-0.6B/tokenizer_config.json
ca10d7e9fb3ed18575dd1e277a2579c16d108e32f27439684afa0e10b1440910  Qwen3-0.6B/vocab.json
CHECKSUM
)
```

The checkpoints and tokenizer match the published SHA-256 values. The
remaining Qwen files match their pinned Git blob IDs. The Direct3D-V3
preview used all seven files to rig and export a textured GLB offline.
[SkinToken workflow and runtime setup](../system/comfyui/skintoken/README.md).
