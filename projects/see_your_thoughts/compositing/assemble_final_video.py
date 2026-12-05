import os
import subprocess
import json

BASE_DIR = r"c:\projects\Prompt2Render\projects\see_your_thoughts"
RENDERS_DIR = os.path.join(BASE_DIR, "renders")
AUDIO_DIR = os.path.join(BASE_DIR, "audio")
COMPOSITING_DIR = os.path.join(BASE_DIR, "compositing")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
os.makedirs(OUTPUT_DIR, exist_ok=True)

FFMPEG_BIN = r"C:\Users\Ishfaq\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0-full_build\bin\ffmpeg.exe"

def assemble_master_video():
    # 1. Create ffmpeg concat demuxer file list
    concat_txt_path = os.path.join(COMPOSITING_DIR, "concat_list.txt")
    scenes = [
        "scene_01_raw.mp4",
        "scene_02_raw.mp4",
        "scene_03_raw.mp4",
        "scene_04_raw.mp4",
        "scene_05_raw.mp4",
        "scene_06_raw.mp4"
    ]
    with open(concat_txt_path, "w", encoding="utf-8") as f:
        for sc in scenes:
            sc_path = os.path.join(RENDERS_DIR, sc).replace("\\", "/")
            f.write(f"file '{sc_path}'\n")
            
    # Concatenated raw video
    concat_video = os.path.join(COMPOSITING_DIR, "assembled_visuals.mp4")
    print("Concatenating 6 scene visual renders...")
    cmd_concat = [
        FFMPEG_BIN,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_txt_path,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "17",
        "-pix_fmt", "yuv420p",
        concat_video
    ]
    subprocess.run(cmd_concat, check=True)
    print(f"Concatenated video ready: {concat_video}")
    
    # 2. Combine with mastered audio soundtrack and burn in subtitles using native ASS filter with 1080x1920 PlayRes
    master_audio = os.path.join(AUDIO_DIR, "master_audio.wav")
    final_mp4 = os.path.join(OUTPUT_DIR, "What_If_You_Could_See_Your_Thoughts_Master.mp4")
    ass_path = os.path.join(COMPOSITING_DIR, "subtitles.ass").replace("\\", "/").replace(":", "\\:")
    
    sub_filter = f"ass='{ass_path}'"
    
    print("Compositing master video with audio and subtitles...")
    cmd_master = [
        FFMPEG_BIN,
        "-y",
        "-i", concat_video,
        "-i", master_audio,
        "-vf", sub_filter,
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "320k",
        "-ar", "48000",
        "-shortest",
        final_mp4
    ]
    subprocess.run(cmd_master, check=True)
    print(f"\n Master publication-ready video exported successfully to:\n{final_mp4}")
    
    # 3. Generate high-resolution thumbnail (at t=8.5s during Scene 2 floating world reveal)
    thumb_path = os.path.join(OUTPUT_DIR, "thumbnail.png")
    cmd_thumb = [
        FFMPEG_BIN,
        "-y",
        "-ss", "00:00:08.500",
        "-i", final_mp4,
        "-vframes", "1",
        "-q:v", "2",
        thumb_path
    ]
    subprocess.run(cmd_thumb, check=True)
    print(f"Master vertical thumbnail generated: {thumb_path}")
    
    return final_mp4, thumb_path

if __name__ == "__main__":
    assemble_master_video()
