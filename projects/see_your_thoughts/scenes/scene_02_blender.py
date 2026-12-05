"""
Scene 02: The First Thought (4.2s – 10.5s | Frames 1 – 189 @ 30 FPS)
Format: 1080x1920 (9:16 Vertical)
Render Engine: EEVEE / CYCLES
Narration: "Every time you imagined something... it would appear right in front of you."
"""

import bpy
import math
import os

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 189
    
    # Camera: Orbiting spiral around floating miniature mountain
    cam_data = bpy.data.cameras.new("OrbitCamera")
    cam_data.lens = 50.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.4
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    
    # Camera path animation (spiral orbit)
    for f in range(1, 190, 10):
        angle = math.radians(20 + 0.35 * f)
        radius = 3.6 - 0.003 * f
        cam_obj.location = (radius * math.sin(angle), -radius * math.cos(angle), 0.4 + 0.003 * f)
        cam_obj.rotation_euler = (math.radians(82 - 0.02 * f), 0.0, angle)
        cam_obj.keyframe_insert(data_path="location", frame=f)
        cam_obj.keyframe_insert(data_path="rotation_euler", frame=f)
        
    # Floating Island Mesh
    asset_path = os.path.abspath(r"projects\see_your_thoughts\assets\floating_island.obj")
    if os.path.exists(asset_path):
        bpy.ops.wm.obj_import(filepath=asset_path)
        island = bpy.context.selected_objects[0]
        island.name = "FloatingIsland"
    else:
        bpy.ops.mesh.primitive_cylinder_add(radius=1.2, depth=0.8, location=(0,0,0))
        island = bpy.context.active_object
        
    # Stylized Emerald / Moss Mountain Material
    mat_terrain = bpy.data.materials.new("MiniatureTerrain")
    mat_terrain.use_nodes = True
    bsdf = mat_terrain.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.04, 0.22, 0.12, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.65
    island.data.materials.append(mat_terrain)
    
    # Floating Miniature Sun Orb
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(0.6, 0.4, 0.75))
    sun_orb = bpy.context.active_object
    sun_orb.name = "ThoughtSun"
    
    mat_sun = bpy.data.materials.new("SunEmission")
    mat_sun.use_nodes = True
    bsdf_sun = mat_sun.node_tree.nodes.get("Principled BSDF")
    if bsdf_sun:
        bsdf_sun.inputs["Emission Color"].default_value = (1.0, 0.75, 0.15, 1.0)
        bsdf_sun.inputs["Emission Strength"].default_value = 25.0
    sun_orb.data.materials.append(mat_sun)
    
    # Sunlight source
    sun_light = bpy.data.lights.new("SunLight", type='POINT')
    sun_light.energy = 400.0
    sun_light.color = (1.0, 0.82, 0.3)
    sun_obj = bpy.data.objects.new("SunLight", sun_light)
    sun_obj.location = (0.6, 0.4, 0.75)
    bpy.context.collection.objects.link(sun_obj)
    
    print("Scene 02 successfully configured.")

if __name__ == "__main__":
    setup_scene()
