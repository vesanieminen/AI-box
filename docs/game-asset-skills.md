# Game asset skills

Each skill's `SKILL.md` is the OpenCode entry point. Use the skill ID in a prompt to choose the step you need.

| Skill | When to use it | What you get |
| --- | --- | --- |
| [`comfyui-game-asset`](../.agents/skills/comfyui-game-asset/SKILL.md) | Create a character from a prompt or reference image. | A textured GLB, a SkinToken rig, and seven default actions or a custom set of UniMate clips. The default run writes `animated.glb` and a smaller `animated-web.glb`. |
| [`combine-glb-animations`](../.agents/skills/combine-glb-animations/SKILL.md) | Bundle clips made for the same rig or rebuild a bundle after replacing a clip. | One GLB with independently selectable named animations. The tool checks the rigs' hierarchy, rest transforms, and inverse binds. |
| [`game-asset-review`](../.agents/skills/game-asset-review/SKILL.md) | Check a new export before using it, diagnose a problem you can see, or verify a revised asset. | A read-only appraisal of the exact export, with mesh and rig counts, visual observations, clip checks, and any remaining fixes. |
| [`blender-mcp-asset-cleanup`](../.agents/skills/blender-mcp-asset-cleanup/SKILL.md) | Fix a specific problem after you know what needs to change. | A separate edited asset and verification of the repair. |

Generate or assemble the asset, then review the exported GLB against the source reference and intended motion. If the review finds something like a baked texture patch, floating feet, or a jump that never lands, use the finding to direct cleanup. Review the revised export before handoff.

## Use from OpenCode

Run OpenCode from this repository to discover the skills in `.agents/skills/`. Use the examples as OpenCode chat prompts. [OpenCode skill discovery and loading](https://opencode.ai/docs/skills/)

```text
@comfyui-game-asset Create a moss-covered stone golem with amber eyes.
@combine-glb-animations Combine idle.glb and walk.glb into animated.glb.
@game-asset-review Appraise ./green-troll/animated.glb against ./green-troll/reference.png. Check the 20,000-triangle budget and all seven clips.
@blender-mcp-asset-cleanup Fix the jump landing in ./green-troll/animated.glb and export a separate GLB.
```

To use the skills from other OpenCode projects, run this from the repository root.

```bash
skill_dir="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"
mkdir -p "$skill_dir"
cp -a .agents/skills/. "$skill_dir/"
```

For a separate Codex installation, copy the same skill directories to `${CODEX_HOME:-$HOME/.codex}/skills`. Keep each directory intact so its scripts, workflow templates, and references are available. Keep generation and bundling installed alongside each other to bundle clips automatically.

## Requirements

- **Generation** requires a reachable [ComfyUI Game Assets server](../system/comfyui/README.md#game-assets-on-comfyui-0500) with the workflow nodes and models installed. Use `--base-url` to target a different server. Prompt generation adds 3D framing and requests a transparent background. The default reference pose is neutral, with the head and gaze facing in the same direction as the torso. Use `--raw-image-prompt` to send the prompt verbatim. Repeat `--animation NAME=PROMPT` and add `--combine` for a custom bundled set.
- The browser GLB caps embedded base-color textures at 1024 × 1024 and uses quality-90 JPEG for opaque materials. Textures that supply transparency use PNG. Run with Pillow installed or pass `--no-web-export` to skip this file.
- **Bundling** runs locally with Python 3 and the GLBs.
- **Review** can check GLB metadata with Python 3. Use Blender or the target engine for visual and playback verification. Blender MCP is optional for review.
- **Cleanup** uses an active Blender MCP connection to edit the asset in its Blender scene. [Blender MCP connection guide](../.agents/skills/blender-mcp-asset-cleanup/references/connection.md)
