import os
import time
import math
import numpy as np
import cv2
import pyvista as pv

BASE_DIR = r"c:\projects\Prompt2Render\projects\see_your_thoughts"
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
RENDERS_DIR = os.path.join(BASE_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

WIDTH, HEIGHT = 1080, 1920
FPS = 30

def apply_cinematic_grade(frame, bloom=0.5, vignette=0.35, grain=0.015):
    """Applies volumetric bloom, vignette, and cinematic film grain."""
    # 1. Volumetric Bloom on highlights
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
    highlight_mask = cv2.cvtColor(thresh, cv2.COLOR_GRAY2BGR).astype(np.float32) / 255.0
    highlights = (frame.astype(np.float32) * highlight_mask)
    
    # Fast multi-scale blur
    h_small = cv2.resize(highlights, (WIDTH // 4, HEIGHT // 4))
    b1 = cv2.GaussianBlur(h_small, (21, 21), 0)
    b2 = cv2.GaussianBlur(h_small, (51, 51), 0)
    bloom_combined = cv2.resize(b1 * 0.6 + b2 * 0.4, (WIDTH, HEIGHT))
    
    graded = frame.astype(np.float32) + bloom_combined * bloom
    
    # 2. Vignette
    y, x = np.ogrid[:HEIGHT, :WIDTH]
    cx, cy = WIDTH / 2.0, HEIGHT / 2.0
    r = np.sqrt(((x - cx) / cx)**2 + ((y - cy) / cy)**2)
    vig_mask = 1.0 - np.clip((r - 0.5) * vignette, 0.0, 0.7)
    graded = graded * vig_mask[..., np.newaxis]
    
    # 3. Film grain
    if grain > 0:
        noise = np.random.randn(HEIGHT, WIDTH, 1).astype(np.float32) * (grain * 255.0)
        graded += noise
        
    return np.clip(graded, 0, 255).astype(np.uint8)

def render_scene_01(out_mp4):
    """Scene 01: The Hook (0.0s – 4.2s | 126 frames)"""
    num_frames = 126
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    pv.set_plot_theme('dark')
    plotter = pv.Plotter(off_screen=True, window_size=[WIDTH, HEIGHT])
    plotter.background_color = '#05070d'
    
    # Load bust
    bust_path = os.path.join(ASSETS_DIR, "human_bust.obj")
    bust = pv.read(bust_path)
    bust_actor = plotter.add_mesh(bust, color='#151821', pbr=True, metallic=0.3, roughness=0.45)
    
    # Thought particles initial state
    np.random.seed(42)
    n_pts = 400
    r_pts = np.random.uniform(0.05, 0.45, n_pts)
    th_pts = np.random.uniform(0, 2*np.pi, n_pts)
    z_pts = np.random.uniform(0.6, 1.1, n_pts)
    x_pts = r_pts * np.cos(th_pts)
    y_pts = r_pts * np.sin(th_pts)
    v_pts = np.column_stack((x_pts, y_pts, z_pts))
    
    particles = pv.PolyData(v_pts)
    part_actor = plotter.add_mesh(particles, color='#00e5ff', point_size=6.0, render_points_as_spheres=True)
    
    # Eyes glow
    eye_left = pv.Sphere(radius=0.035, center=(-0.16, -0.65, 0.38))
    eye_right = pv.Sphere(radius=0.035, center=(0.16, -0.65, 0.38))
    plotter.add_mesh(eye_left, color='#00f2fe')
    plotter.add_mesh(eye_right, color='#00f2fe')
    
    print("Rendering Scene 01...")
    for f in range(num_frames):
        # Dolly camera in
        t = f / float(num_frames)
        cam_y = -3.4 + 1.2 * t
        cam_z = 0.35 + 0.1 * t
        plotter.camera_position = [(0.0, cam_y, cam_z), (0.0, 0.0, 0.35), (0.0, 0.0, 1.0)]
        
        # Particle explosion after frame 65
        if f > 60:
            burst_t = (f - 60) / 66.0
            # Vortex swirl upward
            th_pts += 0.08
            z_pts += 0.03 + 0.05 * burst_t
            r_pts += 0.015 * burst_t
            v_pts[:, 0] = r_pts * np.cos(th_pts)
            v_pts[:, 1] = r_pts * np.sin(th_pts)
            v_pts[:, 2] = z_pts
            particles.points = v_pts
            
        frame = plotter.screenshot(return_img=True)
        # Convert RGB to BGR for OpenCV
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        graded = apply_cinematic_grade(bgr, bloom=0.6, vignette=0.4)
        writer.write(graded)
        
    plotter.close()
    writer.release()
    print(f"Scene 01 rendered to {out_mp4}")

def render_scene_02(out_mp4):
    """Scene 02: The First Thought (4.2s – 10.5s | 189 frames)"""
    num_frames = 189
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    pv.set_plot_theme('dark')
    plotter = pv.Plotter(off_screen=True, window_size=[WIDTH, HEIGHT])
    plotter.background_color = '#060a14'
    
    # Island
    island_path = os.path.join(ASSETS_DIR, "floating_island.obj")
    island = pv.read(island_path)
    plotter.add_mesh(island, color='#1e3f20', pbr=True, roughness=0.6, metallic=0.1)
    
    # Sun orb
    sun = pv.Sphere(radius=0.28, center=(0.6, 0.4, 0.8))
    plotter.add_mesh(sun, color='#ffd000', pbr=True, metallic=0.1, roughness=0.1)
    
    # Ambient drifting particle cloud
    np.random.seed(101)
    cloud_pts = np.random.uniform(-1.5, 1.5, (300, 3))
    cloud_pts[:, 2] = np.random.uniform(0.0, 1.8, 300)
    cloud = pv.PolyData(cloud_pts)
    plotter.add_mesh(cloud, color='#7df9ff', point_size=4.5, render_points_as_spheres=True)
    
    print("Rendering Scene 02...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Camera orbit
        angle = 0.35 + 1.2 * t
        r_cam = 3.6 - 0.5 * t
        cam_x = r_cam * math.sin(angle)
        cam_y = -r_cam * math.cos(angle)
        cam_z = 0.5 + 0.4 * t
        plotter.camera_position = [(cam_x, cam_y, cam_z), (0.0, 0.0, 0.2), (0.0, 0.0, 1.0)]
        
        # Sun orbit
        sun_angle = 1.0 + 1.5 * t
        sun_center = [0.7 * math.cos(sun_angle), 0.7 * math.sin(sun_angle), 0.8 + 0.1 * math.sin(3*t)]
        sun.points = (pv.Sphere(radius=0.28, center=sun_center)).points
        
        # Cloud drift
        cloud_pts[:, 2] += 0.005
        cloud_pts[cloud_pts[:, 2] > 2.0, 2] = 0.0
        cloud.points = cloud_pts
        
        frame = plotter.screenshot(return_img=True)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        graded = apply_cinematic_grade(bgr, bloom=0.7, vignette=0.35)
        writer.write(graded)
        
    plotter.close()
    writer.release()
    print(f"Scene 02 rendered to {out_mp4}")

def render_scene_03(out_mp4):
    """Scene 03: Memories (10.5s – 17.5s | 210 frames)"""
    num_frames = 210
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    pv.set_plot_theme('dark')
    plotter = pv.Plotter(off_screen=True, window_size=[WIDTH, HEIGHT])
    plotter.background_color = '#040710'
    
    np.random.seed(77)
    crystals = []
    centers = []
    rot_speeds = []
    
    # 10 floating memory crystals
    colors = ['#80d8ff', '#ffd54f', '#ea80fc', '#b9f6ca', '#ff8a80']
    for i in range(10):
        c_x = np.random.uniform(-1.2, 1.2)
        c_y = np.random.uniform(-2.5, 1.5)
        c_z = np.random.uniform(-0.9, 1.2)
        centers.append([c_x, c_y, c_z])
        rot_speeds.append(np.random.uniform(-0.02, 0.02, 3))
        
        c_mesh = pv.Cone(center=(c_x, c_y, c_z), direction=(0, 0, 1), radius=0.22, height=0.7, resolution=6)
        color = colors[i % len(colors)]
        plotter.add_mesh(c_mesh, color=color, pbr=True, metallic=0.7, roughness=0.15, opacity=0.85)
        
        # Glowing inner core
        core = pv.Sphere(radius=0.07, center=(c_x, c_y, c_z))
        plotter.add_mesh(core, color='#ffffff')
        crystals.append(c_mesh)
        
    print("Rendering Scene 03...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Slow cinematic dolly forward
        cam_y = -3.8 + 2.0 * t
        cam_x = 0.2 * math.sin(2 * np.pi * t)
        cam_z = 0.2 + 0.1 * math.cos(2 * np.pi * t)
        plotter.camera_position = [(cam_x, cam_y, cam_z), (0.0, cam_y + 2.5, 0.2), (0.0, 0.0, 1.0)]
        
        frame = plotter.screenshot(return_img=True)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        graded = apply_cinematic_grade(bgr, bloom=0.65, vignette=0.4)
        writer.write(graded)
        
    plotter.close()
    writer.release()
    print(f"Scene 03 rendered to {out_mp4}")

def render_scene_04(out_mp4):
    """Scene 04: Emotions (17.5s – 25.2s | 231 frames)"""
    num_frames = 231
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    pv.set_plot_theme('dark')
    plotter = pv.Plotter(off_screen=True, window_size=[WIDTH, HEIGHT])
    plotter.background_color = '#050308'
    
    # Left: Golden Solar Joy Core
    joy_core = pv.Sphere(radius=0.55, center=(-0.85, 0.0, 0.15))
    plotter.add_mesh(joy_core, color='#ffb300', pbr=True, metallic=0.2, roughness=0.1)
    
    # Golden swirling particle ribbon
    np.random.seed(99)
    gold_pts = []
    for th in np.linspace(0, 4*np.pi, 250):
        r = 0.6 + 0.3 * (th / (4*np.pi))
        gold_pts.append([-0.85 + r*np.cos(th), 0.1*np.sin(th), 0.15 + r*np.sin(th)])
    gold_poly = pv.PolyData(np.array(gold_pts))
    plotter.add_mesh(gold_poly, color='#ffe082', point_size=6.0, render_points_as_spheres=True)
    
    # Right: Dark obsidian fractured spikes (Fear)
    for k in range(7):
        pz = -0.6 + 0.25 * k
        spike = pv.Cone(center=(0.9 + 0.1*(k%2), 0.0, pz), direction=(-0.5, 0.0, 0.2), radius=0.18, height=1.1, resolution=5)
        plotter.add_mesh(spike, color='#2a0845', pbr=True, metallic=0.8, roughness=0.2)
        
    # Boundary collision sparks
    clash_pts = np.random.uniform(-0.15, 0.15, (80, 3))
    clash_pts[:, 2] = np.random.uniform(-0.5, 0.8, 80)
    clash = pv.PolyData(clash_pts)
    plotter.add_mesh(clash, color='#e040fb', point_size=5.0, render_points_as_spheres=True)
    
    print("Rendering Scene 04...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Push camera along clash line
        cam_z = 0.1 + 0.15 * math.sin(np.pi * t)
        cam_y = -3.2 + 0.4 * t
        plotter.camera_position = [(0.0, cam_y, cam_z), (0.0, 0.0, cam_z), (0.0, 0.0, 1.0)]
        
        # Jitter clash sparks
        clash_pts[:, 0] = np.random.uniform(-0.12, 0.12, 80)
        clash_pts[:, 1] = np.random.uniform(-0.1, 0.1, 80)
        clash.points = clash_pts
        
        frame = plotter.screenshot(return_img=True)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        graded = apply_cinematic_grade(bgr, bloom=0.75, vignette=0.35)
        writer.write(graded)
        
    plotter.close()
    writer.release()
    print(f"Scene 04 rendered to {out_mp4}")

def render_scene_05(out_mp4):
    """Scene 05: The Twist (25.2s – 34.5s | 279 frames)"""
    num_frames = 279
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    pv.set_plot_theme('dark')
    plotter = pv.Plotter(off_screen=True, window_size=[WIDTH, HEIGHT])
    plotter.background_color = '#060a12'
    
    # 7 Human Silhouettes in depth
    positions = [
        (0.0, 0.0, 0.0),
        (-1.2, 1.4, 0.0),
        (1.2, 1.5, 0.0),
        (-2.1, 2.9, 0.0),
        (2.0, 2.7, 0.0),
        (-0.7, 3.6, 0.0),
        (0.8, 3.9, 0.0)
    ]
    
    thought_halos = []
    colors = ['#00e5ff', '#ffeb3b', '#e040fb', '#00e676', '#ff5722', '#7c4dff', '#18ffff']
    for idx, (px, py, pz) in enumerate(positions):
        # Silhouette cylinder + head
        body = pv.Cylinder(center=(px, py, pz + 0.6), direction=(0, 0, 1), radius=0.28, height=1.2)
        head = pv.Sphere(center=(px, py, pz + 1.4), radius=0.22)
        plotter.add_mesh(body, color='#0f141e', pbr=True, roughness=0.8)
        plotter.add_mesh(head, color='#0f141e', pbr=True, roughness=0.8)
        
        # Radiating thought disc / halo
        halo = pv.Disc(center=(px, py, pz + 1.8), inner=0.25, outer=0.55 + 0.05*idx)
        plotter.add_mesh(halo, color=colors[idx % len(colors)], pbr=True, metallic=0.5, roughness=0.2)
        thought_halos.append(halo)
        
    # Connecting thought network lines
    lines = []
    for i in range(len(positions) - 1):
        p1 = [positions[i][0], positions[i][1], positions[i][2] + 1.8]
        p2 = [positions[i+1][0], positions[i+1][1], positions[i+1][2] + 1.8]
        line = pv.Line(p1, p2)
        plotter.add_mesh(line, color='#64ffda', line_width=3.0)
        
    print("Rendering Scene 05...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Rising crane move then zoom in
        if f < 170:
            crane_t = f / 170.0
            cam_y = -4.5 + 1.5 * crane_t
            cam_z = 1.6 + 0.8 * crane_t
            cam_look_z = 1.4
        else: # Time freeze snap-in
            freeze_t = (f - 170) / (num_frames - 170.0)
            cam_y = -3.0 + 1.2 * freeze_t
            cam_z = 2.4 - 1.0 * freeze_t
            cam_look_z = 1.4 - 0.2 * freeze_t
            
        plotter.camera_position = [(0.0, cam_y, cam_z), (0.0, 0.0, cam_look_z), (0.0, 0.0, 1.0)]
        
        frame = plotter.screenshot(return_img=True)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        graded = apply_cinematic_grade(bgr, bloom=0.7, vignette=0.4)
        writer.write(graded)
        
    plotter.close()
    writer.release()
    print(f"Scene 05 rendered to {out_mp4}")

def render_scene_06(out_mp4):
    """Scene 06: The Ending (34.5s – 41.5s | 210 frames)"""
    num_frames = 210
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    pv.set_plot_theme('dark')
    plotter = pv.Plotter(off_screen=True, window_size=[WIDTH, HEIGHT])
    plotter.background_color = '#020306'
    
    spark = pv.Sphere(radius=0.08, center=(0, 0, 0.2))
    spark_actor = plotter.add_mesh(spark, color='#ffd54f')
    
    print("Rendering Scene 06...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Spark fading from t=0.3 to 0.75
        fade = np.clip(1.0 - (f / 150.0), 0.0, 1.0)
        spark_rad = 0.08 * fade
        if spark_rad > 0.005:
            spark.points = pv.Sphere(radius=spark_rad, center=(0, 0, 0.2)).points
        else:
            spark.points = pv.Sphere(radius=0.001, center=(0, 0, -10.0)).points
            
        plotter.camera_position = [(0.0, -2.5, 0.2), (0.0, 0.0, 0.2), (0.0, 0.0, 1.0)]
        
        frame = plotter.screenshot(return_img=True)
        bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        
        # Overlay cinematic concluding question typography from frame 100 onwards
        if f > 80:
            text_fade = np.clip((f - 80) / 40.0, 0.0, 1.0)
            # Center typography with glow
            line1 = "WOULD YOU LET THE WORLD"
            line2 = "SEE YOUR THOUGHTS?"
            
            font = cv2.FONT_HERSHEY_SIMPLEX
            scale = 1.35
            thick = 3
            
            # Text size
            (w1, h1), _ = cv2.getTextSize(line1, font, scale, thick)
            (w2, h2), _ = cv2.getTextSize(line2, font, scale + 0.15, thick + 1)
            
            x1 = (WIDTH - w1) // 2
            y1 = HEIGHT // 2 - 30
            x2 = (WIDTH - w2) // 2
            y2 = HEIGHT // 2 + 60
            
            # Draw glowing text
            alpha = text_fade
            text_overlay = np.zeros_like(bgr)
            # Gold color BGR: (100, 215, 255)
            cv2.putText(text_overlay, line1, (x1, y1), font, scale, (120, 210, 255), thick, cv2.LINE_AA)
            cv2.putText(text_overlay, line2, (x2, y2), font, scale + 0.15, (80, 230, 255), thick + 1, cv2.LINE_AA)
            
            # Glow blur on text
            text_blur = cv2.GaussianBlur(text_overlay, (25, 25), 0)
            bgr = cv2.addWeighted(bgr, 1.0, text_overlay, alpha, 0)
            bgr = cv2.addWeighted(bgr, 1.0, text_blur, alpha * 0.7, 0)
            
        # Final fade out to black at very end (frames 180 to 210)
        if f > 175:
            end_fade = np.clip(1.0 - (f - 175) / 35.0, 0.0, 1.0)
            bgr = (bgr.astype(np.float32) * end_fade).astype(np.uint8)
            
        graded = apply_cinematic_grade(bgr, bloom=0.5, vignette=0.45)
        writer.write(graded)
        
    plotter.close()
    writer.release()
    print(f"Scene 06 rendered to {out_mp4}")

def main():
    t_start = time.time()
    
    render_scene_01(os.path.join(RENDERS_DIR, "scene_01_raw.mp4"))
    render_scene_02(os.path.join(RENDERS_DIR, "scene_02_raw.mp4"))
    render_scene_03(os.path.join(RENDERS_DIR, "scene_03_raw.mp4"))
    render_scene_04(os.path.join(RENDERS_DIR, "scene_04_raw.mp4"))
    render_scene_05(os.path.join(RENDERS_DIR, "scene_05_raw.mp4"))
    render_scene_06(os.path.join(RENDERS_DIR, "scene_06_raw.mp4"))
    
    total_time = time.time() - t_start
    print(f"\n=======================================================")
    print(f"All 6 Scenes Rendered Successfully in {total_time:.2f} seconds!")
    print(f"=======================================================")

if __name__ == "__main__":
    main()
