"""Connect native ComfyUI GLB files to the SkinToken rigging node."""

from pathlib import Path

import folder_paths
import trimesh
from comfy_api.latest import ComfyExtension, io, ui

Trimesh = io.Custom("TRIMESH")


class SkinTokenLoadMesh(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="LocalSkinTokenLoadMesh",
            display_name="GLB to SkinToken Mesh",
            category="3d/SkinToken",
            inputs=[io.MultiType.Input("model_3d", types=[io.File3DAny, io.File3DGLB])],
            outputs=[Trimesh.Output(display_name="TRIMESH")],
        )

    @classmethod
    def execute(cls, model_3d):
        if model_3d is None or model_3d.format != "glb":
            raise ValueError("Select a GLB in Load 3D (Advanced).")
        mesh = trimesh.load(model_3d.get_source(), file_type="glb", force="mesh", process=False)
        if mesh.is_empty:
            raise ValueError("The GLB does not contain a triangle mesh.")
        return io.NodeOutput(mesh)


class SkinTokenResult(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="LocalSkinTokenResult",
            display_name="SkinToken Rigged Model",
            category="3d/SkinToken",
            is_output_node=True,
            inputs=[io.String.Input("rigged_path", force_input=True)],
            outputs=[],
        )

    @classmethod
    def execute(cls, rigged_path):
        path = Path(rigged_path).resolve(strict=True)
        for directory, kind in (
            (folder_paths.get_output_directory(), io.FolderType.output),
            (folder_paths.get_temp_directory(), io.FolderType.temp),
        ):
            root = Path(directory).resolve()
            if path.is_relative_to(root) and path.is_file() and path.suffix.lower() in {".glb", ".fbx"}:
                relative = path.relative_to(root)
                subfolder = relative.parent.as_posix() if len(relative.parts) > 1 else ""
                saved = ui.SavedResult(relative.name, subfolder, kind)
                return io.NodeOutput(ui=ui.Saved3DModels([saved]))
        raise ValueError("The rigged file must be a GLB or FBX in ComfyUI's output or temp directory.")


class SkinTokenIO(ComfyExtension):
    async def get_node_list(self):
        return [SkinTokenLoadMesh, SkinTokenResult]


async def comfy_entrypoint():
    return SkinTokenIO()
