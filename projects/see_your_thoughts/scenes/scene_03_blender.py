"""
Scene 03: Memories (10.5s – 17.5s | Frames 1 – 210 @ 30 FPS)
Format: 1080x1920 (9:16 Vertical)
Render Engine: EEVEE / CYCLES
Narration: "Your memories would become visible... every beautiful moment, every forgotten face."
"""

import bpy
import math
import random

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 210
    
    # Camera: Slow floating dolly through floating glass memory prisms
    cam_data = bpy.data.cameras.new("DollyCamera")
    cam_data.lens = 75.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 1.8
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    
    # Camera path: moving forward on Y axis
    cam_obj.location = (0.0, -4.5, 0.2)
    cam_obj.keyframe_insert(data_path="location", frame=1)
    
    cam_obj.location = (0.1, -1.8, 0.4)
    cam_obj.keyframe_insert(data_path="location", frame=210)
    
    # Glass Material with Dispersion and Caustics
    mat_glass = bpy.data.materials.new("MemoryGlass")
    mat_glass.use_nodes = True
    bsdf = mat_glass.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.95, 0.98, 1.0, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.05
        bsdf.inputs["Transmission Weight"].default_value = 0.95
        bsdf.inputs["IOR"].default_value = 1.52
        
    # Floating Memory Prisms
    random.seed(42)
    for i in range(12):
        bpy.ops.mesh.primitive_ico_sphere_add(
            subdivisions=1,
            radius=random.uniform(0.18, 0.38),
            location=(
                random.uniform(-1.2, 1.2),
                random.uniform(-3.5, 1.5),
                random.uniform(-0.8, 1.4)
            )
        )
        shard = bpy.context.active_object
        shard.name = f"MemoryShard_{i}"
        shard.scale = (random.uniform(0.6, 1.4), random.uniform(0.6, 1.4), random.uniform(1.2, 2.0))
        shard.data.materials.append(mat_glass)
        
        # Slow floating rotation animation
        shard.rotation_euler = (random.uniform(0, 3), random.uniform(0, 3), random.uniform(0, 3))
        shard.keyframe_insert(data_path="rotation_euler", frame=1)
        shard.rotation_euler = (shard.rotation_euler[0] + 0.6, shard.rotation_euler[1] + 0.4, shard.rotation_euler[2] + 0.5)
        shard.keyframe_insert(data_path="rotation_euler", frame=210)
        
        # Interior memory light inside shard
        light = bpy.data.lights.new(f"MemLight_{i}", type='POINT')
        light.energy = 25.0
        light.color = (random.uniform(0.4, 1.0), random.uniform(0.6, 1.0), 1.0)
        light_obj = bpy.data.objects.new(f"MemLight_{i}", light)
        light_obj.location = shard.location
        bpy.context.collection.objects.link(light_obj)
        
    print("Scene 03 successfully configured.")

if __name__ == "__main__":
    setup_scene()
