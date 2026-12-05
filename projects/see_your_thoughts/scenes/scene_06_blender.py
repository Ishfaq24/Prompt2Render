"""
Scene 06: The Ending (34.5s – 41.5s | Frames 1 – 210 @ 30 FPS)
Format: 1080x1920 (9:16 Vertical)
Render Engine: EEVEE / CYCLES
Narration: "Would you still think the same way... if the whole world could see inside your mind?"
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
    scene.frame_end = 210
    
    cam_data = bpy.data.cameras.new("EndCamera")
    cam_data.lens = 85.0
    cam_obj = bpy.data.objects.new("Camera", cam_data)
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = (0.0, -3.0, 0.0)
    cam_obj.rotation_euler = (math.radians(90), 0.0, 0.0)
    
    # Absolute Void World
    world = bpy.data.worlds.new("BlackVoidWorld")
    world.use_nodes = True
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        bg_node.inputs[0].default_value = (0.0, 0.0, 0.0, 1.0)
        bg_node.inputs[1].default_value = 0.0
    scene.world = world
    
    # Solitary glowing spark (fading out over time)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(0.0, 0.0, 0.0))
    spark = bpy.context.active_object
    spark.name = "FinalSpark"
    
    mat_spark = bpy.data.materials.new("FadingSpark")
    mat_spark.use_nodes = True
    bsdf = mat_spark.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.85, 0.3, 1.0)
        # Keyframe emission strength fading from 30 down to 0
        bsdf.inputs["Emission Strength"].default_value = 30.0
        bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=1)
        bsdf.inputs["Emission Strength"].default_value = 0.0
        bsdf.inputs["Emission Strength"].keyframe_insert(data_path="default_value", frame=160)
    spark.data.materials.append(mat_spark)
    
    # Point light keyframed to fade
    spark_light = bpy.data.lights.new("SparkLight", type='POINT')
    spark_light.energy = 100.0
    spark_light.color = (1.0, 0.85, 0.3)
    spark_light.keyframe_insert(data_path="energy", frame=1)
    spark_light.energy = 0.0
    spark_light.keyframe_insert(data_path="energy", frame=160)
    
    obj_sl = bpy.data.objects.new("SparkLight", spark_light)
    obj_sl.location = (0, 0, 0)
    bpy.context.collection.objects.link(obj_sl)
    
    print("Scene 06 successfully configured.")

if __name__ == "__main__":
    setup_scene()
