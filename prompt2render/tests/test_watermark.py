"""Tests for the cached cinematic 'Ishfaq Nazir X Prompt2Render' watermark outro and harness plugin."""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

from prompt2render import cfg, watermark
from prompt2render.harness.context import SceneContext
from prompt2render.harness.loader import build_plugins, load_config
from prompt2render.harness.plugins import REGISTRY
from prompt2render.harness.plugins.renderer_watermark import RendererWatermarkPlugin


def test_renderer_watermark_in_registry_and_dag():
    assert "renderer_watermark" in REGISTRY
    assert REGISTRY["renderer_watermark"] is RendererWatermarkPlugin

    # 1. Default SceneKit stills DAG order
    stills_plugins = build_plugins(load_config())
    names = [p.name for p in stills_plugins]
    assert "renderer_watermark" in names
    assert names.index("renderer_finish") < names.index("renderer_watermark")
    assert names.index("renderer_watermark") < names.index("verifier_final_qc")
    assert names.index("renderer_watermark") < names.index("generator_publish")

    # 2. Manim DAG order
    manim_cfg = load_config()
    manim_cfg["generator_code"] = {"enabled": False}
    manim_cfg["generator_manim"] = {"enabled": True}
    manim_cfg["renderer_stills"] = {"enabled": False}
    manim_cfg["renderer_manim"] = {"enabled": True}
    manim_cfg["renderer_finish"] = {"enabled": False}
    manim_cfg["renderer_manim_finish"] = {"enabled": True}
    manim_cfg["verifier_final_qc"] = {"enabled": False}
    manim_cfg["verifier_manim_final_qc"] = {"enabled": True}
    manim_cfg["generator_timeline"] = {"enabled": False}
    manim_cfg["renderer_encode"] = {"enabled": False}

    manim_plugins = build_plugins(config=manim_cfg)
    manim_names = [p.name for p in manim_plugins]
    assert "renderer_watermark" in manim_names
    assert manim_names.index("renderer_manim_finish") < manim_names.index("renderer_watermark")
    assert manim_names.index("renderer_watermark") < manim_names.index("verifier_manim_final_qc")


def test_render_outro_frame_landscape_and_vertical():
    frame_16_9 = watermark.render_outro_frame(1920, 1080, 0.75)
    assert frame_16_9.shape == (1080, 1920, 3)
    assert frame_16_9.dtype == np.uint8

    # Ensure deep obsidian-black outer corners and illuminated central stage
    corner_luma = float(frame_16_9[:40, :40].mean())
    center_luma = float(frame_16_9[350:730, 500:1420].mean())
    assert corner_luma < 12.0
    assert center_luma > corner_luma + 8.0

    # Ensure enough pixels exceed FFmpeg blackdetect threshold (luma > 13)
    luma_16_9 = (
        0.299 * frame_16_9[:, :, 0]
        + 0.587 * frame_16_9[:, :, 1]
        + 0.114 * frame_16_9[:, :, 2]
    )
    assert float((luma_16_9 > 13.0).mean()) > 0.05

    frame_9_16 = watermark.render_outro_frame(1080, 1920, 0.75)
    assert frame_9_16.shape == (1920, 1080, 3)
    assert frame_9_16.dtype == np.uint8
    luma_9_16 = (
        0.299 * frame_9_16[:, :, 0]
        + 0.587 * frame_9_16[:, :, 1]
        + 0.114 * frame_9_16[:, :, 2]
    )
    assert float((luma_9_16 > 13.0).mean()) > 0.05


def test_persistent_cache_and_idempotent_attachment(tmp_path: Path):
    cache_dir = tmp_path / "wm_cache"

    # 1. First call builds and caches the outro clip
    first = watermark.ensure_cached_outro(
        width=640,
        height=360,
        fps=30,
        duration_s=1.2,
        cache_dir=cache_dir,
    )
    assert first["cache_hit"] is False
    assert Path(first["video_mp4"]).is_file()
    assert Path(first["audio_wav"]).is_file()
    assert Path(first["muxed_mp4"]).is_file()
    assert Path(first["preview_png"]).is_file()

    first_mtime = Path(first["video_mp4"]).stat().st_mtime_ns

    # 2. Second call hits the persistent disk cache without re-rendering
    second = watermark.ensure_cached_outro(
        width=640,
        height=360,
        fps=30,
        duration_s=1.2,
        cache_dir=cache_dir,
    )
    assert second["cache_hit"] is True
    assert Path(second["video_mp4"]).stat().st_mtime_ns == first_mtime

    # 3. Create a 1.5s sample video with audio and attach the cached watermark
    proj = tmp_path / "proj"
    (proj / "out").mkdir(parents=True)
    (proj / "build").mkdir(parents=True)
    sample_mp4 = proj / "out" / "final.mp4"

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-f",
            "lavfi",
            "-i",
            "color=c=#0B0F19:s=640x360:r=30:d=1.5",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=220:sample_rate=48000:duration=1.5",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-ac",
            "1",
            "-ar",
            "48000",
            str(sample_mp4),
        ],
        check=True,
    )

    orig_dur = cfg.duration(sample_mp4)
    assert 1.35 <= orig_dur <= 1.65

    res1 = watermark.apply_outro_watermark(
        sample_mp4,
        proj=proj,
        duration_s=1.2,
        cache_dir=cache_dir,
    )
    assert res1["applied"] is True
    assert res1["cache_hit"] is True
    assert watermark.is_watermarked(sample_mp4, proj=proj) is True

    new_dur = cfg.duration(sample_mp4)
    assert abs(new_dur - (orig_dur + 1.2)) < 0.25

    # 4. Running a second time (or via RendererWatermarkPlugin) is a no-op
    res2 = watermark.apply_outro_watermark(
        sample_mp4,
        proj=proj,
        duration_s=1.2,
        cache_dir=cache_dir,
    )
    assert res2["applied"] is False
    assert res2["reason"] == "already_watermarked"
    assert abs(cfg.duration(sample_mp4) - new_dur) < 0.05

    ctx = SceneContext(project_dir=proj)
    plugin = RendererWatermarkPlugin({"duration_s": 1.2})
    ctx = plugin.run(ctx)
    assert ctx.check_results["renderer_watermark"][0]["status"] == "pass"
