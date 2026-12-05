"""Assemble encoded clips into sections and produce the final MP4.

The finish stage is intentionally conservative:

1. preflight every clip before any concatenation;
2. require one compatible video encoder profile for stream-copy concatenation;
3. concatenate clips into independent section files;
4. verify each section's frame count against the audio timeline;
5. concatenate sections into one silent programme;
6. optionally burn captions in a separate encode;
7. mux the single mastered audio track, subtitles, and chapter metadata.

The audio is never concatenated per section. ``build/master.m4a`` is the single
programme audio clock, avoiding cumulative AAC priming gaps.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

from . import captions, cfg, encode, timeline, voice
from .project import Script


def _concat(
    files: list[str],
    dst: Path,
    cwd: Path,
) -> None:
    """Concatenate compatible MP4 files using stream copy.

    ``files`` are interpreted relative to ``cwd`` by ffmpeg's concat demuxer.
    The list is written beside the output and removed after a successful run.
    """
    if not files:
        raise ValueError(
            f"cannot concatenate an empty file list into {dst}"
        )

    cwd.mkdir(
        parents=True,
        exist_ok=True
    )
    dst.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    list_path = cwd / f".concat_{dst.stem}.txt"

    # Concat-demuxer paths need single-quote escaping. Keep the generated list
    # deterministic and safe for filenames containing spaces or apostrophes.
    def quote(path: str) -> str:
        return "'" + path.replace("'", "'\\''") + "'"

    list_path.write_text(
        "".join(
            f"file {quote(name)}\n"
            for name in files
        ),
        encoding="utf-8",
    )

    try:
        cfg.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(list_path.resolve()),
                "-c",
                "copy",
                str(dst.resolve()),
            ],
            cwd=str(cwd),
        )
    finally:
        list_path.unlink(
            missing_ok=True
        )

    if not dst.exists() or dst.stat().st_size <= 2048:
        raise RuntimeError(
            f"ffmpeg completed without producing a valid concat output: {dst}"
        )


def _preflight(
    proj: Path,
    rows: list[dict],
) -> None:
    """Verify clip freshness and stream-copy compatibility."""
    if not rows:
        sys.exit(
            "[prompt2render] timeline contains no clips — "
            "run `prompt2render plan`"
        )

    stale = [
        r["clip"]
        for r in rows
        if encode._needs_encode(proj, r)
    ]

    if stale:
        shown = ", ".join(
            stale[:5]
        )
        extra = (
            f" (+{len(stale) - 5} more)"
            if len(stale) > 5
            else ""
        )
        sys.exit(
            "[prompt2render] clip(s) missing or older than the still they "
            f"were rendered from: {shown}{extra} — run "
            "`prompt2render encode --all`"
        )

    # video_params() is intentionally used rather than merely comparing codec
    # names. Stream-copy concatenation requires compatible codec/extradata
    # parameters, not just "all are H.264".
    all_params = cfg.parallel(
        lambda row: cfg.video_params(
            proj / row["clip"]
        ),
        rows,
        cfg.probe_jobs(),
        "preflight",
    )

    if len(all_params) != len(rows):
        raise RuntimeError(
            "preflight returned a different number of probe results "
            f"({len(all_params)}) than clips ({len(rows)})"
        )

    ref = all_params[0]
    ref_row = rows[0]

    for row, params in zip(
        rows[1:],
        all_params[1:],
    ):
        if params != ref:
            keys = set(ref) | set(params)
            diff = {
                key: (
                    ref.get(key),
                    params.get(key),
                )
                for key in sorted(keys)
                if ref.get(key) != params.get(key)
            }

            sys.exit(
                f"[prompt2render] {row['clip']} was encoded differently "
                f"from {ref_row['clip']} and cannot be stream-copy "
                "concatenated:\n"
                f"      {diff}\n"
                "      delete build/clips and re-run "
                "`prompt2render encode --all` "
                "(a --preview pass cannot be mixed with a final one)"
            )

    cfg.say(
        f"preflight: {len(rows)} clips share one encoder profile "
        f"({ref.get('codec_name', '?')} "
        f"{ref.get('profile', '?')} "
        f"{ref.get('pix_fmt', '?')})"
    )


def _chapters(
    proj: Path,
    script: Script,
    dst: Path,
) -> Path:
    """Write FFmetadata chapters using the master-audio clock."""
    amap = voice.audio_map(
        proj
    )

    lines = [
        ";FFMETADATA1",
        f"title={script.title}",
        "",
    ]

    for section in script.sections:
        try:
            info = amap["sections"][section.stem]
            start = float(info["start"])
            duration = float(info["dur"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError(
                f"audio map has no valid timing for section "
                f"{section.stem}"
            ) from exc

        if start < 0 or duration < 0:
            raise RuntimeError(
                f"invalid chapter timing for section "
                f"{section.stem}: start={start}, dur={duration}"
            )

        # FFmetadata chapter timestamps use the declared TIMEBASE. Rounding
        # here is intentional: chapter positions are integer milliseconds.
        start_ms = max(
            0,
            round(start * 1000)
        )
        end_ms = max(
            start_ms,
            round((start + duration) * 1000)
        )

        # FFmetadata treats '=' specially in values only in some contexts;
        # escaping backslash/newline/semicolon keeps titles robust.
        title = (
            str(section.title)
            .replace("\\", "\\\\")
            .replace("\n", "\\n")
            .replace(";", "\\;")
            .replace("=", "\\=")
        )

        lines.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={start_ms}",
                f"END={end_ms}",
                f"title={title}",
                "",
            ]
        )

    dst.parent.mkdir(
        parents=True,
        exist_ok=True
    )
    dst.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )
    return dst


def _thumbnail(
    proj: Path,
    rows: list[dict],
    dst: Path,
) -> None:
    """Use the longest-lived state/section still as the thumbnail."""
    if not rows:
        return

    states = [
        row
        for row in rows
        if row.get("kind") in (
            "state",
            "section",
        )
    ] or rows

    best = max(
        states,
        key=lambda row: int(row.get("frames", 0)),
    )

    src = proj / best["png"]

    if not src.exists():
        cfg.warn(
            f"thumbnail source is missing: {src}"
        )
        return

    dst.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Copy the original PNG rather than extracting a compressed frame from
    # H.264. This preserves the quality of the scene renderer's output.
    shutil.copyfile(
        src,
        dst,
    )

    cfg.say(
        f"thumbnail from {best.get('name', best.get('png', 'still'))} "
        f"({best.get('seconds', '?')}s on screen)"
    )


def _thumbnail_from_video(
    video_path: Path,
    dst: Path,
) -> None:
    """Extract a representative hero frame from the video as thumbnail source."""
    if not video_path.exists():
        return
    try:
        dur = cfg.duration(video_path)
        seek_s = min(max(2.0, dur * 0.25), max(0.5, dur - 1.0))
        dst.parent.mkdir(parents=True, exist_ok=True)
        temporary = dst.with_name(dst.stem + ".tmp.png")
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-ss", f"{seek_s:.3f}",
            "-i", str(video_path),
            "-vframes", "1",
            "-q:v", "2",
            str(temporary),
        ]
        cfg.run(cmd)
        if temporary.exists() and temporary.stat().st_size > 1024:
            temporary.replace(dst)
            cfg.say(f"thumbnail extracted from video at {seek_s:.1f}s -> {dst.name}")
        else:
            temporary.unlink(missing_ok=True)
    except Exception as exc:
        cfg.warn(f"thumbnail extraction failed: {exc}")


def _section_rows(
    script: Script,
    rows: list[dict],
) -> dict[str, list[dict]]:
    """Group timeline clips by section while preserving plan order."""
    known = {
        section.stem
        for section in script.sections
    }

    grouped = {
        section.stem: []
        for section in script.sections
    }

    for row in rows:
        section = row.get("section")

        if section not in known:
            raise SystemExit(
                f"[prompt2render] timeline clip "
                f"{row.get('name', row.get('clip', '?'))} references "
                f"unknown section {section!r}"
            )

        grouped[section].append(row)

    return grouped


def _check_master_audio(
    proj: Path,
    path: Path,
) -> None:
    """Validate the required programme audio before video assembly."""
    if not path.exists():
        sys.exit(
            "[prompt2render] no build/master.m4a — "
            "run `prompt2render voice`"
        )

    if path.stat().st_size <= 2048:
        sys.exit(
            f"[prompt2render] master audio is empty/truncated: {path} — "
            "run `prompt2render voice`"
        )


def _mux_final(
    video: Path,
    master: Path,
    srt: Path,
    metadata: Path,
    final: Path,
) -> None:
    """Mux the silent picture, master audio, captions and chapters."""
    final.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporary = final.with_name(
        final.stem + ".part.mp4"
    )
    temporary.unlink(
        missing_ok=True
    )

    foley = master.with_name("foley.wav")
    has_foley = foley.exists() and foley.stat().st_size > 44

    # Detect optional background music track (in build/ or project root)
    proj_dir = master.parent.parent
    bgm_candidates = [
        master.with_name("bgm.wav"),
        master.with_name("bgm.mp3"),
        proj_dir / "bgm.wav",
        proj_dir / "bgm.mp3",
    ]
    bgm_file = next((b for b in bgm_candidates if b.exists() and b.stat().st_size > 1024), None)
    has_bgm = bgm_file is not None

    cmd = [
        "ffmpeg",
        "-y",
        "-v",
        "error",
        "-i", str(video),
        "-i", str(master),
        "-i", str(srt),
        "-i", str(metadata),
    ]

    extra_idx = 4
    if has_foley:
        cmd.extend(["-i", str(foley)])
        foley_idx = extra_idx
        extra_idx += 1
    else:
        foley_idx = -1

    if has_bgm:
        cmd.extend(["-stream_loop", "-1", "-i", str(bgm_file)])
        bgm_idx = extra_idx
        extra_idx += 1
    else:
        bgm_idx = -1

    if has_foley and has_bgm:
        fc = (
            f"[{bgm_idx}:a]volume=0.18[bgm_base]; "
            f"[bgm_base][1:a]sidechaincompress=threshold=0.08:ratio=6:attack=100:release=600[bgm_ducked]; "
            f"[1:a][bgm_ducked][{foley_idx}:a]amix=inputs=3:duration=first:weights=1.0 0.85 0.25:normalize=0[aout]"
        )
        cmd.extend([
            "-filter_complex", fc,
            "-map", "0:v:0",
            "-map", "[aout]",
            "-map", "2:s:0",
            "-map_metadata", "3",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", cfg.AAC_BITRATE,
            "-c:s", "mov_text",
        ])
    elif has_bgm:
        fc = (
            f"[{bgm_idx}:a]volume=0.18[bgm_base]; "
            f"[bgm_base][1:a]sidechaincompress=threshold=0.08:ratio=6:attack=100:release=600[bgm_ducked]; "
            f"[1:a][bgm_ducked]amix=inputs=2:duration=first:weights=1.0 0.85:normalize=0[aout]"
        )
        cmd.extend([
            "-filter_complex", fc,
            "-map", "0:v:0",
            "-map", "[aout]",
            "-map", "2:s:0",
            "-map_metadata", "3",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", cfg.AAC_BITRATE,
            "-c:s", "mov_text",
        ])
    elif has_foley:
        cmd.extend([
            "-filter_complex", f"[1:a][{foley_idx}:a]amix=inputs=2:duration=first:weights=1.0 0.12:normalize=0,alimiter=limit=-1.5dB:level=disabled[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-map", "2:s:0",
            "-map_metadata", "3",
            "-c:v", "copy",
            "-c:a", "aac",
            "-b:a", cfg.AAC_BITRATE,
            "-c:s", "mov_text",
        ])
    else:
        cmd.extend([
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-map", "2:s:0",
            "-map_metadata", "3",
            "-c:v", "copy",
            "-c:a", "copy",
            "-c:s", "mov_text",
        ])
    cmd.extend([
        "-metadata:s:s:0",
        "language=eng",
        "-movflags", "+faststart",
        str(temporary),
    ])

    try:
        cfg.run(cmd)

        if not temporary.exists() or temporary.stat().st_size <= 2048:
            raise RuntimeError(
                f"ffmpeg produced an invalid final output: {temporary}"
            )

        try:
            temporary.replace(final)
        except OSError:
            shutil.copyfile(
                temporary,
                final,
            )
            temporary.unlink(
                missing_ok=True
            )

    except BaseException:
        temporary.unlink(
            missing_ok=True
        )
        raise


def _export_to_library(proj: Path, script: Script, final: Path) -> None:
    """Copy `out/final.mp4` into `Final Results/` when `proj` is a workspace project."""
    try:
        real_projects = (cfg.ROOT / "projects").resolve()
        if proj.resolve().parent != real_projects:
            return
        from .web import library
        title = str(script.meta.get("title") or "").strip() or None
        exported = library.export_project_video(proj, final, title=title)
        if exported:
            cfg.say(f"library: exported to Final Results/{exported['filename']}")
    except Exception:
        pass


def finish(
    proj: Path,
    script: Script,
    burn: bool = False,
    style: str = "srt",
) -> Path:
    """Build and return ``out/final.mp4``."""
    cfg.need(
        "ffmpeg",
        "ffprobe",
    )

    plan = timeline.load(
        proj
    )

    rows = plan.get(
        "clips",
        []
    )

    if not isinstance(rows, list):
        raise RuntimeError(
            "timeline plan has an invalid 'clips' field"
        )

    build = proj / "build"
    out = proj / "out"

    out.mkdir(
        parents=True,
        exist_ok=True
    )
    (proj / "sections").mkdir(
        parents=True,
        exist_ok=True
    )

    _preflight(
        proj,
        rows,
    )

    amap = voice.audio_map(
        proj
    )

    master = build / "master.m4a"
    _check_master_audio(
        proj,
        master,
    )

    # 1. clips -> one silent MP4 per section.
    #
    # Every section is a stream-copy concatenation of its own clips. This
    # preserves the existing sections/<stem>.mp4 contract and keeps legacy
    # import/assemble paths compatible.
    by_section = _section_rows(
        script,
        rows,
    )

    for section in script.sections:
        if not by_section[section.stem]:
            sys.exit(
                f"[prompt2render] no clips planned for section "
                f"{section.stem}"
            )

    def join(section) -> int:
        destination = (
            proj
            / "sections"
            / f"{section.stem}.mp4"
        )

        # The concat list lives in build/clips, so these names are relative to
        # that directory. Use only basenames here; timeline paths are already
        # validated by preflight.
        filenames = [
            Path(row["clip"]).name
            for row in by_section[section.stem]
        ]

        _concat(
            filenames,
            destination,
            build / "clips",
        )

        return cfg.frame_count(
            destination
        )

    counts = cfg.parallel(
        join,
        list(script.sections),
        cfg.env_int(
            "P2R_CONCAT_JOBS",
            4,
        ),
        "concat",
    )

    if len(counts) != len(
        script.sections
    ):
        raise RuntimeError(
            "section concat returned an unexpected number of results"
        )

    for section, got in zip(
        script.sections,
        counts,
    ):
        try:
            target_duration = float(
                amap["sections"][section.stem]["dur"]
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError(
                f"audio map has no valid duration for "
                f"section {section.stem}"
            ) from exc

        want = round(
            target_duration * cfg.FPS
        )

        if got != want:
            sys.exit(
                f"[prompt2render] section {section.stem} is "
                f"{got} frames but its audio is {want} — "
                "the plan and the encode disagree; re-run "
                "`prompt2render plan` then "
                "`prompt2render encode --all`"
            )

        cfg.say(
            f"section {section.stem}: "
            f"{len(by_section[section.stem])} clips "
            f"-> {got} frames"
        )

    # 2. sections -> full silent picture.
    section_files = [
        str(
            Path("..")
            / ".."
            / "sections"
            / f"{section.stem}.mp4"
        )
        for section in script.sections
    ]

    video = build / "video.mp4"

    _concat(
        section_files,
        video,
        build / "clips",
    )

    # 3. Captions and chapter metadata.
    srt = captions.write_srt(
        proj,
        script,
        out / "captions.srt",
    )

    metadata = _chapters(
        proj,
        script,
        build / "chapters.txt",
    )

    if not srt.exists() or srt.stat().st_size == 0:
        cfg.warn(
            "caption file is empty; final video will contain an empty "
            "subtitle stream"
        )

    final_video = video

    # Optional caption burn-in is intentionally a separate encode. Once
    # captions are burned, the resulting video is no longer the original
    # stream-copy video profile, but no later concatenation occurs.
    if burn:
        normalized_style = style.lower().strip()

        if normalized_style not in {
            "srt",
            "ass",
        }:
            raise ValueError(
                f"unsupported caption style {style!r}; "
                "expected 'srt' or 'ass'"
            )

        subtitle = (
            captions.write_ass(
                proj,
                script,
                out / "captions.ass",
            )
            if normalized_style == "ass"
            else srt
        )

        if normalized_style == "ass":
            vf = (
                f"ass={cfg.filter_path(subtitle)}"
            )
        else:
            vf = (
                f"subtitles={cfg.filter_path(subtitle)}:"
                f"original_size={cfg.WIDTH}x{cfg.HEIGHT}:"
                "force_style='"
                f"FontName={cfg.CAPTION_FONT},"
                "FontSize=22,"
                "Bold=1,"
                "PrimaryColour=&HFFFFFF&,"
                "OutlineColour=&H00000000&,"
                "BorderStyle=1,"
                "Outline=2,"
                "Shadow=1,"
                "MarginV=32'"
            )

        burned = build / "video_burned.mp4"
        burned.unlink(
            missing_ok=True
        )

        cfg.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i", str(video),
                "-vf", vf,
                *cfg.pick_vopts(),
                str(burned),
            ]
        )

        if not burned.exists() or burned.stat().st_size <= 2048:
            raise RuntimeError(
                f"caption burn-in produced an invalid video: {burned}"
            )

        final_video = burned

    # 4. Mux once. Audio is the single programme-level master, and is copied
    # without another encode. Subtitles remain selectable unless burn=True.
    _mux_final(
        final_video,
        master,
        srt,
        metadata,
        out / "final.mp4",
    )

    final = out / "final.mp4"

    _thumbnail(
        proj,
        rows,
        out / "thumb_source.png",
    )

    from . import watermark
    watermark.apply_outro_watermark(final, proj=proj)

    total = cfg.duration(
        final
    )

    cfg.say(
        f"final: {final}  "
        f"({total / 60:.2f} min)"
    )

    _export_to_library(proj, script, final)

    return final


def finish_manim(
    proj: Path,
    script: Script,
    section_clips: dict[str, Path],
    burn: bool = False,
    style: str = "srt",
) -> Path:
    """Build and return ``out/final.mp4`` from Manim's own per-section clips.

    Tier 2 Phase 8-9 (docs/ARCHITECTURE_AUDIT.md SS17, F12: "--manim disables
    the production tail... not shippable"). Unlike ``finish()``, this does
    not depend on ``timeline.load()``'s per-frame clip plan at all -- Manim
    already renders one complete video per section, so there is no per-frame
    Ken-Burns concatenation stage to run first (that stage, and the
    ``stills.manifest()`` it reads, is exactly the piece that made the
    production tail stills-only). Reuses the same renderer-agnostic building
    blocks ``finish()`` itself already uses for its own final assembly --
    ``_concat``, ``_check_master_audio``, ``captions.write_srt``,
    ``_chapters``, and ``_mux_final`` -- confirmed by reading them directly:
    none touch ``stills.*`` or the per-frame clip plan.

    Deliberately smaller in scope than ``finish()``: no thumbnail extraction
    (``_thumbnail`` needs the stills-specific per-frame ``rows``, which
    doesn't exist here) -- a known, non-blocking gap, not an oversight.
    """

    cfg.need(
        "ffmpeg",
        "ffprobe",
    )

    out = proj / "out"
    build = proj / "build"
    out.mkdir(
        parents=True,
        exist_ok=True,
    )

    for section in script.sections:
        clip = section_clips.get(section.stem)

        if clip is None or not clip.exists():
            sys.exit(
                f"[prompt2render] no rendered clip for section "
                f"{section.stem} -- run the Manim renderer first"
            )

    master = build / "master.m4a"
    _check_master_audio(
        proj,
        master,
    )

    # Manim clips live under scattered per-section directories
    # (build/manim/videos/scene_<stem>/...); _concat's ffmpeg concat demuxer
    # needs every input in one directory, so stage flat copies first -- the
    # same "one flat directory of clips" shape build/clips/ already has for
    # the stills pipeline.
    stage = build / "manim_finish"
    stage.mkdir(
        parents=True,
        exist_ok=True,
    )

    amap = voice.audio_map(proj)
    filenames: list[str] = []

    for section in script.sections:
        destination = stage / f"{section.stem}.mp4"
        src_clip = section_clips[section.stem]
        sec_info = amap.get("sections", {}).get(section.stem, {})
        target_dur = float(sec_info.get("dur", 0.0))
        clip_dur = cfg.duration(src_clip)

        target_frames = round(target_dur * cfg.FPS) if target_dur > 0 else 0
        filters = [
            f"scale={cfg.WIDTH}:{cfg.HEIGHT}:force_original_aspect_ratio=decrease,pad={cfg.WIDTH}:{cfg.HEIGHT}:(ow-iw)/2:(oh-ih)/2",
            f"fps={cfg.FPS}",
        ]
        if target_dur > 0 and clip_dur < target_dur - 0.01:
            pad = target_dur - clip_dur + 0.2
            filters.append(f"tpad=stop_mode=clone:stop_duration={pad:.3f}")

        filters.append("setpts=PTS-STARTPTS")

        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(src_clip),
            "-vf", ",".join(filters),
            "-an",
            *cfg.pick_vopts(),
        ]
        if target_frames > 0:
            cmd.extend(["-frames:v", str(target_frames)])
        cmd.append(str(destination))
        cfg.say(f"conforming manim clip section {section.stem} ({clip_dur:.2f}s -> {target_dur or clip_dur:.2f}s, {cfg.FPS}fps)")
        cfg.run(cmd)
        filenames.append(destination.name)

        sec_out = proj / "sections" / f"{section.stem}.mp4"
        sec_out.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copyfile(destination, sec_out)
        except Exception:
            pass

    video = build / "video.mp4"
    _concat(
        filenames,
        video,
        stage,
    )

    srt = captions.write_srt(
        proj,
        script,
        out / "captions.srt",
    )

    metadata = _chapters(
        proj,
        script,
        build / "chapters.txt",
    )

    if not srt.exists() or srt.stat().st_size == 0:
        cfg.warn(
            "caption file is empty; final video will contain an empty "
            "subtitle stream"
        )

    final_video = video

    if burn:
        normalized_style = style.lower().strip()

        if normalized_style not in {
            "srt",
            "ass",
        }:
            raise ValueError(
                f"unsupported caption style {style!r}; "
                "expected 'srt' or 'ass'"
            )

        subtitle = (
            captions.write_ass(
                proj,
                script,
                out / "captions.ass",
            )
            if normalized_style == "ass"
            else srt
        )

        if normalized_style == "ass":
            vf = (
                f"ass={cfg.filter_path(subtitle)}"
            )
        else:
            vf = (
                f"subtitles={cfg.filter_path(subtitle)}:"
                f"original_size={cfg.WIDTH}x{cfg.HEIGHT}:"
                "force_style='"
                f"FontName={cfg.CAPTION_FONT},"
                "FontSize=22,"
                "Bold=1,"
                "PrimaryColour=&HFFFFFF&,"
                "OutlineColour=&H00000000&,"
                "BorderStyle=1,"
                "Outline=2,"
                "Shadow=1,"
                "MarginV=32'"
            )

        burned = build / "video_burned.mp4"
        burned.unlink(
            missing_ok=True
        )

        cfg.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i", str(video),
                "-vf", vf,
                *cfg.pick_vopts(),
                str(burned),
            ]
        )

        if not burned.exists() or burned.stat().st_size <= 2048:
            raise RuntimeError(
                f"caption burn-in produced an invalid video: {burned}"
            )

        final_video = burned

    # Ensure video and audio lengths match sample-accurately to pass the QC a/v length gate
    try:
        vdur = cfg.duration(final_video)
        adur = cfg.duration(master)
        if adur > vdur + 0.05:
            pad = adur - vdur
            padded = build / "video_padded.mp4"
            cfg.run([
                "ffmpeg", "-y", "-v", "error",
                "-i", str(final_video),
                "-vf", f"tpad=stop_mode=clone:stop_duration={pad:.3f}",
                *cfg.pick_vopts(),
                str(padded)
            ])
            if padded.exists() and padded.stat().st_size > 0:
                final_video = padded
    except Exception:
        pass

    _mux_final(
        final_video,
        master,
        srt,
        metadata,
        out / "final.mp4",
    )

    final = out / "final.mp4"

    _thumbnail_from_video(
        final,
        out / "thumb_source.png",
    )

    from . import watermark
    watermark.apply_outro_watermark(final, proj=proj)

    total = cfg.duration(
        final
    )

    cfg.say(
        f"final (manim): {final}  "
        f"({total / 60:.2f} min)"
    )

    _export_to_library(proj, script, final)

    return final


__all__ = [
    "finish",
    "finish_manim",
]