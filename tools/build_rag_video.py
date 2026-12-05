"""Batch renderer and assembler for Retrieval-Augmented Generation (RAG) Full Explainer Video.

Renders scenes 01 to 06 with Manim CE in 1080p HD, normalises each clip to match narration audio,
concatenates them, masters audio to -14 LUFS, muxes final.mp4, generates captions.srt,
chapters.txt, thumbnail, upload packet, automatically embeds the cinematic outro watermark,
copies to Final Results, and registers in Final Results/library.json.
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

from prompt2render import cfg, visuals, watermark

PROJECT_SLUG = "rag-retrieval-augmented-generation"
PROJ_DIR = ROOT / "projects" / PROJECT_SLUG
SCENES_DIR = PROJ_DIR / "scenes"
SECTIONS_DIR = PROJ_DIR / "sections"
BUILD_DIR = PROJ_DIR / "build"
OUT_DIR = PROJ_DIR / "out"
FINAL_RESULTS_DIR = ROOT / "Final Results"
RESULT_FILENAME = "RAG-Retrieval-Augmented-Generation-Explained.mp4"
DISPLAY_TITLE = "Retrieval-Augmented Generation (RAG): Complete Architecture & Math Explained"


def render_scene(stem: str, force: bool = False) -> Path:
    scene_class = f"Scene{stem}"
    py_file = SCENES_DIR / f"scene_{stem}.py"
    work = BUILD_DIR / "manim"
    work.mkdir(parents=True, exist_ok=True)

    target_clip = work / "videos" / f"scene_{stem}" / "1080p30" / f"{scene_class}.mp4"
    if not force and target_clip.exists() and target_clip.stat().st_mtime >= py_file.stat().st_mtime:
        print(f"  [Cache hit] {scene_class} is up-to-date -> {target_clip.name}")
        return target_clip

    print(f"\n>>> Rendering {scene_class} (1080p HD) from {py_file.name}...")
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


def build_srt_from_align(proj_dir: Path, out_srt: Path) -> None:
    align_dir = proj_dir / "build" / "align"
    srt_lines = []
    card_idx = 1

    def fmt_time(sec: float) -> str:
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        ms = int(round((sec - int(sec)) * 1000))
        if ms == 1000:
            s += 1
            ms = 0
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


def register_library_entry() -> None:
    lib_path = FINAL_RESULTS_DIR / "library.json"
    if lib_path.exists():
        data = json.loads(lib_path.read_text(encoding="utf-8"))
    else:
        data = {}
    data[RESULT_FILENAME] = {"title": DISPLAY_TITLE}
    lib_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"  Registered display title in {lib_path}")


def main() -> None:
    force = "--force" in sys.argv
    print("==================================================================")
    print(" RAG Explainer Video: Batch Render & 1080p Production Assembly")
    print("==================================================================")

    amap_file = BUILD_DIR / "audio_map.json"
    if not amap_file.exists():
        sys.exit(f"Missing {amap_file} - run voice and align first")
    amap = json.loads(amap_file.read_text(encoding="utf-8"))

    stems = ["01", "02", "03", "04", "05", "06"]
    section_clips = []
    SECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Render and normalise each scene
    for stem in stems:
        dur = float(amap["sections"][stem]["dur"])
        raw_clip = render_scene(stem, force=force)
        dst_clip = SECTIONS_DIR / f"{stem}.mp4"
        print(f"  Normalising {stem}.mp4 to {dur:.2f}s -> {dst_clip.name}")
        visuals.normalise(raw_clip, dst_clip, seconds=dur)
        section_clips.append(dst_clip)

    # 2. Concatenate video clips
    concat_list = BUILD_DIR / "clips_concat.txt"
    lines = [f"file '{p.resolve().as_posix()}'" for p in section_clips]
    concat_list.write_text("\n".join(lines) + "\n", encoding="utf-8")

    video_only = BUILD_DIR / "video_only.mp4"
    print(f"\n>>> Concatenating {len(section_clips)} clips into {video_only.name}...")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_list), "-c", "copy", str(video_only)
    ], check=True)

    # 3. Master audio with EBU R128 limiter / LUFS normalisation
    master_wav = BUILD_DIR / "master.wav"
    master_lufs = BUILD_DIR / "master_lufs.wav"
    print("\n>>> Mastering audio to -14 LUFS standard...")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
        "-af", "loudnorm=I=-14:LRA=7:TP=-1.5",
        "-ar", "48000", "-ac", "2", str(master_lufs)
    ], check=True)

    # 4. Mux Video + Master Audio into final.mp4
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

    # 5. Automatically attach Prompt2Render cinematic outro watermark
    print("\n>>> Automatically attaching Prompt2Render cinematic outro watermark...")
    wm_result = watermark.apply_outro_watermark(final_mp4, proj=PROJ_DIR, force=True)
    print(f"  Watermark Outro Result: {wm_result}")

    # 6. Generate Subtitles & Chapters
    out_srt = OUT_DIR / "captions.srt"
    build_srt_from_align(PROJ_DIR, out_srt)

    chapters_file = OUT_DIR / "chapters.txt"
    sec_titles = [
        "The Knowledge Cutoff & Hallucination Crisis",
        "What Is RAG? Decoupling Reasoning from Memory",
        "The Offline Indexing Pipeline: Chunking & Embeddings",
        "Semantic Retrieval, Cosine Similarity & Hybrid Search",
        "Context Augmentation & Grounded Generation",
        "Production RAG: Evaluation, Pitfalls & Agentic RAG",
    ]
    chap_lines = []
    for i, stem in enumerate(stems):
        start_s = amap["sections"][stem]["start"]
        m = int(start_s // 60)
        s = int(start_s % 60)
        chap_lines.append(f"{m:02d}:{s:02d} - {sec_titles[i]}")
    tot_dur = amap["total"]
    m_wm = int(tot_dur // 60)
    s_wm = int(tot_dur % 60)
    chap_lines.append(f"{m_wm:02d}:{s_wm:02d} - Production Outro & Watermark (Ishfaq Nazir X Prompt2Render)")
    chapters_file.write_text("\n".join(chap_lines), encoding="utf-8")
    print(f"  Generated chapters -> {chapters_file.name}")

    # 7. Extract Thumbnail from 3D Semantic Retrieval section
    sec4_mid = amap["sections"]["04"]["start"] + amap["sections"]["04"]["dur"] * 0.45
    thumb_path = OUT_DIR / "thumbnail_master.png"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-ss", f"{sec4_mid:.2f}",
        "-i", str(final_mp4),
        "-frames:v", "1",
        "-q:v", "2",
        str(thumb_path)
    ], check=True)
    print(f"  Extracted thumbnail -> {thumb_path.name}")

    # 8. Copy to Final Results & update library.json
    FINAL_RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    master_result = FINAL_RESULTS_DIR / RESULT_FILENAME
    shutil.copyfile(final_mp4, master_result)
    print(f"  Copied watermarked video to master gallery -> {master_result}")
    register_library_entry()

    # 9. Verify final video
    v_dur = cfg.duration(final_mp4)
    file_mb = final_mp4.stat().st_size / (1024 * 1024)
    print("\n==================================================================")
    print("  SUCCESS! Final Watermarked RAG Video produced:")
    print(f"  File:        {final_mp4}")
    print(f"  Gallery:     {master_result}")
    print(f"  Duration:    {v_dur:.2f}s ({v_dur/60:.2f} minutes)")
    print(f"  Size:        {file_mb:.2f} MB")
    print(f"  Watermarked: {watermark.is_watermarked(final_mp4)}")
    print("==================================================================")

    # 10. Write upload metadata packet
    upload_md = OUT_DIR / "upload.md"
    upload_content = f"""# YouTube Upload Packet: Retrieval-Augmented Generation (RAG)

## Title
{DISPLAY_TITLE}

## Video Details
- **Duration:** {v_dur/60:.2f} minutes ({int(v_dur//60)}m {int(v_dur%60)}s)
- **Resolution:** 1080p Full HD (1920x1080 @ 30 FPS)
- **Visuals:** 2D Architectural Diagrams, LaTeX Similarity Math & 3D Embedding Space (Manim CE + ThreeDScene)
- **Audio:** Mastered English Narration (-14 LUFS YouTube standard, Kokoro am_eric)
- **Subtitles:** Included in `captions.srt`
- **Thumbnail:** High-res preview in `thumbnail_master.png`
- **Watermark & Attribution:** Cinematic Obsidian Outro (Ishfaq Nazir X Prompt2Render)

## Description
A complete, end-to-end architectural and mathematical walkthrough of Retrieval-Augmented Generation (RAG).

Topics covered:
- Why standalone LLMs suffer from frozen knowledge cutoffs and confident hallucinations
- Decoupling parametric reasoning (LLM) from non-parametric memory (External Vector Store)
- Offline ingestion: document parsing, sliding-window chunking with overlap, embedding transformers, and HNSW vector indexing
- Runtime semantic retrieval: Cosine Similarity math, Hybrid Search (Dense + BM25), Reciprocal Rank Fusion, and Cross-Encoder Reranking
- Context augmentation: prompt assembly with system guardrails, Top-K chunks, and citation-grounded generation
- Production engineering: failure modes (lost-in-the-middle, stale indices), the RAG Triad evaluation framework, GraphRAG, and Agentic RAG

## Video Chapters / Timestamps
""" + "\n".join(chap_lines) + """

## Tags
RAG, Retrieval Augmented Generation, LLM, Vector Database, Embeddings, Cosine Similarity, Hybrid Search, BM25, Reciprocal Rank Fusion, Reranking, HNSW, Agentic RAG, GraphRAG, AI Engineering, Machine Learning
"""
    upload_md.write_text(upload_content, encoding="utf-8")
    print(f"  Upload packet written to {upload_md}")


if __name__ == "__main__":
    main()
