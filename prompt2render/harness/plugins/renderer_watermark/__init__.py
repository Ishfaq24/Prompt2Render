"""Harness plugin for appending the cached Prompt2Render cinematic watermark end-card.

Runs immediately after ``final_video`` is assembled (by either ``renderer_finish``
on the SceneKit path or ``renderer_manim_finish`` on the Manim path) and before
final QC / publishing.

Because ``finish.finish()``, ``finish.finish_manim()``, and ``assemble.assemble()``
also invoke ``watermark.apply_outro_watermark()`` idempotently, this plugin:
1. Guarantees the attribution watermark (`Ishfaq Nazir X Prompt2Render`) is
   tracked as a first-class stage in the harness DAG (with its own
   ``watermarked_video`` effect, structured logs, and ``check_results`` entry).
2. Applies the cached cinematic outro if ``out/final.mp4`` was produced by a
   custom or external stage that bypassed ``finish``, or confirms idempotently
   that the cached watermark is already stamped on ``out/final.mp4``.
3. Updates ``lineage.record_program`` whenever ``out/final.mp4`` is modified
   in-place so program-level artifact hashes and durations stay consistent.
"""

from __future__ import annotations

from ... import lineage
from ...context import SceneContext
from ...plugin import Plugin
from .... import watermark


class RendererWatermarkPlugin(Plugin):
    """Append the cached 'Ishfaq Nazir X Prompt2Render' cinematic outro."""

    name = "renderer_watermark"

    def declare_dependencies(self) -> list[str]:
        return ["final_video"]

    def declare_effects(self) -> list[str]:
        return ["watermarked_video", "check_results"]

    def _default_gate(self) -> bool:
        return False

    def run(self, context: SceneContext) -> SceneContext:
        proj = context.project_dir
        if proj is None:
            context.check_results[self.name] = [
                {
                    "status": "skip",
                    "detail": "no project_dir on SceneContext",
                }
            ]
            return context

        final = proj / "out" / "final.mp4"
        duration_s = float(
            self.config.get("duration_s", watermark.OUTRO_DURATION_S)
            or watermark.OUTRO_DURATION_S
        )
        force = bool(self.config.get("force", False))

        result = watermark.apply_outro_watermark(
            final,
            proj=proj,
            duration_s=duration_s,
            force=force,
        )

        if result.get("applied") and final.is_file():
            srt = proj / "out" / "captions.srt"
            chapters = proj / "build" / "chapters.txt"
            lineage.record_program(
                context,
                final_mp4=final,
                captions_srt=srt if srt.exists() else None,
                chapters=chapters if chapters.exists() else None,
            )

        reason = str(result.get("reason", ""))
        applied = bool(result.get("applied", False))
        already = reason == "already_watermarked"

        if applied or already:
            context.check_results[self.name] = [
                {
                    "status": "pass",
                    "detail": (
                        f"watermark active ({watermark.ATTRIBUTION_FULL}); "
                        f"reason={reason}, cache_hit={result.get('cache_hit')}"
                    ),
                    "attribution": watermark.ATTRIBUTION_FULL,
                    "outro_clip": result.get("outro_clip"),
                    "cache_hit": result.get("cache_hit"),
                }
            ]
        else:
            context.check_results[self.name] = [
                {
                    "status": "skip",
                    "detail": f"watermark skipped ({reason})",
                }
            ]

        return context


__all__ = ["RendererWatermarkPlugin"]
