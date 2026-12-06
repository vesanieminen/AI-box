"""Run UniMate's rig preparation with the container's headless Blender."""
import runpy
import sys

sys.path[:0] = ["/opt/unimate", "/opt/unimate/Motion"]
sys.path.append("/opt/unimate-blender-deps")
sys.argv = ["rig_preprocess", *sys.argv[sys.argv.index("--") + 1:]]
runpy.run_module("data_process.rig_preprocess", run_name="__main__")
