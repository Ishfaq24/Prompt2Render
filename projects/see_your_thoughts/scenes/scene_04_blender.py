"""
Scene 04: Emotions (17.5s – 25.2s | Frames 1 – 231 @ 30 FPS)
Format: 1080x1920 (9:16 Vertical)
Render Engine: EEVEE / CYCLES
Narration: "Your happiness might glow like sunlight... but your fears could look like darkness."
"""

import bpy
import math

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 231
    
    cam_data = bpy.data.cameras.new("SplitCamera")
    cam_data.lens = 55.0
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = (0.0, -3.8, 0.0)
    cam_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    
    # Left Side: Radiant Golden Solar Orb & Streamlines (Happiness)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.6, location=(-1.1, 0.0, 0.2))
    solar_core = bpy.context.active_object
    solar_core.name = "JoyCore"
    
    mat_gold = bpy.data.materials.new("JoyGold")
    mat_gold.use_nodes = True
    bsdf_gold = mat_gold.node_tree.nodes.get("Principled BSDF")
    if bsdf_gold:
        bsdf_gold.inputs["Emission Color"].default_value = (1.0, 0.72, 0.08, 1.0)
        bsdf_gold.inputs["Emission Strength"].default_value = 20.0
    solar_core.data.materials.append(mat_gold)
    
    light_gold = bpy.data.lights.new("JoyLight", type='POINT')
    light_gold.energy = 600.0
    light_gold.color = (1.0, 0.8, 0.2)
    obj_lg = bpy.data.objects.new("JoyLight", light_gold)
    obj_lg.location = (-1.1, -0.4, 0.2)
    bpy.context.collection.objects.link(obj_lg)
    
    # Right Side: Obsidian Tendrils / Fractured Spikes (Fear)
    for k in range(8):
        bpy.ops.mesh.primitive_cone_add(radius1=0.2, depth=1.6, location=(1.1 + 0.15*math.sin(k), 0.0, -0.6 + 0.25*k))
        spike = bpy.context.active_object
        spike.name = f"FearSpike_{k}"
        spike.rotation_euler = (math.radians(15 * (k%3)), math.radians(-35), math.radians(20 * k))
        
        mat_dark = bpy.data.materials.new("ObsidianDark")
        mat_dark.use_nodes = True
        bsdf_dark = mat_dark.node_tree.nodes.get("Principled BSDF")
        if bsdf_dark:
            bsdf_dark.inputs["Base Color"].default_value = (0.01, 0.005, 0.02, 1.0)
            bsdf_dark.inputs["Roughness"].default_value = 0.2
            bsdf_dark.inputs["Metallic"].default_value = 0.9
            bsdf_dark.inputs["Emission Color"].default_value = (0.35, 0.02, 0.45, 1.0) # sinister deep purple emission edge
            bsdf_dark.inputs["Emission Strength"].default_value = 3.5
        spike.data.materials.append(mat_dark)
        
    print("Scene 04 successfully configured.")

if __name__ == "__main__":
    setup_scene()
