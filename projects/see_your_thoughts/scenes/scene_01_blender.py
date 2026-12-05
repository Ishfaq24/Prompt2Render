"""
Scene 01: The Hook (0.0s – 4.2s | Frames 1 – 126 @ 30 FPS)
Format: 1080x1920 (9:16 Vertical)
Render Engine: EEVEE / CYCLES
Narration: "What if you could actually see your thoughts?"
"""

import bpy
import math
import os

def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    
    # 1. Output & Resolution
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.resolution_percentage = 100
    scene.render.fps = 30
    scene.frame_start = 1
    scene.frame_end = 126
    
    # Color management
    scene.view_settings.view_transform = 'AgX' if hasattr(scene.view_settings, 'view_transform') else 'Filmic'
    scene.view_settings.look = 'High Contrast'
    
    # 2. Camera Setup
    cam_data = bpy.data.cameras.new("MainCamera")
    cam_data.lens = 65.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 2.0
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    
    # Camera keyframes: slow dolly in towards face
    cam_obj.location = (0.0, -3.2, 0.4)
    cam_obj.rotation_euler = (math.radians(85), 0.0, 0.0)
    cam_obj.keyframe_insert(data_path="location", frame=1)
    
    cam_obj.location = (0.0, -2.1, 0.45)
    cam_obj.keyframe_insert(data_path="location", frame=126)
    
    # 3. Environment Lighting (Obsidian Mind Void)
    world = bpy.data.worlds.new("VoidWorld")
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs[0].default_value = (0.005, 0.008, 0.015, 1.0)
        bg_node.inputs[1].default_value = 0.2
    scene.world = world
    
    # Dual Rim Lights for cinematic silhouette
    light_left = bpy.data.lights.new("RimLeft", type='AREA')
    light_left.energy = 250.0
    light_left.color = (0.1, 0.6, 1.0) # Electric cyan
    light_left.size = 2.0
    obj_ll = bpy.data.objects.new("RimLeft", light_left)
    obj_ll.location = (-1.8, 1.2, 1.0)
    obj_ll.rotation_euler = (math.radians(45), math.radians(-30), math.radians(-45))
    bpy.context.collection.objects.link(obj_ll)
    
    light_right = bpy.data.lights.new("RimRight", type='AREA')
    light_right.energy = 180.0
    light_right.color = (0.9, 0.3, 0.9) # Subtle magenta fill
    light_right.size = 2.0
    obj_lr = bpy.data.objects.new("RimRight", light_right)
    obj_lr.location = (1.8, 1.0, 0.8)
    bpy.context.collection.objects.link(obj_lr)
    
    # 4. Human Bust Asset
    asset_path = os.path.abspath(r"projects\see_your_thoughts\assets\human_bust.obj")
    if os.path.exists(asset_path):
        bpy.ops.wm.obj_import(filepath=asset_path)
        bust = bpy.context.selected_objects[0]
        bust.name = "HumanBust"
    else:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.9, location=(0, 0, 0.3))
        bust = bpy.context.active_object
        bust.scale = (0.85, 1.0, 1.2)
        
    # Bust Material (Matte Obsidian Silhouette)
    mat_bust = bpy.data.materials.new("ObsidianSkin")
    mat_bust.use_nodes = True
    bsdf = mat_bust.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.03, 1.0)
        bsdf.inputs["Roughness"].default_value = 0.35
        bsdf.inputs["Metallic"].default_value = 0.2
    bust.data.materials.append(mat_bust)
    
    # 5. Glowing Thought Particles (bursting from cranium at frame 90)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.03, subdivisions=2)
    particle_mesh = bpy.context.active_object
    particle_mesh.name = "ParticleInst"
    mat_glow = bpy.data.materials.new("NeuralGlow")
    mat_glow.use_nodes = True
    bsdf_glow = mat_glow.node_tree.nodes.get("Principled BSDF")
    if bsdf_glow:
        bsdf_glow.inputs["Emission Color"].default_value = (0.0, 0.9, 1.0, 1.0)
        bsdf_glow.inputs["Emission Strength"].default_value = 15.0
    particle_mesh.data.materials.append(mat_glow)
    
    # Emitter
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.45, location=(0, 0.0, 0.9))
    emitter = bpy.context.active_object
    emitter.name = "ThoughtEmitter"
    emitter.display_type = 'WIRE'
    
    ps = emitter.modifiers.new(name="ThoughtParticles", type='PARTICLE_SYSTEM')
    settings = ps.particle_system.settings
    settings.count = 500
    settings.frame_start = 60
    settings.frame_end = 110
    settings.lifetime = 80
    settings.normal_factor = 0.5
    settings.effector_weights.gravity = -0.4 # Rise upwards into space
    settings.render_type = 'OBJECT'
    settings.instance_object = particle_mesh
    
    print("Scene 01 successfully configured.")

if __name__ == "__main__":
    setup_scene()
