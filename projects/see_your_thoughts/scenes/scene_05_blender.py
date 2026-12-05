"""
Scene 05: The Twist (25.2s – 34.5s | Frames 1 – 279 @ 30 FPS)
Format: 1080x1920 (9:16 Vertical)
Render Engine: EEVEE / CYCLES
Narration: "But imagine... if everyone could see what you were thinking."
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
    scene.frame_end = 279
    
    # Camera crane move up, then slow dolly in
    cam_data = bpy.data.cameras.new("TwistCamera")
    cam_data.lens = 45.0
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    
    cam_obj.location = (0.0, -5.5, 2.2)
    cam_obj.rotation_euler = (math.radians(72), 0.0, 0.0)
    cam_obj.keyframe_insert(data_path="location", frame=1)
    
    cam_obj.location = (0.0, -2.8, 0.8)
    cam_obj.rotation_euler = (math.radians(82), 0.0, 0.0)
    cam_obj.keyframe_insert(data_path="location", frame=279)
    
    # Material for crowd silhouettes
    mat_sil = bpy.data.materials.new("CrowdSil")
    mat_sil.use_nodes = True
    bsdf = mat_sil.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.02, 0.03, 0.05, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.8
        
    # 7 Human Silhouettes positioned in depth
    positions = [
        (0.0, 0.0, 0.0),       # Hero in front center
        (-1.4, 1.2, 0.0),
        (1.4, 1.3, 0.0),
        (-2.2, 2.8, 0.0),
        (2.1, 2.6, 0.0),
        (-0.8, 3.5, 0.0),
        (0.9, 3.8, 0.0)
    ]
    
    for idx, (px, py, pz) in enumerate(positions):
        # Stylized bust/figure
        bpy.ops.mesh.primitive_cylinder_add(radius=0.35, depth=1.6, location=(px, py, pz + 0.8))
        body = bpy.context.active_object
        body.name = f"Figure_{idx}"
        body.data.materials.append(mat_sil)
        
        # Head
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.28, location=(px, py, pz + 1.8))
        head = bpy.context.active_object
        head.data.materials.append(mat_sil)
        
        # Radiating Thought Halo / Network above head
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55 + 0.05*idx, minor_radius=0.03, location=(px, py, pz + 2.1))
        halo = bpy.context.active_object
        
        mat_halo = bpy.data.materials.new(f"ThoughtHalo_{idx}")
        mat_halo.use_nodes = True
        bsdf_h = mat_halo.node_tree.nodes.get("Principled BSDF")
        if bsdf_h:
            # Different thought coloration per person
            hue = (idx * 0.15) % 1.0
            bsdf_h.inputs["Emission Color"].default_value = (0.2 + 0.7*math.sin(hue*6), 0.5 + 0.5*math.cos(hue*6), 0.9, 1.0)
            bsdf_h.inputs["Emission Strength"].default_value = 12.0
        halo.data.materials.append(mat_halo)
        
    print("Scene 05 successfully configured.")

if __name__ == "__main__":
    setup_scene()
