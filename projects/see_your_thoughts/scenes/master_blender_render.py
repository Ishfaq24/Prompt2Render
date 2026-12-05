"""
Master Blender Render Runner
Executes scenes 1 through 6 in Blender headless mode (-b -P) and outputs animation frames.
"""

import subprocess
import os
import sys

SCENE_SCRIPTS = [
    "scene_01_blender.py",
    "scene_02_blender.py",
    "scene_03_blender.py",
    "scene_04_blender.py",
    "scene_05_blender.py",
    "scene_06_blender.py",
]

def render_with_blender(blender_bin="blender"):
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(os.path.dirname(base_dir), "renders")
    os.makedirs(output_dir, exist_ok=True)
    
    for script_name in SCENE_SCRIPTS:
        script_path = os.path.join(base_dir, script_name)
        print(f"--- Running {script_name} with {blender_bin} ---")
        cmd = [
            blender_bin,
            "-b",
            "-P", script_path,
            "-o", os.path.join(output_dir, script_name.replace(".py", "_frame_####.png")),
            "-a"
        ]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True)
            print(f"Blender output code: {res.returncode}")
        except FileNotFoundError:
            print(f"Blender binary not found at '{blender_bin}'.")
            return False
    return True

if __name__ == "__main__":
    b_bin = sys.argv[1] if len(sys.argv) > 1 else "blender"
    render_with_blender(b_bin)
