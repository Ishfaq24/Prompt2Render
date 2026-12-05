"""Batch renderer and assembler for DBMS Foundations & 3-Tier Architecture Video.

Renders scenes 01 to 06 with Manim CE, normalises each clip to match narration audio,
concatenates them, masters audio to -14 LUFS, muxes final.mp4, generates captions.srt,
chapters.txt, thumbnail, upload packet, automatically embeds the cinematic outro watermark,
and copies to Final Results.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prompt2render import cfg, captions, project, visuals, watermark

PROJECT_SLUG = "dbms-foundations-architecture"
PROJ_DIR = ROOT / "projects" / PROJECT_SLUG
SCENES_DIR = PROJ_DIR / "scenes"
SECTIONS_DIR = PROJ_DIR / "sections"
BUILD_DIR = PROJ_DIR / "build"
OUT_DIR = PROJ_DIR / "out"
FINAL_RESULTS_DIR = ROOT / "Final Results"

def render_scene(stem: str, force: bool = False) -> Path:
    scene_class = f"Scene{stem}"
    py_file = SCENES_DIR / f"scene_{stem}.py"
    work = BUILD_DIR / "manim"
    work.mkdir(parents=True, exist_ok=True)

    target_clip = work / "videos" / f"scene_{stem}" / "1080p30" / f"{scene_class}.mp4"
    if not force and target_clip.exists() and target_clip.stat().st_mtime >= py_file.stat().st_mtime:
        print(f"  [Cache hit] {scene_class} is up-to-date -> {target_clip.name}")
        return target_clip

    print(f"\n>>> Rendering {scene_class} from {py_file.name}...")
    cmd = [
        sys.executable, "-m", "manim", "-qh", "--format", "mp4",
        "--fps", str(cfg.FPS), "-r", f"{cfg.WIDTH},{cfg.HEIGHT}",
        "--media_dir", str(work), str(py_file), scene_class
    ]
    t0 = time.time()
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    res = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        print(f"ERROR rendering {scene_class}:\n{res.stderr or res.stdout}")
        sys.exit(1)

    made = sorted(work.rglob(f"{scene_class}.mp4"), key=lambda p: p.stat().st_mtime_ns)
    if not made:
        sys.exit(f"No {scene_class}.mp4 found under {work}")

    print(f"  Finished {scene_class} in {time.time() - t0:.1f}s -> {made[-1]}")
    return made[-1]

def build_srt_from_align(proj_dir: Path, out_srt: Path):
    align_dir = proj_dir / "build" / "align"
    srt_lines = []
    card_idx = 1

    def fmt_time(sec: float) -> str:
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        ms = int(round((sec - int(sec)) * 1000))
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    amap_file = proj_dir / "build" / "audio_map.json"
    amap = json.loads(amap_file.read_text(encoding="utf-8"))

    for stem in sorted(amap["sections"].keys()):
        sec_start = amap["sections"][stem]["start"]
        sec_file = align_dir / f"{stem}.json"
        if not sec_file.exists():
            continue
        data = json.loads(sec_file.read_text(encoding="utf-8"))
        for s in data["sentences"]:
            start_ts = sec_start + s["start"]
            end_ts = sec_start + s["end"]
            text = s["text"].strip()
            srt_lines.append(f"{card_idx}\n{fmt_time(start_ts)} --> {fmt_time(end_ts)}\n{text}\n")
            card_idx += 1

    out_srt.write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"  Generated {card_idx - 1} subtitle cues -> {out_srt.name}")

def main():
    force = "--force" in sys.argv or True  # Re-render with new fonts & layouts
    print("==========================================================")
    print(" DBMS Foundations Video: Batch Render & Production Assembly")
    print("==========================================================")

    # 1. Load audio durations
    amap_file = BUILD_DIR / "audio_map.json"
    if not amap_file.exists():
        sys.exit(f"Missing {amap_file} - run voice and align first")
    amap = json.loads(amap_file.read_text(encoding="utf-8"))

    stems = ["01", "02", "03", "04", "05", "06"]
    section_clips = []

    # 2. Render and normalise each scene
    for stem in stems:
        dur = float(amap["sections"][stem]["dur"])
        raw_clip = render_scene(stem, force=force)
        dst_clip = SECTIONS_DIR / f"{stem}.mp4"
        print(f"  Normalising to {dur:.2f}s -> {dst_clip.name}")
        visuals.normalise(raw_clip, dst_clip, seconds=dur)
        section_clips.append(dst_clip)

    # 3. Concatenate video clips
    concat_list = BUILD_DIR / "clips_concat.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in section_clips]
    concat_list.write_text("\n".join(lines) + "\n", encoding="utf-8")

    video_only = BUILD_DIR / "video_only.mp4"
    print(f"\n>>> Concatenating {len(section_clips)} clips into {video_only.name}...")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(video_only)
    ], check=True)

    # 4. Master audio with EBU R128 limiter / LUFS normalisation
    master_wav = BUILD_DIR / "master.wav"
    master_lufs = BUILD_DIR / "master_lufs.wav"
    print(f"\n>>> Mastering audio to -14 LUFS standard...")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
        "-af", "loudnorm=I=-14:LRA=7:TP=-1.5",
        "-ar", "48000", "-ac", "2", str(master_lufs)
    ], check=True)

    # 5. Mux Video + Master Audio into intermediate final
    final_mp4 = OUT_DIR / "final.mp4"
    print(f"\n>>> Muxing video + audio -> {final_mp4}...")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(video_only),
        "-i", str(master_lufs),
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_mp4)
    ], check=True)

    # 6. AUTOMATICALLY ATTACH CINEMATIC END-CARD WATERMARK
    print(f"\n>>> Automatically attaching Prompt2Render cinematic outro watermark...")
    wm_result = watermark.apply_outro_watermark(final_mp4, proj=PROJ_DIR, force=True)
    print(f"  Watermark Outro Result: {wm_result}")

    # 7. Generate Subtitles & Chapters
    out_srt = OUT_DIR / "captions.srt"
    build_srt_from_align(PROJ_DIR, out_srt)

    chapters_file = OUT_DIR / "chapters.txt"
    sec_titles = [
        "Data, Information, and the Database Concept",
        "The Crisis of Traditional File Systems",
        "The DBMS Solution and Engine Anatomy",
        "The 3-Tier ANSI-SPARC Architecture",
        "Data Independence: The Ultimate Shield",
        "The Road Ahead: The DBMS Series Roadmap"
    ]
    chap_lines = []
    for i, stem in enumerate(stems):
        start_s = amap["sections"][stem]["start"]
        m = int(start_s // 60)
        s = int(start_s % 60)
        chap_lines.append(f"{m:02d}:{s:02d} - {sec_titles[i]}")
    # Add chapter for cinematic outro watermark
    tot_dur = amap["total"]
    m_wm = int(tot_dur // 60)
    s_wm = int(tot_dur % 60)
    chap_lines.append(f"{m_wm:02d}:{s_wm:02d} - Production Outro & Watermark (Ishfaq Nazir X Prompt2Render)")
    chapters_file.write_text("\n".join(chap_lines), encoding="utf-8")
    print(f"  Generated chapters -> {chapters_file.name}")

    # 8. Extract Thumbnail from 3-Tier Architecture section
    thumb_path = OUT_DIR / "thumbnail_master.png"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", "00:01:50",
        "-i", str(final_mp4),
        "-frames:v", "1",
        "-q:v", "2",
        str(thumb_path)
    ], check=True)
    print(f"  Extracted thumbnail -> {thumb_path.name}")

    # 9. Copy to Final Results
    FINAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    master_result = FINAL_RESULTS_DIR / "DBMS-Foundations-Architecture.mp4"
    shutil.copyfile(final_mp4, master_result)
    print(f"  Copied watermarked video to master gallery -> {master_result}")

    # 10. Verify final video
    v_dur = cfg.duration(final_mp4)
    file_mb = final_mp4.stat().st_size / (1024 * 1024)
    print("\n==========================================================")
    print(f"  SUCCESS! Final Watermarked DBMS Video produced:")
    print(f"  File:     {final_mp4}")
    print(f"  Duration: {v_dur:.2f}s ({v_dur/60:.2f} minutes)")
    print(f"  Size:     {file_mb:.2f} MB")
    print(f"  Watermarked: {watermark.is_watermarked(final_mp4)}")
    print("==========================================================")

    # 11. Write upload metadata packet
    upload_md = OUT_DIR / "upload.md"
    upload_content = f"""# YouTube Upload Packet: DBMS Foundations & 3-Tier Architecture (Episode 01)

## Title
Introduction to DBMS, Data & 3-Tier Architecture | Episode 01 | Complete DBMS Mastery Series

## Video Details
- **Duration:** {v_dur/60:.2f} minutes ({int(v_dur//60)}m {int(v_dur%60)}s)
- **Resolution:** 1080p Full HD (1920x1080 @ 30 FPS)
- **Audio:** Mastered English Narration (-14 LUFS YouTube standard)
- **Subtitles:** Included in `captions.srt`
- **Thumbnail:** High-res preview in `thumbnail_master.png`
- **Watermark & Attribution:** Embedded top-right badge + Cinematic Obsidian Outro (Ishfaq Nazir X Prompt2Render)

## Description
Welcome to Episode 01 of the Complete DBMS Mastery Series! 
In this video, we build the core conceptual foundations of database engineering:
- The transition from raw data to structured information
- Why traditional flat file systems catastrophically failed (Redundancy, Inconsistency, Lack of Concurrency & Recovery)
- Anatomy of a DBMS Engine: Query Processor, Storage Manager, Buffer Pool, and ACID Transaction Manager
- The ANSI-SPARC Three-Tier Architecture: Physical Level, Conceptual Level, and External Views
- Physical and Logical Data Independence: Decoupling hardware evolution from application code
- The DBMS Mastery Series Roadmap: What's coming in future episodes!

## Video Chapters / Timestamps
""" + "\n".join(chap_lines) + f"""

## Complete DBMS Series Roadmap
1. Episode 01: Introduction to DBMS, Data & 3-Tier Architecture (This Video)
2. Episode 02: Relational Data Model, ER Modeling & Relational Algebra
3. Episode 03: SQL Mastery — Deep-Dive DDL, DML, Joins & Query Execution
4. Episode 04: Database Normalization (1NF, 2NF, 3NF, BCNF & Lossless Decomposition)
5. Episode 05: Storage Engine Internals — Disk Pages, Buffer Pool & B+ Tree Indexing
6. Episode 06: Transactions & Concurrency Control (ACID, 2PL, MVCC & WAL Recovery)
7. Episode 07: Distributed Databases & NoSQL (CAP Theorem, PACELC & Sharding)

## Tags
DBMS, Database Management Systems, DBMS Architecture, 3 Tier Architecture, ANSI SPARC, Data vs Information, File System vs DBMS, Data Independence, Relational Database, ACID Properties, Computer Science, Software Engineering
"""
    upload_md.write_text(upload_content, encoding="utf-8")
    print(f"Upload packet written to {upload_md}")

if __name__ == "__main__":
    main()
