import os
import cv2
import numpy as np
import math

BASE_DIR = r"c:\projects\Prompt2Render\projects\see_your_thoughts"
STILLS_DIR = os.path.join(BASE_DIR, "assets", "cinematic_stills")
RENDERS_DIR = os.path.join(BASE_DIR, "renders")
os.makedirs(RENDERS_DIR, exist_ok=True)

WIDTH, HEIGHT = 1080, 1920
FPS = 30

def create_camera_zoom_pan(img, t, zoom_start=1.0, zoom_end=1.12, pan_x=0.0, pan_y=0.0):
    """Produces smooth, cinematic sub-pixel camera push-in and pan."""
    h, w = img.shape[:2]
    # Ease in-out
    ease = 0.5 - 0.5 * math.cos(math.pi * t)
    scale = zoom_start + (zoom_end - zoom_start) * ease
    
    # Calculate crop dimensions
    cw = int(w / scale)
    ch = int(h / scale)
    
    # Centers with pan
    cx = int(w / 2 + pan_x * ease * (w - cw) * 0.5)
    cy = int(h / 2 + pan_y * ease * (h - ch) * 0.5)
    
    x1 = max(0, min(w - cw, cx - cw // 2))
    y1 = max(0, min(h - ch, cy - ch // 2))
    x2 = x1 + cw
    y2 = y1 + ch
    
    cropped = img[y1:y2, x1:x2]
    return cv2.resize(cropped, (WIDTH, HEIGHT), interpolation=cv2.INTER_CUBIC)

def animate_scene_01(out_mp4, duration_sec=4.2):
    """Scene 01: The Hook (Portrait, rising bioluminescent neural sparks)"""
    num_frames = int(duration_sec * FPS)
    src = cv2.imread(os.path.join(STILLS_DIR, "scene_01.jpg"))
    if src.shape[:2] != (HEIGHT, WIDTH):
        src = cv2.resize(src, (WIDTH, HEIGHT))
        
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    # Particle simulation (neural sparks rising from cranium)
    np.random.seed(42)
    n_sparks = 120
    sparks_x = np.random.uniform(350, 730, n_sparks)
    sparks_y = np.random.uniform(150, 650, n_sparks)
    sparks_speed = np.random.uniform(2.5, 6.0, n_sparks)
    sparks_size = np.random.uniform(2, 5, n_sparks)
    sparks_phase = np.random.uniform(0, 2*np.pi, n_sparks)
    
    print("Animating Cinematic Scene 01...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Slow dramatic push in toward eyes
        frame = create_camera_zoom_pan(src, t, zoom_start=1.0, zoom_end=1.09, pan_y=-0.1)
        
        # Subtle opening eye / reveal light fade in first 0.8s
        if f < 25:
            dark_fade = np.clip(f / 25.0, 0.05, 1.0)
            frame = (frame.astype(np.float32) * dark_fade).astype(np.uint8)
            
        # Draw dynamic rising neural filaments & sparks
        overlay = np.zeros_like(frame)
        sparks_y -= sparks_speed
        sparks_x += np.sin(sparks_phase + f * 0.1) * 1.5
        # Reset sparks that float off top
        reset_mask = sparks_y < 50
        sparks_y[reset_mask] = np.random.uniform(500, 700, np.sum(reset_mask))
        sparks_x[reset_mask] = np.random.uniform(350, 730, np.sum(reset_mask))
        
        for i in range(n_sparks):
            sx, sy = int(sparks_x[i]), int(sparks_y[i])
            if 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
                col = (255, 230, 80) if (i % 2 == 0) else (230, 80, 240) # Cyan and magenta
                cv2.circle(overlay, (sx, sy), int(sparks_size[i]), col, -1)
                
        # Blur overlay for soft glow
        glow = cv2.GaussianBlur(overlay, (15, 15), 0)
        frame = cv2.add(frame, glow)
        frame = cv2.add(frame, overlay)
        writer.write(frame)
        
    writer.release()
    print(f"Scene 01 animated: {out_mp4}")

def animate_scene_02(out_mp4, duration_sec=6.3):
    """Scene 02: The First Thought (Miniature world, sun ray pulse & orbiting motes)"""
    num_frames = int(duration_sec * FPS)
    src = cv2.imread(os.path.join(STILLS_DIR, "scene_02.jpg"))
    if src.shape[:2] != (HEIGHT, WIDTH):
        src = cv2.resize(src, (WIDTH, HEIGHT))
        
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    np.random.seed(101)
    n_motes = 150
    motes_x = np.random.uniform(200, 880, n_motes)
    motes_y = np.random.uniform(400, 1300, n_motes)
    motes_speed = np.random.uniform(1.0, 3.5, n_motes)
    motes_phase = np.random.uniform(0, 2*np.pi, n_motes)
    
    print("Animating Cinematic Scene 02...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Slow orbit-pan: zooming slightly and panning across the miniature island
        frame = create_camera_zoom_pan(src, t, zoom_start=1.02, zoom_end=1.14, pan_x=0.08, pan_y=-0.05)
        
        # Sun pulse breathing glow
        pulse = 1.0 + 0.08 * math.sin(2 * np.pi * t * 2.0)
        # Golden floating dust motes
        overlay = np.zeros_like(frame)
        motes_y -= motes_speed * 0.8
        motes_x += np.cos(motes_phase + f * 0.08) * 1.2
        reset_mask = motes_y < 350
        motes_y[reset_mask] = np.random.uniform(1100, 1300, np.sum(reset_mask))
        
        for i in range(n_motes):
            mx, my = int(motes_x[i]), int(motes_y[i])
            if 0 <= mx < WIDTH and 0 <= my < HEIGHT:
                alpha = 0.5 + 0.5 * math.sin(motes_phase[i] + f * 0.15)
                col = (int(100 * alpha), int(210 * alpha), int(255 * alpha))
                cv2.circle(overlay, (mx, my), 2, col, -1)
                
        glow = cv2.GaussianBlur(overlay, (11, 11), 0)
        frame = cv2.add(frame, glow)
        writer.write(frame)
        
    writer.release()
    print(f"Scene 02 animated: {out_mp4}")

def animate_scene_03(out_mp4, duration_sec=7.0):
    """Scene 03: Memories (Weightless drifting glass prisms & prismatic caustic sparkles)"""
    num_frames = int(duration_sec * FPS)
    src = cv2.imread(os.path.join(STILLS_DIR, "scene_03.jpg"))
    if src.shape[:2] != (HEIGHT, WIDTH):
        src = cv2.resize(src, (WIDTH, HEIGHT))
        
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    np.random.seed(77)
    n_glints = 80
    glint_x = np.random.uniform(150, 930, n_glints)
    glint_y = np.random.uniform(200, 1700, n_glints)
    glint_freq = np.random.uniform(1.5, 4.0, n_glints)
    glint_offset = np.random.uniform(0, 2*np.pi, n_glints)
    
    print("Animating Cinematic Scene 03...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Gentle floating dolly drift through memory crystals
        frame = create_camera_zoom_pan(src, t, zoom_start=1.0, zoom_end=1.11, pan_x=-0.05, pan_y=0.08)
        
        # Caustic shimmer glints
        overlay = np.zeros_like(frame)
        for i in range(n_glints):
            shimmer = max(0.0, math.sin(glint_offset[i] + 2 * np.pi * t * glint_freq[i])) ** 4
            if shimmer > 0.15:
                gx, gy = int(glint_x[i]), int(glint_y[i])
                sz = int(shimmer * 6) + 1
                col = (int(255 * shimmer), int(240 * shimmer), int(220 * shimmer))
                cv2.circle(overlay, (gx, gy), sz, col, -1)
                # Anamorphic cross flare on bright glints
                if shimmer > 0.6:
                    cv2.line(overlay, (gx - sz*3, gy), (gx + sz*3, gy), col, 1)
                    
        glow = cv2.GaussianBlur(overlay, (15, 15), 0)
        frame = cv2.add(frame, glow)
        frame = cv2.add(frame, overlay)
        writer.write(frame)
        
    writer.release()
    print(f"Scene 03 animated: {out_mp4}")

def animate_scene_04(out_mp4, duration_sec=7.7):
    """Scene 04: Emotions (Golden solar turbulence vs dark smoke collision)"""
    num_frames = int(duration_sec * FPS)
    src = cv2.imread(os.path.join(STILLS_DIR, "scene_04.jpg"))
    if src.shape[:2] != (HEIGHT, WIDTH):
        src = cv2.resize(src, (WIDTH, HEIGHT))
        
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    np.random.seed(99)
    n_sparks = 100
    sparks_y = np.random.uniform(200, 1700, n_sparks)
    sparks_x = np.random.uniform(480, 600, n_sparks) # Center collision boundary
    sparks_vx = np.random.uniform(-3.0, 3.0, n_sparks)
    sparks_vy = np.random.uniform(-4.0, 4.0, n_sparks)
    
    print("Animating Cinematic Scene 04...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Camera tracking down the clash boundary with subtle intensity breathing
        frame = create_camera_zoom_pan(src, t, zoom_start=1.03, zoom_end=1.13, pan_x=0.03, pan_y=0.05)
        
        # Collision boundary electrical sparks
        overlay = np.zeros_like(frame)
        sparks_x += sparks_vx
        sparks_y += sparks_vy
        # Reset sparks that escape boundary
        reset = (sparks_x < 420) | (sparks_x > 660) | (sparks_y < 100) | (sparks_y > 1800)
        sparks_x[reset] = np.random.uniform(490, 590, np.sum(reset))
        sparks_y[reset] = np.random.uniform(300, 1600, np.sum(reset))
        sparks_vx[reset] = np.random.uniform(-4.0, 4.0, np.sum(reset))
        sparks_vy[reset] = np.random.uniform(-4.0, 4.0, np.sum(reset))
        
        for i in range(n_sparks):
            sx, sy = int(sparks_x[i]), int(sparks_y[i])
            if 0 <= sx < WIDTH and 0 <= sy < HEIGHT:
                col = (255, 255, 255) if (i % 3 == 0) else (255, 180, 50)
                cv2.circle(overlay, (sx, sy), 2, col, -1)
                
        glow = cv2.GaussianBlur(overlay, (9, 9), 0)
        frame = cv2.add(frame, glow)
        writer.write(frame)
        
    writer.release()
    print(f"Scene 04 animated: {out_mp4}")

def animate_scene_05(out_mp4, duration_sec=9.3):
    """Scene 05: The Twist (Connected minds, traveling neural pulses, time freeze snap)"""
    num_frames = int(duration_sec * FPS)
    src = cv2.imread(os.path.join(STILLS_DIR, "scene_05.jpg"))
    if src.shape[:2] != (HEIGHT, WIDTH):
        src = cv2.resize(src, (WIDTH, HEIGHT))
        
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    freeze_frame = int(FPS * 5.0) # Time freeze at t=5.0s (narrator: "everyone could see...")
    
    print("Animating Cinematic Scene 05...")
    for f in range(num_frames):
        t = f / float(num_frames)
        
        if f < freeze_frame:
            # Slow rising crane reveal
            motion_t = f / float(freeze_frame)
            frame = create_camera_zoom_pan(src, motion_t, zoom_start=1.0, zoom_end=1.06, pan_y=-0.08)
        else:
            # Sudden snap zoom into the central character
            snap_t = (f - freeze_frame) / float(num_frames - freeze_frame)
            snap_ease = 1.0 - math.exp(-3.5 * snap_t)
            frame = create_camera_zoom_pan(src, snap_ease, zoom_start=1.06, zoom_end=1.18, pan_y=0.12)
            
        # Subtle rain mist / bioluminescent shimmer in upper canopy
        overlay = np.zeros_like(frame)
        if f < freeze_frame:
            n_pulses = 30
            for k in range(n_pulses):
                px = int(WIDTH * (0.2 + 0.6 * ((k * 0.17 + f * 0.02) % 1.0)))
                py = int(HEIGHT * (0.1 + 0.25 * ((k * 0.23 + f * 0.015) % 1.0)))
                col = (255, 230, 100) if (k % 2 == 0) else (100, 240, 255)
                cv2.circle(overlay, (px, py), 3, col, -1)
            glow = cv2.GaussianBlur(overlay, (15, 15), 0)
            frame = cv2.add(frame, glow)
            
        writer.write(frame)
        
    writer.release()
    print(f"Scene 05 animated: {out_mp4}")

def animate_scene_06(out_mp4, duration_sec=7.0):
    """Scene 06: The Ending (Solitary pulsing thought spark, dissolution, final title)"""
    num_frames = int(duration_sec * FPS)
    src = cv2.imread(os.path.join(STILLS_DIR, "scene_06.jpg"))
    if src.shape[:2] != (HEIGHT, WIDTH):
        src = cv2.resize(src, (WIDTH, HEIGHT))
        
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_mp4, fourcc, FPS, (WIDTH, HEIGHT))
    
    print("Animating Cinematic Scene 06...")
    for f in range(num_frames):
        t = f / float(num_frames)
        # Slow delicate drift into the void
        frame = create_camera_zoom_pan(src, t, zoom_start=1.0, zoom_end=1.12, pan_x=0.01, pan_y=0.01)
        
        # Spark fading out slowly between frame 80 and 150
        if f > 80:
            fade_out = np.clip(1.0 - (f - 80) / 70.0, 0.0, 1.0)
            # Attenuate the central spark
            frame = (frame.astype(np.float32) * (0.15 + 0.85 * fade_out)).astype(np.uint8)
            
        # Final Question Typography Reveal (frame 110 to 190)
        # Clean, cinematic, glowing typography
        if f > 110:
            title_alpha = np.clip((f - 110) / 30.0, 0.0, 1.0)
            text_overlay = np.zeros_like(frame)
            
            line1 = "WOULD YOU LET THE WORLD"
            line2 = "SEE YOUR THOUGHTS?"
            
            font = cv2.FONT_HERSHEY_DUPLEX
            scale = 1.35
            thick = 2
            
            (w1, h1), _ = cv2.getTextSize(line1, font, scale, thick)
            (w2, h2), _ = cv2.getTextSize(line2, font, scale + 0.2, thick + 1)
            
            x1 = (WIDTH - w1) // 2
            y1 = HEIGHT // 2 - 30
            x2 = (WIDTH - w2) // 2
            y2 = HEIGHT // 2 + 55
            
            # Gold color BGR: (130, 215, 255)
            cv2.putText(text_overlay, line1, (x1, y1), font, scale, (160, 220, 255), thick, cv2.LINE_AA)
            cv2.putText(text_overlay, line2, (x2, y2), font, scale + 0.2, (100, 235, 255), thick + 1, cv2.LINE_AA)
            
            # Soft atmospheric text glow
            blur1 = cv2.GaussianBlur(text_overlay, (21, 21), 0)
            blur2 = cv2.GaussianBlur(text_overlay, (51, 51), 0)
            
            frame = cv2.addWeighted(frame, 1.0, text_overlay, title_alpha, 0)
            frame = cv2.addWeighted(frame, 1.0, blur1, title_alpha * 0.8, 0)
            frame = cv2.addWeighted(frame, 1.0, blur2, title_alpha * 0.5, 0)
            
        # Final fade to black at very end (last 25 frames)
        if f > 185:
            end_fade = np.clip(1.0 - (f - 185) / 25.0, 0.0, 1.0)
            frame = (frame.astype(np.float32) * end_fade).astype(np.uint8)
            
        writer.write(frame)
        
    writer.release()
    print(f"Scene 06 animated: {out_mp4}")

def main():
    animate_scene_01(os.path.join(RENDERS_DIR, "scene_01_raw.mp4"), duration_sec=4.2)
    animate_scene_02(os.path.join(RENDERS_DIR, "scene_02_raw.mp4"), duration_sec=6.3)
    animate_scene_03(os.path.join(RENDERS_DIR, "scene_03_raw.mp4"), duration_sec=7.0)
    animate_scene_04(os.path.join(RENDERS_DIR, "scene_04_raw.mp4"), duration_sec=7.7)
    animate_scene_05(os.path.join(RENDERS_DIR, "scene_05_raw.mp4"), duration_sec=9.3)
    animate_scene_06(os.path.join(RENDERS_DIR, "scene_06_raw.mp4"), duration_sec=7.0)
    print("\nAll 6 cinematic scenes animated successfully!")

if __name__ == "__main__":
    main()
