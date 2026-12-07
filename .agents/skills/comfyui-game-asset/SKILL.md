---
name: comfyui-game-asset
description: Run the AI-box ComfyUI pipeline from a reference image or image prompt to a low-poly textured GLB, SkinToken rig, and one or more UniMate animation clips, optionally bundled in one GLB. Use for repeatable end-to-end asset generation from a single command.
---

# Generate a rigged, animated game asset

Run [create_asset.py](scripts/create_asset.py) from a shell that can access the Direct3D-V3 ComfyUI preview. The runner uses the tested Qwen Image 2.1 BF16 text-to-image graph, PixelArtistry `07_Clay_Image` and `04_Low_Poly_Textured_512`, SkinToken, and UniMate. It submits API jobs to the existing ComfyUI service. The default endpoint is the AI-box LAN route. Pass `--base-url` to use another compatible deployment.

From the directory containing this skill’s `SKILL.md`, run:

```bash
python3 scripts/create_asset.py \
  --image ./creature.png \
  --animation 'idle=An object stands and slowly sways its tail.' \
  --animation 'walk=An object walks in place.' \
  --combine \
  --output ./creature-asset
```

- Replace `--image` with `--image-prompt '...'` to generate the color reference too. Provide `--clay ./clay.png` to use an aligned clay reference or `--skip-clay` to reuse the color image in both mesh inputs. With neither flag, Qwen generates the clay reference.
- Each `--animation NAME=PROMPT` adds a separate named clip. UniMate uses a common prepared skeleton and starts with automatic labels for the selected rig. Use short captions describing one action. `--animation-cfg`, `--seed`, and `--triangles` adjust the sampler and mesh budget. The defaults are CFG 3, seed 42, and 20,000 triangles.
- Use a new output directory. It contains `textured.glb`, `rigged.glb`, one GLB per action in `animations/`, and a `manifest.json` with the server job IDs and downloaded results. Add `--combine` to also write `animated.glb` containing all the named clips. This uses the combine-glb-animations skill installed alongside this skill. To bundle clips from a run you already made, use the combine-glb-animations skill on its own.
- A successful queue job confirms generation and export. Inspect the texture, rig and motion before using them in a game. UniMate v3 accepts up to 71 joints, and the released weights are CC BY-NC 4.0. Keep completed files and check the recorded job ID in ComfyUI if a job times out.
