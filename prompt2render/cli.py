#!/usr/bin/env python3
"""prompt2render — narrated, code-animated explainer videos, built to frame accuracy.

    python prompt2render.py new binary-search
    # write script.md in your own words (or `prompt2render draft binary-search`
    # for a first pass to rewrite), then:
    python prompt2render.py build binary-search

    # or, unattended, topic to checked video in one call (see `auto --help`
    # for the trade-off: no human reads the narration before it ships):
    python prompt2render.py auto binary-search

`build` runs the whole chain. The stages exist separately because each one is
worth inspecting, and because the expensive ones are cached:

    voice    synthesise sentence by sentence, master the programme once
    align    force-align the rendered audio; word-level timings
    scenes   ask the model to storyboard each section against scenekit
    stills   execute those modules, with the layout audit as a gate
    plan     decide when every still appears, to the frame
    encode   one clip per still, with the dissolve at its head
    finish   concat, mux, chapter, caption
    check    the gates that say whether it is shippable

Run `python prompt2render.py doctor` first; it will tell you what is missing.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from prompt2render import cfg, project


def _load(slug: str, aspect_override: str | None = None):
    d = cfg.project_dir(slug)
    script = project.parse_script(d / "script.md")
    aspect = aspect_override or script.meta.get("aspect", "") or script.meta.get("format", "")
    if aspect:
        cfg.set_dimensions(aspect)
    return d, script


# ------------------------------------------------------------- scaffolding --

def cmd_new(a):
    raw_slug = a.slug
    slug = cfg.slugify(raw_slug)
    if slug != raw_slug:
        cfg.say(f"normalized slug: '{raw_slug}' -> '{slug}'")
    default_title = a.title or raw_slug.replace("-", " ").strip().title()
    aspect = getattr(a, "aspect", "16:9") or "16:9"
    cfg.set_dimensions(aspect)

    if a.ai:
        from prompt2render import outline
        seed = default_title
        out = outline.generate(seed, seed, "undergraduate computer science",
                               minutes=a.minutes, sections=a.sections,
                               fixed_title=bool(a.title))
        title = a.title or out["title"]
        d = project.new_project_from_sections(slug, title, out["sections"],
                                              minutes=a.minutes, topic=out["topic"], aspect=aspect)
    else:
        d = project.new_project(slug, default_title, minutes=a.minutes, sections=a.sections, aspect=aspect)

    if getattr(a, "dialogue", False):
        spk_dict = _parse_speakers(getattr(a, "speakers", None)) or {"Teacher": "af_heart", "Student": "am_adam"}
        script_path = d / "script.md"
        if script_path.exists():
            content = script_path.read_text(encoding="utf-8")
            if "voices:" not in content and "speakers:" not in content:
                voices_yaml = "voices:\n" + "".join(f"  {k}: {v}\n" for k, v in spk_dict.items())
                if content.startswith("---\n"):
                    content = "---\n" + voices_yaml + content[4:]
                    script_path.write_text(content, encoding="utf-8")

    print(f"\ncreated {d}\n\nNext: open {d/'script.md'} and write the narration.\n"
          "That script is the whole moat — it is the part no tool makes for you.\n")


def cmd_doctor(a):
    from prompt2render import doctor
    sys.exit(doctor.doctor(render_test=getattr(a, "render_test", False)))


def _parse_speakers(arg: str | None) -> dict[str, str] | None:
    if not arg:
        return None
    out = {}
    for part in str(arg).split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = v.strip()
    return out or None


def cmd_draft(a):
    from prompt2render import draft
    d = cfg.project_dir(a.slug)
    dialogue = getattr(a, "dialogue", False)
    speakers = _parse_speakers(getattr(a, "speakers", None))
    draft.draft(d, force=a.force, dialogue=dialogue, speakers=speakers)


def cmd_models(a):
    from prompt2render import asrmodel, voice
    if a.asr:
        asrmodel.fetch_asr(a.asr, force=a.force)
    if a.vad:
        asrmodel.fetch_vad(force=a.force)
    if a.kokoro:
        voice.fetch_kokoro(force=a.force, int8=a.kokoro_int8)


def cmd_voices(a):
    from prompt2render import voice
    names = voice.voices()
    print(f"{len(names)} kokoro voices:\n")
    for i in range(0, len(names), 6):
        print("  " + "  ".join(n.ljust(12) for n in names[i:i + 6]))


def cmd_languages(a):
    from prompt2render.multilingual import LanguageRegistry
    langs = LanguageRegistry.list_languages()
    print("\nSupported Multilingual Video Languages & Writing Scripts:")
    print("---------------------------------------------------------")
    for l in langs:
        scripts_desc = ", ".join(f"{s['code']} ({s['name']}, {s['direction'].upper()}, font: {s['font']})" for s in l['scripts'])
        print(f"  • {l['name']} [{l['code']}] - Native: {l['native_name']}")
        print(f"    Default Script: {l['default_script']} | Available: {scripts_desc}")
    print()


def cmd_multilingual(a):
    from prompt2render.multilingual import MultilingualPipeline
    prompt = a.prompt.strip()
    target_lang = (a.lang or "en").strip().lower()
    target_script = a.script
    input_lang = a.input_lang
    slug = a.slug or cfg.slugify(prompt[:30])

    print(f"\n[prompt2render] Starting Multilingual Generation:")
    print(f"  Prompt:          {prompt}")
    print(f"  Target Language: {target_lang}")
    print(f"  Target Script:   {target_script or 'default'}")
    print(f"  Project Slug:    {slug}\n")

    res = MultilingualPipeline.execute_pipeline(
        prompt=prompt,
        target_lang=target_lang,
        target_script=target_script,
        input_lang=input_lang,
        slug=slug,
        duration_minutes=a.minutes or 2.0,
        enable_narration=not a.no_narration,
        enable_subtitles=not a.no_subtitles,
    )

    print(f"SUCCESS: Generated {len(res['scenes'])} scenes for project '{slug}'.")
    print(f"Specification saved to: {res['project_dir']}/multilingual_spec.json")
    print(f"To render video: python prompt2render.py build {slug} --manim\n")


def cmd_serve(a):
    import uvicorn
    web_dir = str(Path(__file__).resolve().parent / "web")
    uvicorn.run(
        "prompt2render.web.app:app",
        host=a.host,
        port=a.port,
        reload=a.reload,
        reload_dirs=[web_dir] if a.reload else None,
    )


# ----------------------------------------------------------------- stages ---

def cmd_voice(a):
    from prompt2render import voice
    d, s = _load(a.slug)
    voice.build(d, s, voice.settings(a, script=s), only=a.only, force=a.force)


def cmd_align(a):
    from prompt2render import align
    d, s = _load(a.slug)
    align.align(d, s, only=a.only, force=a.force, use_asr=not a.no_asr,
                asr_jobs=a.asr_jobs)


def cmd_scenes(a):
    from prompt2render import scenes
    d, s = _load(a.slug)
    scenes.generate_all(d, s, index=a.section, retries=a.retries, jobs=a.jobs)


def _stills_jobs(d, script, section=None, force=False, check=False):
    """The sections that actually need rendering, as render_many() jobs."""
    from prompt2render import align, stills
    jobs = []
    for sec in script.sections:
        if section is not None and sec.index != section:
            continue
        scene = stills.scene_path(d, sec.stem)
        if not scene.exists():
            cfg.warn(f"section {sec.stem}: no scene module — run `prompt2render scenes`")
            continue
        outdir = stills.stills_dir(d, sec.stem)
        if not force and not check and stills.is_current(scene, outdir):
            # `prompt2render scenes` renders on acceptance now, so on a normal build
            # this is every section and the stage is a no-op.
            cfg.say(f"section {sec.stem}: stills current, skipping")
            continue
        n = len(align.load(d, sec.stem)["sentences"])
        jobs.append((sec.stem, scene, outdir, n - 1))
    return jobs


def cmd_stills(a):
    from prompt2render import stills
    d, s = _load(a.slug)
    jobs = _stills_jobs(d, s, section=a.section, force=a.force, check=a.check)
    got = stills.render_many(jobs, workers=a.jobs, check=a.check)
    if len(jobs) <= 1:
        for stem, n in got.items():
            cfg.say(f"section {stem}: {n} stills"
                    + (" (check only)" if a.check else ""))


def cmd_plan(a):
    from prompt2render import timeline
    d, s = _load(a.slug)
    timeline.build(d, s, motion=a.motion, lead_ms=a.lead_ms)


def cmd_encode(a):
    from prompt2render import encode
    d, _ = _load(a.slug)
    limit = None if a.all else a.limit
    jobs = a.jobs or cfg.env_int("P2R_ENCODE_JOBS", cfg.default_encode_jobs())
    left = encode.encode(d, limit=limit, preview=a.preview, jobs=jobs)
    sys.exit(0 if left == 0 else 7)          # 7 = more passes needed


def cmd_finish(a):
    from prompt2render import finish, publish
    d, s = _load(a.slug)
    finish.finish(d, s, burn=a.burn, style=a.style)
    print(f"\nwrote {publish.build_packet(d, s)}\n")


def cmd_check(a):
    from prompt2render import qc
    d, s = _load(a.slug)
    sys.exit(qc.check(d, s, strict=a.strict))


def _run_pipeline(d, s, a) -> int:
    """voice -> align -> scenes -> stills -> plan -> encode -> finish -> publish -> check.

    Shared by `build` (script.md already written) and `auto` (script.md was
    just outlined/drafted by AI). Returns the QC exit code rather than
    calling sys.exit() itself, so callers can decide what to do with it.
    """
    from prompt2render import align, encode, finish, publish, qc, scenes, stills, timeline, voice
    voice.build(d, s, voice.settings(a, script=s))
    align.align(d, s)
    scenes.generate_all(d, s, jobs=a.scene_jobs)
    # If any section is rendered with Manim, 3D, or Video, assemble through the section clip pipeline
    is_manim = any(
        scenes.is_manim_renderer(scenes.select_renderer(sec)) or scenes.select_renderer(sec) == "video"
        for sec in s.sections
    )
    if is_manim:
        from prompt2render.scenes import _render_manim, heal_manim_source, render_manim_parallel
        from prompt2render.video_conform import conform_video_for_section

        # Render Manim sections concurrently across CPU cores
        parallel_clips = render_manim_parallel(d, s)
        clips = dict(parallel_clips)

        for sec in s.sections:
            rend = scenes.select_renderer(sec)
            section_dir = d / "build" / "scenes" / sec.stem
            class_name = f"Scene{sec.stem}"
            src = None
            for cand in [d / "scenes" / f"scene_{sec.stem}.py", d / "scenes" / f"{sec.stem}.py"]:
                if cand.exists():
                    src = cand
                    break
            if not src:
                src = d / "build" / "scenes" / f"scene_{sec.stem}.py"
            clip_path = clips.get(sec.stem) or (section_dir / f"scene_{sec.stem}.mp4")
            if os.environ.get("P2R_NO_CACHE") == "1":
                clip_path = clips.get(sec.stem)
            elif clip_path and clip_path.exists() and src.exists() and src.stat().st_mtime > clip_path.stat().st_mtime:
                clip_path = None
            if not clip_path or not clip_path.exists():
                sec_cand = d / "sections" / f"{sec.stem}.mp4"
                if os.environ.get("P2R_NO_CACHE") != "1" and sec_cand.exists() and (not src.exists() or src.stat().st_mtime <= sec_cand.stat().st_mtime):
                    clip_path = sec_cand
                elif rend == "video" or getattr(sec, "media_type", "") == "video":
                    clip_path = conform_video_for_section(d, s, sec, clip_path or (section_dir / f"scene_{sec.stem}.mp4"))
                else:
                    if src.exists():
                        code = src.read_text(encoding="utf-8")
                        healed = heal_manim_source(code)
                        if healed != code:
                            src.write_text(healed, encoding="utf-8")
                        _render_manim(d, src, section_dir, class_name)
            if clip_path.exists():
                clips[sec.stem] = clip_path
            else:
                sys.exit(f"[prompt2render] no rendered clip for section {sec.stem}")

        # Automatically render procedural foley sound track before final muxing
        foley_wav = d / "build" / "foley.wav"
        if not foley_wav.exists() or foley_wav.stat().st_size <= 44:
            try:
                from prompt2render.audio_foley import extract_foley_events_from_code, render_foley_track
                all_events = []
                amap_path = d / "build" / "audio_map.json"
                amap = {}
                if amap_path.exists():
                    import json
                    amap = json.loads(amap_path.read_text(encoding="utf-8"))
                for sec in s.sections:
                    sec_src = None
                    for cand in [d / "scenes" / f"scene_{sec.stem}.py", d / "scenes" / f"{sec.stem}.py"]:
                        if cand.exists():
                            sec_src = cand
                            break
                    if not sec_src or not sec_src.exists():
                        sec_src = d / "build" / "scenes" / f"scene_{sec.stem}.py"
                    if sec_src.exists():
                        code_txt = sec_src.read_text(encoding="utf-8")
                        sec_start = float(amap.get("sections", {}).get(sec.stem, {}).get("start", 0.0))
                        evs = extract_foley_events_from_code(code_txt, offset_s=sec_start)
                        all_events.extend(evs)
                master_file = d / "build" / "master.m4a"
                if not master_file.exists():
                    master_file = d / "build" / "master.wav"
                total_dur = cfg.duration(master_file) if master_file.exists() else 0.0
                if all_events and total_dur > 0:
                    cfg.say(f"generating procedural foley audio track ({len(all_events)} cues)...")
                    render_foley_track(all_events, total_dur, foley_wav)
            except Exception as exc:
                cfg.warn(f"foley audio track generation: {exc}")

        finish.finish_manim(d, s, clips, burn=a.burn)
        publish.build_packet(d, s)
        return qc.check(d, s, strict=a.strict)

    # Usually a no-op: `prompt2render scenes` writes the stills for a section the moment
    # it accepts that section's module, so there is nothing left to draw.
    stills.render_many(_stills_jobs(d, s))
    timeline.build(d, s, motion=a.motion)
    jobs = a.jobs or cfg.env_int("P2R_ENCODE_JOBS", cfg.default_encode_jobs())
    if encode.encode(d, limit=None, jobs=jobs) != 0:
        sys.exit("[prompt2render] encode did not finish")
    finish.finish(d, s, burn=a.burn)
    publish.build_packet(d, s)
    return qc.check(d, s, strict=a.strict)


def cmd_build(a):
    """The whole chain. Every stage is cached, so re-running is cheap."""
    if getattr(a, "manim", False) and not getattr(a, "harness", False):
        import os
        os.environ["P2R_RENDERER"] = "manim"
        os.environ["P2R_MANIM"] = "1"
    if getattr(a, "harness", False):
        # Route through the harness instead of the raw pipeline
        cmd_harness(a)
    else:
        d, s = _load(a.slug)
        sys.exit(_run_pipeline(d, s, a))

def _report_self_check(ctx, journal) -> None:
    """Run the harness self-check (P1-3) and surface what it finds.

    Never a gate -- this never raises and never calls sys.exit. It prints
    BLOCKING findings (a real, on-disk inconsistency, not a content
    judgment) and journals a harness.selfcheck summary event either way,
    so "did the harness's own bookkeeping check out" is answered from
    build/harness/events.jsonl even when nobody read the console output.
    """

    try:
        from prompt2render.harness.selfcheck import run_self_check

        findings = run_self_check(ctx)
    except Exception as exc:
        cfg.warn(f"harness self-check itself raised {type(exc).__name__}: {exc}")
        findings = []

    blocking = [f for f in findings if f.get("severity") == "BLOCKING"]

    for finding in blocking:
        cfg.warn(f"harness self-check: {finding.get('detail')}")

    if journal is not None:
        project = ctx.project_dir.name if ctx.project_dir else ""
        journal.append(
            event_type="harness.selfcheck",
            project=project,
            scene_id="__all__",
            status="fail" if blocking else "ok",
            payload={
                "total_findings": len(findings),
                "blocking": len(blocking),
            },
        )


def cmd_harness(a):
    """Run the harness pipeline explicitly."""
    from prompt2render.harness.context import SceneContext
    from prompt2render.harness.events import EventBus
    from prompt2render.harness.loader import build_plugins, build_repair_router
    from prompt2render.harness.logging_ import StructuredLogger
    from prompt2render.harness.runner import GateFailure, HarnessRunner
    
    d, s = _load(a.slug)
    script_path = d / "script.md"
    
    # The harness now wraps voice and align natively via GeneratorVoicePlugin
    # and GeneratorAlignPlugin.
    config_path = Path(a.config) if getattr(a, "config", None) else None
    
    from prompt2render.harness.loader import load_config
    cfg_dict = load_config(config_path)
    
    # Forward CLI arguments into the plugin config so the harness wrappers
    # can respect them just like the raw pipeline did.
    if "planner_script" not in cfg_dict:
        cfg_dict["planner_script"] = {}
    cfg_dict["planner_script"]["force"] = getattr(a, "redraft", False)

    if "generator_voice" not in cfg_dict:
        cfg_dict["generator_voice"] = {}
    cfg_dict["generator_voice"]["kokoro_voice"] = getattr(a, "voice", None) or "am_eric"
    cfg_dict["generator_voice"]["kokoro_speed"] = getattr(a, "speed", None) or 1.0
    cfg_dict["generator_voice"]["lufs"] = getattr(a, "lufs", None) or cfg.LUFS
    
    if "renderer_encode" not in cfg_dict:
        cfg_dict["renderer_encode"] = {}
    cfg_dict["renderer_encode"]["jobs"] = getattr(a, "jobs", None)
    
    if "renderer_finish" not in cfg_dict:
        cfg_dict["renderer_finish"] = {}
    cfg_dict["renderer_finish"]["burn"] = getattr(a, "burn", False)

    # Tier 2 Phase 8-9 (F13 fix): generator_manim/renderer_manim_finish/
    # verifier_manim_final_qc are now normal REGISTRY entries, so selecting
    # Manim mode is pure config toggling resolved by build_plugins() itself
    # -- no post-hoc plugin-list splicing needed. Each Manim/stills pair
    # declares the same effect (code_artifacts / render_artifacts /
    # final_video), so the loader's existing effect-collision rejection is
    # what enforces "exactly one enabled at a time", the same mechanism
    # that already governed renderer_stills/renderer_manim before this fix.
    #
    # A stale config from an earlier experimental run must not inject Manim
    # into ordinary --harness builds. Only an explicit --manim opts in.
    if not getattr(a, "manim", False):
        cfg_dict.setdefault("generator_manim", {})["enabled"] = False
        cfg_dict.setdefault("renderer_manim", {})["enabled"] = False
        cfg_dict.setdefault("renderer_manim_finish", {})["enabled"] = False
        cfg_dict.setdefault("verifier_manim_final_qc", {})["enabled"] = False
        # Tier 3 Phase 11/12: only meaningful for Manim clips; nothing to
        # observe on the stills path.
        cfg_dict.setdefault("observer_visual", {})["enabled"] = False
        cfg_dict.setdefault("verifier_motion", {})["enabled"] = False
    else:
        cfg_dict.setdefault("generator_code", {})["enabled"] = False
        cfg_dict.setdefault("generator_manim", {})["enabled"] = True
        cfg_dict.setdefault("renderer_stills", {})["enabled"] = False
        cfg_dict.setdefault("renderer_manim", {})["enabled"] = True
        cfg_dict.setdefault("renderer_finish", {})["enabled"] = False
        cfg_dict.setdefault("renderer_manim_finish", {})["enabled"] = True
        cfg_dict.setdefault("verifier_final_qc", {})["enabled"] = False
        cfg_dict.setdefault("verifier_manim_final_qc", {})["enabled"] = True
        # Tier 3 Phase 11 (F3/F4): closes the loop for the Manim path --
        # RenderArtifact.audit was always None there before this, so
        # verifier_spatial always reported skip.
        cfg_dict.setdefault("observer_visual", {})["enabled"] = True
        # Tier 3 Phase 12: first real producer of the "motion" quality
        # dimension (quality_report.py).
        cfg_dict.setdefault("verifier_motion", {})["enabled"] = True
        # Manim produces one complete clip per section directly -- the
        # stills-only per-frame Ken-Burns plan/encode stages (F12: this used
        # to mean the whole production tail was disabled and --manim could
        # never reach a shippable final video) are simply not needed.
        cfg_dict.setdefault("generator_timeline", {})["enabled"] = False
        cfg_dict.setdefault("renderer_encode", {})["enabled"] = False
        # generator_publish/verifier_audio no longer force-disabled: both
        # only need out/final.mp4 to exist, which renderer_manim_finish now
        # produces within the harness itself (verifier_audio's old comment,
        # "assemble runs *after* the harness", no longer applies).
        cfg.say("harness: running in experimental --manim mode")

    # Tier 4: HITL extension -- three modes over the SAME hitl_feedback.json
    # contract (SS18, "must be extended, not replaced"). AUTONOMOUS is
    # today's unchanged behaviour (default): verifier_hitl_approval stays
    # off, a hard GateFailure just exits. HUMAN_APPROVAL turns on the new
    # publish-blocking approval gate. HUMAN_ON_FAILURE doesn't touch any
    # plugin at all -- see the GateFailure handler below, where it drafts a
    # review-needed file instead of just exiting.
    hitl_mode = str(getattr(a, "hitl_mode", None) or "autonomous").strip().lower()

    if hitl_mode not in ("autonomous", "human_on_failure", "human_approval"):
        cfg.warn(f"unknown --hitl-mode {hitl_mode!r}; falling back to autonomous")
        hitl_mode = "autonomous"

    cfg_dict.setdefault("verifier_hitl_approval", {})["enabled"] = (
        hitl_mode == "human_approval"
    )

    plugins = build_plugins(config=cfg_dict)

    log_path = d / "build" / "harness" / "log.jsonl"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = StructuredLogger(log_path)
    bus = EventBus()

    # Durable, append-only build event journal -- the replayable record of
    # what happened to each scene, distinct from log.jsonl (per-plugin
    # invocation) and repair_log.jsonl (per-repair-cycle decisions). See
    # harness/journal.py's module docstring for why this is a separate
    # file rather than a reformatting of either.
    from prompt2render.harness.journal import EventJournal

    journal = EventJournal(d / "build" / "harness" / "events.jsonl")

    # The repair controller is the single authority over the repair
    # lifecycle: detect -> snapshot -> repair -> re-verify every scene
    # verifier -> compare against the accepted scene -> accept or restore.
    # The router underneath it only routes and executes; it no longer
    # decides whether a repair worked.
    from prompt2render.harness.loader import build_repair_controller

    repair_controller = build_repair_controller(
        plugins,
        config=cfg_dict,
        logger=logger,
        log_path=d / "build" / "harness" / "repair_log.jsonl",
        journal=journal,
    )

    if repair_controller is not None:
        repair_controller.router.attach(bus=bus)

    # Clear any candidate trees left by an interrupted earlier run so a
    # stale sidecar can never be mistaken for this run's work.
    from prompt2render.harness import workspace as _workspace

    _workspace.cleanup_candidates(d)


    # Attach live progress UI if running in a TTY, otherwise emit plain stage markers for Studio SSE
    progress = None
    import sys
    if sys.stdout.isatty():
        from prompt2render.harness.progress import HarnessProgressUI
        progress = HarnessProgressUI(total_stages=len(plugins))
        progress.attach(bus)
    else:
        total_n = len(plugins)
        _stage_counter = [0]
        def _log_stage_start(ev):
            _stage_counter[0] += 1
            pname = ev.payload.get("plugin", "unknown")
            cfg.say(f"stage [{_stage_counter[0]}/{total_n}]: {pname}")
        bus.subscribe("stage.started", _log_stage_start)
        
    ctx = SceneContext(prompt=script_path, project_dir=d)
    runner = HarnessRunner(
        plugins,
        logger,
        bus,
        repair_controller=repair_controller,
        journal=journal,
    )

    cfg.say(f"running harness over {a.slug}: " + " -> ".join(p.name for p in plugins))
    try:
        ctx = runner.run(ctx)
    except GateFailure as e:
        if progress:
            progress.stop()
        # Tier 3 Phase 10: written on both outcomes -- check_results is only
        # known-complete once the runner has finished, and the report is
        # arguably most useful exactly when the run failed. write_quality_report
        # never raises, so this can't mask the real GateFailure below.
        from prompt2render.harness.quality_report import write_quality_report
        write_quality_report(ctx.check_results, ctx.project_dir)

        # Canonical per-scene reports (section 3)
        try:
            from prompt2render.harness.scene_report import write_scene_report, archive_revision
            for _stem in list(getattr(ctx, "scene_plan", []) or []):
                _s = str(getattr(_stem, "stem", "") or "").strip()
                if _s:
                    write_scene_report(ctx, _s)
                    archive_revision(ctx, _s)
            for _s in list(getattr(ctx, "code_artifacts", {}) or {}):
                if _s and _s not in {str(getattr(e, "stem", "")) for e in (getattr(ctx, "scene_plan", []) or [])}:
                    write_scene_report(ctx, _s)
                    archive_revision(ctx, _s)
        except Exception:
            pass

        # P1-2: backfill build/harness/revisions.json for any scene that
        # reached a positive revision this run but has no repair-cycle
        # history yet (never repaired, or repaired in an earlier process
        # whose in-memory scene_versions did not survive). Never raises.
        from prompt2render.harness.revision_history import seed_from_context
        seed_from_context(ctx.project_dir, ctx)

        # P1-3: the harness's own consistency audit -- never a new gate,
        # only a printed/journaled fact. See selfcheck.py's module
        # docstring: this is what stands between "an LLM said it fixed
        # it" and an actual answer about what is on disk.
        _report_self_check(ctx, journal)

        # P2-1: run metrics -- pure aggregation over the repair
        # controller's own decision log and log.jsonl's already-recorded
        # duration_s. Never raises.
        from prompt2render.harness.metrics import write_metrics_report
        write_metrics_report(
            ctx.project_dir,
            repair_controller.decisions if repair_controller is not None else [],
            log_path=log_path,
        )

        # Experiment summary (section 19): same aggregation discipline as
        # metrics/quality_report -- pure function over already-produced
        # evidence, never raises, written on both outcomes so a failed run's
        # trajectory is still reportable.
        try:
            from prompt2render.harness.experiment_summary import write_experiment_summary
            write_experiment_summary(
                ctx.project_dir,
                ctx,
                repair_controller.decisions if repair_controller is not None else [],
                log_path=log_path,
            )
        except Exception:
            pass

        # Tier 3 Phase 15: same reasoning -- the repair controller's
        # decision log is complete regardless of the final gate outcome,
        # and a hard-failed run's repair episodes are exactly the ones
        # worth remembering for next time. Never raises.
        #
        # Bug fix: this used to read ctx.repair_records, a list only the
        # OLD router-owned repair path ever populated -- RepairController
        # (the current repair owner) never wrote to it, so
        # experience_memory.jsonl was never actually produced by any real
        # run. from_decision_records reads the controller's own
        # authoritative decisions instead.
        from prompt2render.harness.experience import (
            append_experience,
            from_decision_records,
        )
        if repair_controller is not None:
            append_experience(
                ctx.project_dir,
                from_decision_records(repair_controller.decisions),
            )

        # Tier 4, HUMAN_ON_FAILURE mode: draft hitl_review_needed.json from
        # this exact failure's findings instead of leaving the human to
        # hand-author reject entries from scratch by reading logs (today's
        # only documented workflow, HITL_WORKFLOW.md). Never raises, and
        # never touches hitl_feedback.json itself -- see harness/hitl.py's
        # docstring for why a separate, inert draft file is the safe choice.
        if hitl_mode == "human_on_failure":
            from prompt2render.harness.hitl import write_review_draft

            draft_path = write_review_draft(ctx.project_dir, e.findings)

            if draft_path is not None:
                cfg.say(
                    f"HUMAN_ON_FAILURE: drafted {draft_path} -- review it, "
                    "then edit/rename it to hitl_feedback.json (see "
                    "HITL_WORKFLOW.md) and re-run."
                )

        sys.exit(f"[prompt2render] harness hard gate failed: {e}")
    finally:
        if progress:
            progress.stop()

    from prompt2render.harness.quality_report import write_quality_report
    write_quality_report(ctx.check_results, ctx.project_dir)

    # Canonical per-scene reports (section 3): one JSON per scene under
    # build/reports/scenes/<id>.json plus per-revision archives. Written on
    # both success and GateFailure so the next generation sees evidence.
    try:
        from prompt2render.harness.scene_report import write_scene_report, archive_revision
        for _stem in list(getattr(ctx, "scene_plan", []) or []):
            _s = str(getattr(_stem, "stem", "") or "").strip()
            if _s:
                write_scene_report(ctx, _s)
                archive_revision(ctx, _s)
        # Also cover stems that have a code artifact but no scene_plan entry
        for _s in list(getattr(ctx, "code_artifacts", {}) or {}):
            if _s and _s not in {str(getattr(e, "stem", "")) for e in (getattr(ctx, "scene_plan", []) or [])}:
                write_scene_report(ctx, _s)
                archive_revision(ctx, _s)
    except Exception:
        pass

    # P1-2: see the matching comment in the GateFailure branch above.
    from prompt2render.harness.revision_history import seed_from_context
    seed_from_context(ctx.project_dir, ctx)

    # P1-3: see the matching comment in the GateFailure branch above.
    _report_self_check(ctx, journal)

    # P2-1: see the matching comment in the GateFailure branch above.
    from prompt2render.harness.metrics import write_metrics_report
    write_metrics_report(
        ctx.project_dir,
        repair_controller.decisions if repair_controller is not None else [],
        log_path=log_path,
    )

    try:
        from prompt2render.harness.experiment_summary import write_experiment_summary
        write_experiment_summary(
            ctx.project_dir,
            ctx,
            repair_controller.decisions if repair_controller is not None else [],
            log_path=log_path,
        )
    except Exception:
        pass

    # Bug fix: write_self_correction_report(final_pass=True) was never
    # called anywhere -- the three existing call sites are all inside
    # runner.py's failure paths (gate failure, stage exception,
    # finalization failure). A successful run therefore left
    # out/self_correction_report.json either absent or holding a stale
    # report from the project's last *failed* attempt, silently claiming
    # final_pass=False for a build that just shipped out/final.mp4. Called
    # unguarded here, matching every existing call site inside
    # runner.py's own failure paths (none of them wrap it either).
    from prompt2render.harness.logging_ import write_self_correction_report
    write_self_correction_report(
        ctx,
        final_pass=True,
        repair_controller=repair_controller,
    )

    # Tier 3 Phase 15: durable, cross-run experience memory -- see
    # harness/experience.py's module docstring for the gap this closes
    # (repair_context is deleted on success; self_correction_report.json is
    # overwritten every run; nothing previously survived across builds).
    #
    # Bug fix: see the matching comment in the GateFailure branch above --
    # ctx.repair_records is never populated by the current repair
    # controller; from_decision_records(repair_controller.decisions) is.
    from prompt2render.harness.experience import (
        append_experience,
        from_decision_records,
    )
    if repair_controller is not None:
        append_experience(
            ctx.project_dir,
            from_decision_records(repair_controller.decisions),
        )

    # The default harness now runs timeline -> encode -> finish -> final QC ->
    # publish natively. Do not run qc.check a second time; it would repeat the
    # expensive independent caption-drift transcription. The final-QC plugin
    # has already recorded the authoritative result in the harness log.
    if getattr(a, "manim", False):
        # --- Hard assembly gate: no stale assembly after HITL regeneration ---
        # Blocking conditions (any one aborts assembly):
        #  1. Any BLOCKING fail in any check_results (including non-gate plugins
        #     that emitted BLOCKING for the repaired stems).
        #  2. Non-empty repair_context — a regenerated stem has not yet been
        #     re-rendered and re-verified through execution + temporal + semantic.
        #  3. Stale or missing clip for any repaired/HITL stem (render artifact
        #     absent or older than its code artifact).
        #  4. Missing PASS from execution/temporal/semantic for a repaired stem
        #     (a verifier that only emitted "skip" is not proof of correctness).
        import json as _json
        blocking: list[str] = []
        for plugin_name, findings in ctx.check_results.items():
            for f in (findings or []):
                if not isinstance(f, dict):
                    continue
                if str(f.get("status", "")).lower() == "fail" and str(f.get("severity", "")) == "BLOCKING":
                    stem = f.get("stem") or f.get("scene_id") or "?"
                    blocking.append(f"{plugin_name}:{stem}:{f.get('finding_type','?')}:{f.get('detail') or f.get('message','')[:120]}")
        if blocking:
            sys.exit("[prompt2render] aborting assembly: unresolved BLOCKING findings:\n  " + "\n  ".join(blocking))

        # HITL rejects still on disk are authoritative even if the in-memory
        # repair_context was deduplicated this pass.  While any reject
        # remains, assembly must not run — the user explicitly asked for
        # regeneration of those sections (same hitl.json → generate again).
        hitl_rejects: set[str] = set()
        hitl_file = d / "hitl_feedback.json"
        if hitl_file.exists():
            try:
                data = _json.loads(hitl_file.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    for k, v in data.items():
                        if isinstance(v, dict) and v.get("status") == "reject":
                            hitl_rejects.add(str(k))
            except Exception:
                pass
        if hitl_rejects:
            # Do NOT allow assembly while HITL still lists rejects, even if
            # clips look fresh and verifiers pass — the fresh render is the
            # *result* of the reject, but the reject itself must be cleared
            # by the user to signal acceptance.  This prevents the stale-
            # assembly bug where 01/07 were regenerated but immediately
            # assembled without a blocking gate.
            sys.exit(
                "[prompt2render] aborting assembly: HITL rejects remain for "
                f"{sorted(hitl_rejects)} in {hitl_file}. "
                "Regenerated sections have fresh clips but assembly is blocked "
                "until you remove those entries from hitl_feedback.json or set "
                'them to {"status":"accept"}.'
            )

        pending_stems: set[str] = set(ctx.repair_context.keys()) | hitl_rejects

        # Stems that were repaired but whose render artifact is stale/missing
        # must block assembly — otherwise sections/01.mp4 would still be the
        # old clip padded to the narration length.
        stale: list[str] = []
        missing_pass: list[str] = []
        for stem in sorted(pending_stems):
            art = ctx.code_artifacts.get(stem)
            rend = ctx.render_artifacts.get(stem)
            # A pending stem must have a fresh render artifact with a non-empty manifest
            if not rend or not getattr(rend, "manifest", None):
                stale.append(f"{stem}: missing render artifact (regenerated code has not been re-rendered)")
                continue
            # Prefer clip manifest entry, fall back to sections/XX.mp4 mtime
            try:
                code_mtime = art.path.stat().st_mtime if art and art.path and art.path.exists() else 0
            except Exception:
                code_mtime = 0
            clip_path = None
            try:
                # renderer_manim stores sections/XX.mp4 in manifest[0].mp4
                if rend.manifest and isinstance(rend.manifest[0], dict):
                    cand = rend.manifest[0].get("mp4")
                    if cand:
                        from pathlib import Path as _P
                        cand_p = _P(cand)
                        if cand_p.exists():
                            clip_path = cand_p
                if clip_path is None:
                    # Fallback to on-disk section clip
                    cand2 = d / "sections" / f"{stem}.mp4"
                    if cand2.exists():
                        clip_path = cand2
                    else:
                        # Not hard-coded to "1080p30": Manim names that
                        # directory after the resolution/fps it actually
                        # rendered at, so a literal stops matching the moment
                        # P2R_MANIM_QUALITY or the fps moves.
                        from prompt2render.visuals import latest_manim_clip
                        cand3 = latest_manim_clip(d, stem)
                        if cand3 is not None:
                            clip_path = cand3
            except Exception:
                clip_path = None
            if clip_path is None or not clip_path.exists():
                stale.append(f"{stem}: clip file missing on disk")
                continue
            try:
                clip_mtime = clip_path.stat().st_mtime
            except Exception:
                clip_mtime = 0
            # Allow 1s clock granularity; fresh clip must be >= code mtime
            if code_mtime and clip_mtime + 0.5 < code_mtime:
                stale.append(f"{stem}: stale clip (clip {clip_mtime:.0f} < code {code_mtime:.0f} at {clip_path})")
                continue
            if clip_path.stat().st_size < 1024:
                stale.append(f"{stem}: clip truncated (<1k) at {clip_path}")
                continue

            # Execution / temporal / semantic must have an explicit PASS for this stem,
            # not merely an absent failure (skip is not a pass).
            for verifier in ("verifier_execution", "verifier_temporal", "verifier_semantic"):
                results = ctx.check_results.get(verifier, [])
                stem_results = [r for r in results if isinstance(r, dict) and str(r.get("stem") or r.get("scene_id") or "") == str(stem)]
                has_pass = any(str(r.get("status", "")).lower() == "pass" for r in stem_results)
                has_blocking_fail = any(str(r.get("status", "")).lower() == "fail" and str(r.get("severity","")) == "BLOCKING" for r in stem_results)
                if has_blocking_fail:
                    missing_pass.append(f"{stem}: {verifier} still BLOCKING")
                elif not has_pass:
                    # Temporal verifier emits "skip" when clip missing — that is not verification.
                    # For a repaired stem we require a real pass.
                    missing_pass.append(f"{stem}: {verifier} has no PASS (results={stem_results[:1]})")
        if stale or missing_pass:
            msgs = []
            if stale:
                msgs.append("stale/missing clips: " + "; ".join(stale))
            if missing_pass:
                msgs.append("unverified repaired stems: " + "; ".join(missing_pass))
            if pending_stems:
                msgs.append(f"pending repair_context/hitl stems: {sorted(pending_stems)}")
            sys.exit("[prompt2render] aborting assembly: regenerated sections have not completed fresh render + execution/temporal/semantic gates:\n  " + "\n  ".join(msgs))

        # Also block if *any* repair_context remains for non-HITL stems
        if ctx.repair_context:
            sys.exit(f"[prompt2render] aborting assembly: non-empty repair_context remains: {sorted(ctx.repair_context.keys())}")

        from prompt2render import assemble
        cfg.say("harness: assembling Manim section clips...")
        assemble.assemble(d, s, burn_captions=getattr(a, "burn", False))
        final = d / "out" / "final.mp4"
        if not final.exists() or final.stat().st_size < 1024:
            sys.exit("[prompt2render] Manim assembly did not produce a valid out/final.mp4")
        cfg.say(f"harness: Manim final video ready at {final}")
        # Manim has no still/timeline plan, so the Scenekit final-QC plugin is
        # intentionally not run here. The section-clip assembly is complete;
        # run `prompt2render check` only for a Scenekit build.
        sys.exit(0)

    final_results = ctx.check_results.get("verifier_final_qc")
    if final_results:
        sys.exit(0 if all(r.get("status") in {"pass", "warn", "skip"} for r in final_results) else 1)
    sys.exit(0)


def cmd_ablation(a):
    """Run the Stage 5 Phase A detection-only ablation matrix.

    F16 (docs/ARCHITECTURE_AUDIT.md SS12): tools/ablation_runner.py
    previously had no CLI wiring at all -- this is a thin wrapper over its
    own run_ablation(), the same function the standalone
    `python tools/ablation_runner.py` entry point now also calls.
    """
    from prompt2render.tools.ablation_runner import run_ablation

    run_ablation(
        a.slug,
        config_path=Path(a.config) if a.config else None,
        out_path=Path(a.out) if a.out else None,
    )


def cmd_events(a):
    """Print durable build events from build/harness/events.jsonl (P1-4).

    Purely read-only inspection over an artifact the harness already
    writes (harness/journal.py) -- no SceneContext is reconstructed, no
    plugin runs.
    """
    from prompt2render.harness.journal import EventJournal

    d, _ = _load(a.slug)
    path = d / "build" / "harness" / "events.jsonl"

    if not path.exists():
        sys.exit(
            f"[prompt2render] no {path} -- run `prompt2render harness "
            f"{a.slug}` at least once first"
        )

    records = EventJournal(path).read(
        scene_id=getattr(a, "scene", None),
        event_type=getattr(a, "type", None),
        limit=getattr(a, "limit", None),
    )

    if getattr(a, "json", False):
        import json as _json
        print(_json.dumps(records, ensure_ascii=False, indent=2))
        return

    for record in records:
        payload = record.get("payload") or {}
        detail = ""

        if payload:
            import json as _json
            detail = " " + _json.dumps(payload, ensure_ascii=False, separators=(",", ":"))

        print(
            f"[{record.get('seq')}] {record.get('timestamp')} "
            f"{record.get('event_type')} scene={record.get('scene_id')} "
            f"rev={record.get('revision')} status={record.get('status')}{detail}"
        )


def cmd_scene_history(a):
    """Print a scene's persisted revision history (P1-4).

    Reads build/harness/revisions.json (harness/revision_history.py)
    directly -- no SceneContext, no plugin runs.
    """
    from prompt2render.harness.revision_history import load_revision_history

    d, _ = _load(a.slug)
    stem = f"{a.section:02d}" if isinstance(a.section, int) else str(a.section)

    data = load_revision_history(d)
    scene = data.get("scenes", {}).get(stem)

    if scene is None:
        sys.exit(
            f"[prompt2render] no revision history for scene {stem!r} in "
            f"{a.slug} -- run `prompt2render harness {a.slug}` first, or "
            "check the section number"
        )

    print(f"scene {stem}: current={scene.get('current')} accepted={scene.get('accepted')}")

    for entry in scene.get("revisions", []):
        contract = entry.get("repair_contract") or {}
        diff = entry.get("finding_diff") or {}
        print(
            f"  rev {entry.get('revision')} (parent {entry.get('parent_revision')}) "
            f"{entry.get('timestamp')} decision={entry.get('decision')} "
            f"reason={entry.get('reason')!r}"
        )
        if contract.get("category"):
            print(
                f"    contract: category={contract.get('category')} "
                f"allowed={contract.get('allowed_changes')} "
                f"protected={contract.get('protected_properties')}"
            )
        if diff.get("resolved") or diff.get("introduced"):
            print(
                f"    findings: resolved={diff.get('resolved')} "
                f"introduced={diff.get('introduced')} unchanged={diff.get('unchanged')}"
            )


def _stem_arg(a) -> str:
    return f"{a.section:02d}" if isinstance(a.section, int) else str(a.section)


def cmd_verify(a):
    """Deterministically verify one scene from its on-disk artifacts (no LLM)."""
    import json as _json
    from prompt2render.harness.scene_ops import verify_scene

    d, _ = _load(a.slug)
    stem = _stem_arg(a)
    result = verify_scene(d, stem)
    print(_json.dumps(result, ensure_ascii=False, indent=2, default=str))

    if result.get("status") == "missing":
        sys.exit(f"[prompt2render] {result.get('detail')}")

    if result.get("blocking_count"):
        sys.exit(
            f"[prompt2render] verify {a.slug} scene {stem}: "
            f"{result['blocking_count']} blocking finding(s)"
        )


def cmd_repair(a):
    """Run one regression-safe repair cycle for one scene."""
    import json as _json
    from prompt2render.harness.scene_ops import repair_scene

    d, _ = _load(a.slug)
    stem = _stem_arg(a)
    result = repair_scene(
        d,
        stem,
        manim=getattr(a, "manim", False),
        config_path=Path(a.config) if getattr(a, "config", None) else None,
        dry_run=getattr(a, "dry_run", False),
    )
    print(_json.dumps(result, ensure_ascii=False, indent=2, default=str))

    decision = str(result.get("decision", ""))

    if decision == "accepted":
        cfg.say(
            f"repair {a.slug} scene {stem}: accepted revision "
            f"{result.get('candidate_revision')}"
        )
        return

    if decision == "no_findings":
        cfg.say(f"repair {a.slug} scene {stem}: nothing to repair")
        return

    sys.exit(
        f"[prompt2render] repair {a.slug} scene {stem}: {decision} — "
        f"{result.get('rejection_reason') or result.get('detail') or ''}"
    )


def cmd_revisions(a):
    """Alias of scene-history (Phase 22 naming)."""
    cmd_scene_history(a)


def cmd_rollback(a):
    """Restore an archived revision as the accepted scene."""
    import json as _json
    from prompt2render.harness.scene_ops import rollback_scene

    d, _ = _load(a.slug)
    stem = _stem_arg(a)

    try:
        result = rollback_scene(d, stem, a.revision)
    except FileNotFoundError as exc:
        sys.exit(f"[prompt2render] {exc}")

    print(_json.dumps(result, ensure_ascii=False, indent=2, default=str))
    cfg.say(
        f"rollback {a.slug} scene {stem}: accepted revision is now "
        f"{result.get('rolled_back_to')}"
    )


def cmd_replay(a):
    """Deterministically re-render and re-verify one scene (no LLM)."""
    import json as _json
    from prompt2render.harness.scene_ops import replay_scene

    d, _ = _load(a.slug)
    stem = _stem_arg(a)
    result = replay_scene(d, stem)
    print(_json.dumps(result, ensure_ascii=False, indent=2, default=str))

    if result.get("status") == "missing":
        sys.exit(f"[prompt2render] {result.get('detail')}")

    if not result.get("replayed"):
        sys.exit(
            f"[prompt2render] replay {a.slug} scene {stem}: render failed — "
            f"{result.get('render_error')}"
        )


def _load_context_for_selfcheck(project_dir):
    """Best-effort SceneContext reconstruction from on-disk artifacts alone.

    Not a general-purpose project loader -- SceneContext is not persisted
    (a known, documented limitation; see revision_history.seed_from_context's
    docstring), and building a full one would mean re-deriving scene_plan,
    narration, and every artifact exactly as the real plugins do. This is
    scoped to precisely what harness/selfcheck.py's checks read: code
    artifacts (existence + revision, from revisions.json), render artifacts
    (manifest, from build/scenes/<stem>/manifest.json), and scene_versions.
    """
    from prompt2render.harness.context import CodeArtifact, RenderArtifact, SceneContext
    from prompt2render.harness.revision_history import load_revision_history

    ctx = SceneContext(project_dir=project_dir)
    history = load_revision_history(project_dir)

    for stem, scene in history.get("scenes", {}).items():
        revision = int(scene.get("current", 0) or 0)

        if revision <= 0:
            continue

        ctx.scene_versions[stem] = revision

        for code_dir in ("build/scenes", "build/manim"):
            candidate = project_dir / code_dir / f"scene_{stem}.py"

            if candidate.exists():
                ctx.code_artifacts[stem] = CodeArtifact(
                    stem=stem, path=candidate, generated=True,
                    accepted=(revision == int(scene.get("accepted", 0) or 0)),
                    revision=revision,
                )
                break

        manifest_path = project_dir / "build" / "scenes" / stem / "manifest.json"

        if manifest_path.exists():
            try:
                import json as _json
                manifest = _json.loads(manifest_path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                manifest = []

            ctx.render_artifacts[stem] = RenderArtifact(
                stem=stem,
                outdir=manifest_path.parent,
                manifest=manifest if isinstance(manifest, list) else [],
                source_revision=revision,
            )

    return ctx


def cmd_harness_check(a):
    """Run the harness self-check standalone against a project's current
    on-disk state (P1-3), without re-running the pipeline.
    """
    from prompt2render.harness.selfcheck import run_self_check

    d, _ = _load(a.slug)
    ctx = _load_context_for_selfcheck(d)
    findings = run_self_check(ctx)

    if not findings:
        cfg.say(f"harness-check {a.slug}: consistent -- no findings")
        return

    blocking = [f for f in findings if f.get("severity") == "BLOCKING"]

    for finding in findings:
        marker = "FAIL" if finding.get("severity") == "BLOCKING" else "WARN"
        print(f"[{marker}] {finding.get('stem')}: {finding.get('detail')}")

    if blocking:
        sys.exit(
            f"[prompt2render] harness-check {a.slug}: {len(blocking)} "
            f"blocking inconsistency(ies)"
        )


def cmd_report(a):
    """Produce the experiment summary report (section 19) for a project.

    Reads ``build/harness/experiment_summary.json`` if already produced by a
    prior ``harness`` run, otherwise builds it on the fly from the current
    on-disk state (check_results from self_correction_report, repair decisions
    from repair_log, etc.) and writes it. Never requires a live LLM or render.
    """
    import json as _json
    from pathlib import Path as _Path

    d, _ = _load(a.slug)
    # Try to build from live context if harness was just run, otherwise fall back to persisted files
    summary_path = d / "build" / "harness" / "experiment_summary.json"
    if summary_path.exists() and not getattr(a, "rebuild", False):
        try:
            data = _json.loads(summary_path.read_text(encoding="utf-8"))
            print(_json.dumps(data, ensure_ascii=False, indent=2))
            if getattr(a, "json", False):
                return
            # Also print human-readable summary
            print(f"\nExperiment summary for {a.slug}:")
            for k in ["total_scenes", "successful_scenes", "failed_scenes", "blocking_findings", "warnings", "repair_attempts", "accepted_repairs", "rejected_repairs", "regression_rejections", "verification_unavailable_events", "render_failures", "mean_repair_cycles", "median_repair_cycles", "repair_success_rate", "regression_rate", "mean_temporal_error", "mean_layout_score", "mean_semantic_score", "mean_pedagogical_score", "render_time", "verification_time", "inference_cost", "final_pass"]:
                print(f"  {k}: {data.get(k)}")
            return
        except Exception:
            pass

    # Fallback: reconstruct minimal ctx from on-disk artifacts
    ctx = _load_context_for_selfcheck(d)
    # Also load check_results from self_correction_report if available
    sc_path = d / "out" / "self_correction_report.json"
    if sc_path.exists():
        try:
            sc = _json.loads(sc_path.read_text(encoding="utf-8"))
            ctx.check_results = sc.get("verification_results", {}) or ctx.check_results
        except Exception:
            pass
    # Load decisions from repair_log.jsonl
    decisions = []
    repair_log = d / "build" / "harness" / "repair_log.jsonl"
    if repair_log.exists():
        try:
            for line in repair_log.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    decisions.append(_json.loads(line))
                except Exception:
                    continue
        except Exception:
            pass
    from prompt2render.harness.experiment_summary import build_experiment_summary, write_experiment_summary
    log_path = d / "build" / "harness" / "log.jsonl"
    summary = build_experiment_summary(ctx, decisions, log_path=log_path)
    # Also write it
    try:
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        summary_path.write_text(_json.dumps(summary, indent=2, sort_keys=True), encoding="utf-8")
    except Exception:
        pass
    print(_json.dumps(summary, ensure_ascii=False, indent=2))


def cmd_auto(a):
    """script.md -> script.md, if it doesn't exist yet -> final.mp4, unattended.

    `new --ai` + `draft` + `build`, chained: a topic and a slug in, a checked
    final.mp4 out, with no manual pause to read the narration first. That is
    a real trade against this project's default stance (see `draft.py`,
    `outline.py`, README) that narration should get a human read before it is
    voiced -- opted into here because the caller asked for exactly that.
    """
    if getattr(a, "manim", False) and not getattr(a, "harness", False):
        import os
        os.environ["P2R_RENDERER"] = "manim"
        os.environ["P2R_MANIM"] = "1"
    from prompt2render import draft, outline
    raw_slug = a.slug
    slug = cfg.slugify(raw_slug)
    if slug != raw_slug:
        cfg.say(f"normalized slug: '{raw_slug}' -> '{slug}'")
        a.slug = slug
    d = cfg.PROJECTS / a.slug
    target_lang = (getattr(a, "lang", None) or "en").strip().lower()
    if (d / "script.md").is_file():
        cfg.say(f"project {d} already exists — using its current script.md")
    elif target_lang != "en":
        from prompt2render.multilingual import MultilingualPipeline
        default_title = a.title or raw_slug.replace("-", " ").strip().title()
        MultilingualPipeline.execute_pipeline(
            prompt=default_title,
            target_lang=target_lang,
            slug=a.slug,
            duration_minutes=float(a.minutes or 3.0),
        )
        cfg.say(f"scaffolded multilingual ({target_lang}) project {d}")
    else:
        default_title = a.title or raw_slug.replace("-", " ").strip().title()
        seed = default_title
        out = outline.generate(seed, seed, "undergraduate computer science",
                               minutes=a.minutes, sections=a.sections,
                               fixed_title=bool(a.title))
        title = a.title or out["title"]
        d = project.new_project_from_sections(a.slug, title, out["sections"],
                                              minutes=a.minutes, topic=out["topic"])
        cfg.say(f"scaffolded {d} with an AI-suggested outline")
    dialogue = getattr(a, "dialogue", False)
    speakers = _parse_speakers(getattr(a, "speakers", None))
    if target_lang == "en" or dialogue or a.redraft:
        draft.draft(d, force=a.redraft, dialogue=dialogue, speakers=speakers)
    cfg.warn("narration above was AI-drafted and is about to be voiced and "
             "shipped with no human read -- that's what `auto` means. If "
             "this goes out close to as-is, set the synthetic-content "
             "disclosure in YouTube Studio (see out/upload.md's checklist).")
    if getattr(a, "harness", False):
        cmd_harness(a)
    else:
        d, s = _load(a.slug)
        sys.exit(_run_pipeline(d, s, a))


# ---------------------------------------------------------- escape hatches --

def cmd_import(a):
    from prompt2render import visuals
    d, _ = _load(a.slug)
    visuals.import_sections(d, Path(a.src).expanduser().resolve())


def cmd_placeholders(a):
    from prompt2render import visuals
    d, s = _load(a.slug)
    for sec in s.sections:
        p = d / "sections" / f"{sec.stem}.mp4"
        # A truncated clip from an interrupted render is worse than no clip:
        # it exists, so it gets skipped, and then breaks concat much later.
        if not p.exists() or p.stat().st_size < 1024:
            cfg.say(f"placeholder for section {sec.stem}")
            visuals.stock_card(d, sec.index, sec.title)


def cmd_manim(a):
    from prompt2render import visuals
    d, s = _load(a.slug)
    visuals.manim_scene(d, s, Path(a.pyfile).expanduser().resolve(),
                        a.scene, a.index)


def cmd_assemble(a):
    from prompt2render import assemble as asm
    from prompt2render import publish
    d, s = _load(a.slug)
    asm.assemble(d, s, burn_captions=a.burn)
    publish.build_packet(d, s)


def cmd_publish(a):
    from prompt2render import publish, voice
    d, s = _load(a.slug)
    try:
        amap = voice.audio_map(d)
        for sec in s.sections:
            o = amap["sections"][sec.stem]
            sec.start, sec.dur = o["start"], o["dur"]
    except SystemExit:
        cfg.warn("no audio map — chapter times will be zero")
    print(f"\nwrote {publish.build_packet(d, s)}\n")


def cmd_watermark(a):
    """Prewarm the cached 'Ishfaq Nazir X Prompt2Render' outro or apply it to a project/video."""
    from prompt2render import watermark

    force = bool(getattr(a, "force", False))
    duration_s = float(getattr(a, "duration", watermark.OUTRO_DURATION_S) or watermark.OUTRO_DURATION_S)
    target = getattr(a, "target", None)

    if not target or getattr(a, "prewarm", False):
        res = watermark.prewarm_standard_watermarks(duration_s=duration_s, force=force)
        for label, info in res.items():
            cfg.say(
                f"watermark cache [{label}]: {info['muxed_mp4']} "
                f"(cache_hit={info['cache_hit']}, preview={info['preview_png']})"
            )
        if not target:
            return

    cand_path = Path(target)
    if cand_path.is_file() and cand_path.suffix.lower() == ".mp4":
        out = watermark.apply_outro_watermark(cand_path, duration_s=duration_s, force=force)
        cfg.say(f"watermark result: {out}")
        return

    d, _ = _load(target)
    final_mp4 = d / "out" / "final.mp4"
    out = watermark.apply_outro_watermark(final_mp4, proj=d, duration_s=duration_s, force=force)
    cfg.say(f"watermark result for {target}: {out}")


def cmd_reel(a):
    """Build a 30-to-60-second 9:16 vertical Reel / YouTube Short with 3D FEA & Motion Canvas."""
    from prompt2render import reels

    res = reels.build_reel(
        slug=a.slug,
        title=getattr(a, "title", None),
        platform=getattr(a, "platform", "both") or "both",
        seconds=float(getattr(a, "seconds", 48.0) or 48.0),
        sections=int(getattr(a, "sections", 4) or 4),
        engine=getattr(a, "engine", "hybrid") or "hybrid",
        voice_name=getattr(a, "voice", "am_eric") or "am_eric",
        speed=float(getattr(a, "speed", 1.06) or 1.06),
        burn_captions=bool(getattr(a, "burn", False)),
        force=bool(getattr(a, "force", False)),
    )
    sys.exit(0 if res.get("qc_code", 0) == 0 else res.get("qc_code", 1))


def cmd_animate(a):
    sys.exit(
        "[prompt2render] `animate` is retired.\n"
        "      The Code2Video path rendered at 480p15, could not run its own\n"
        "      layout critic on a Gemini key, and produced clips with no cue\n"
        "      structure — which is what forced the hold-last-frame sync hack.\n"
        "      Use `prompt2render scenes` instead. See docs/RETIRED.md.")


# -------------------------------------------------------------------- cli ---

def main() -> None:
    cfg.load_env()
    p = argparse.ArgumentParser(
        prog="prompt2render", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help_):
        sp = sub.add_parser(name, help=help_)
        sp.set_defaults(fn=fn)
        return sp

    n = add("new", cmd_new, "scaffold a new video project")
    n.add_argument("slug"); n.add_argument("--title")
    n.add_argument("--minutes", type=float,
                   help="target length; scales the number of body sections "
                        "(default 10 min = 6 sections, the old fixed template)")
    n.add_argument("--sections", type=int,
                   help="exact section count instead of deriving it from "
                        "--minutes")
    n.add_argument("--ai", action="store_true",
                   help="ask Gemini to propose section count/titles/ANIM "
                        "briefs for this specific topic, instead of the "
                        "fixed generic arc (needs GEMINI_API_KEY; narration "
                        "is still left as a placeholder either way)")
    n.add_argument("--aspect", choices=["16:9", "9:16", "1:1", "portrait", "landscape", "shorts", "reel", "reels", "square"],
                   default="16:9", help="Video aspect ratio profile (default 16:9; 9:16 for vertical reels/shorts)")
    n.add_argument("--dialogue", action="store_true",
                   help="scaffold script with pedagogical teacher-student dialogue template")
    n.add_argument("--speakers", default=None,
                   help="comma-separated speaker=voice pairs, e.g. 'Teacher=af_heart,Student=am_adam'")

    dr = add("draft", cmd_draft, "ask Gemini to draft narration for script.md")
    dr.add_argument("slug")
    dr.add_argument("--force", action="store_true",
                    help="overwrite sections that already have real narration")
    dr.add_argument("--dialogue", action="store_true",
                    help="draft narration as pedagogical conversational dialogue between speakers")
    dr.add_argument("--speakers", default=None,
                    help="comma-separated speaker=voice pairs, e.g. 'Teacher=af_heart,Student=am_adam'")

    dc = add("doctor", cmd_doctor,
             "check the environment before you spend an hour")
    dc.add_argument("--render-test", action="store_true", dest="render_test",
                    help="also render a real Manim smoke scene and verify it "
                         "is 1920x1080 at 30 fps (slower; needs manim)")

    m = add("models", cmd_models, "download the models `voice`/`align` need")
    m.add_argument("--asr", default="base.en",
                   help="tiny.en | base.en | small.en")
    m.add_argument("--vad", action="store_true")
    m.add_argument("--kokoro", action="store_true",
                   help="the TTS voice weights (~350 MB, one time)")
    m.add_argument("--kokoro-int8", action="store_true", dest="kokoro_int8",
                   help="~92 MB instead of ~326 MB, small quality cost")
    m.add_argument("--force", action="store_true")

    add("voices", cmd_voices, "list the available kokoro voices")
    add("languages", cmd_languages, "list supported multilingual languages and scripts")

    ml_cmd = add("multilingual", cmd_multilingual, "generate multilingual educational video from prompt")
    ml_cmd.add_argument("prompt", help="educational topic or prompt in any language")
    ml_cmd.add_argument("--lang", default="en", help="target video language (en, hi, ur, ar, ks)")
    ml_cmd.add_argument("--script", default=None, help="target script (e.g. Arab or Deva for Kashmiri)")
    ml_cmd.add_argument("--input-lang", dest="input_lang", default=None, help="input prompt language (auto-detected if omitted)")
    ml_cmd.add_argument("--slug", default=None, help="project slug name")
    ml_cmd.add_argument("--minutes", type=float, default=2.0, help="duration in minutes")
    ml_cmd.add_argument("--no-narration", action="store_true", help="disable narration audio")
    ml_cmd.add_argument("--no-subtitles", action="store_true", help="disable subtitles")

    sv = add("serve", cmd_serve, "start the local web dashboard")
    sv.add_argument("--host", default="127.0.0.1",
                    help="127.0.0.1 is local-only (default) — 0.0.0.0 exposes "
                         "unauthenticated pipeline/Gemini triggers to your LAN")
    sv.add_argument("--port", type=int, default=8787)
    sv.add_argument("--reload", action="store_true")

    # --- stages -------------------------------------------------------------
    v = add("voice", cmd_voice, "synthesise and master the narration")
    v.add_argument("slug")
    v.add_argument("--backend", choices=["kokoro", "edge", "own"])
    v.add_argument("--voice"); v.add_argument("--speed", type=float)
    v.add_argument("--lufs", type=float)
    v.add_argument("--audio-profile", choices=["tts", "voice"], dest="audio_profile")
    v.add_argument("--pause-sentence", type=int, dest="pause_sentence")
    v.add_argument("--pause-paragraph", type=int, dest="pause_paragraph")
    v.add_argument("--only", help="section stem, e.g. 03")
    v.add_argument("--force", action="store_true")
    
    hr = add("harness", cmd_harness, "run the full harness pipeline (evaluation & repair)")
    hr.add_argument("slug")
    hr.add_argument("--config", help="path to harness config.yaml")

    ab = add("ablation", cmd_ablation,
             "Stage 5 Phase A: 4-condition detection-only ablation matrix "
             "(verifier_spatial x verifier_lifecycle on/off)")
    ab.add_argument("slug")
    ab.add_argument("--config", help="path to harness config.yaml")
    ab.add_argument("--out", help="output JSON path (default: "
                                   "<project>/build/harness/ablation_results.json)")

    ev = add("events", cmd_events,
             "inspect build/harness/events.jsonl (the durable per-scene "
             "build event log)")
    ev.add_argument("slug")
    ev.add_argument("--scene", help="filter to one scene stem, e.g. 07")
    ev.add_argument("--type", help="filter to one event_type, e.g. scene.rollback")
    ev.add_argument("--limit", type=int, help="keep only the last N matching events")
    ev.add_argument("--json", action="store_true", help="print raw JSON records")

    sh = add("scene-history", cmd_scene_history,
             "print one scene's persisted revision history "
             "(build/harness/revisions.json)")
    sh.add_argument("slug")
    sh.add_argument("--section", type=int, required=True, help="section number, e.g. 7")

    vf = add("verify", cmd_verify,
             "deterministically verify one scene's current artifacts "
             "(preflight + report + evidence; no LLM)")
    vf.add_argument("slug")
    vf.add_argument("--section", type=int, required=True, help="section number, e.g. 7")

    rv = add("repair", cmd_repair,
             "run one regression-safe repair cycle for one scene "
             "(generate candidate -> render -> re-verify -> accept or rollback)")
    rv.add_argument("slug")
    rv.add_argument("--section", type=int, required=True, help="section number, e.g. 7")
    rv.add_argument("--manim", action="store_true",
                    help="repair through the Manim backend instead of SceneKit")
    rv.add_argument("--config", help="path to harness config.yaml")
    rv.add_argument("--dry-run", action="store_true", dest="dry_run",
                    help="evaluate the candidate but never commit it")

    vs = add("revisions", cmd_revisions,
             "print one scene's persisted revision history (alias of "
             "scene-history)")
    vs.add_argument("slug")
    vs.add_argument("--section", type=int, required=True, help="section number, e.g. 7")

    rb = add("rollback", cmd_rollback,
             "restore an archived revision as the accepted scene")
    rb.add_argument("slug")
    rb.add_argument("--section", type=int, required=True, help="section number, e.g. 7")
    rb.add_argument("--revision", type=int, required=True,
                    help="archived revision number to restore")

    py = add("replay", cmd_replay,
             "deterministically re-render and re-verify one scene (no LLM)")
    py.add_argument("slug")
    py.add_argument("--section", type=int, required=True, help="section number, e.g. 7")

    hc = add("harness-check", cmd_harness_check,
             "run the harness self-check against a project's current "
             "on-disk state, without re-running the pipeline")
    hc.add_argument("slug")

    rp = add("report", cmd_report,
             "print the experiment summary (section 19: total scenes, repair rates, scores, timings)")
    rp.add_argument("slug")
    rp.add_argument("--json", action="store_true", help="only print JSON")
    rp.add_argument("--rebuild", action="store_true", help="rebuild the summary from on-disk state instead of using the cached file")

    al = add("align", cmd_align, "force-align the narration to word level")
    al.add_argument("slug"); al.add_argument("--only")
    al.add_argument("--force", action="store_true")
    al.add_argument("--no-asr", action="store_true", dest="no_asr",
                    help="skip whisper; use the exact synthesis timings only")
    al.add_argument("--asr-jobs", type=int, default=None, dest="asr_jobs",
                    help="transcribe this many chunks of the programme at "
                         "once, split on section joins (default 1, or "
                         "$P2R_ASR_JOBS). The slowest local step in a build; "
                         "raising this trades a little cross-section context "
                         "for close to linear wall-clock")

    sc = add("scenes", cmd_scenes, "storyboard each section with the model")
    sc.add_argument("slug"); sc.add_argument("--section", type=int)
    sc.add_argument("--retries", type=int, default=0,
                    help="positive N caps total attempts at N+1; default 0 continues "
                         "until validation passes; set $P2R_MAX_SCENE_ATTEMPTS>0 for a cap")
    sc.add_argument("--jobs", type=int, default=None,
                    help="storyboard this many sections concurrently "
                         "(default 3, or $P2R_SCENE_JOBS; lower it if the "
                         "free tier starts returning 429s)")

    st = add("stills", cmd_stills, "render the scene modules to PNG")
    st.add_argument("slug"); st.add_argument("--section", type=int)
    st.add_argument("--check", action="store_true", help="audit without writing")
    st.add_argument("--force", action="store_true",
                    help="re-render even where the stills are already current")
    st.add_argument("--jobs", type=int, default=None,
                    help="render this many sections concurrently "
                         "(default: one per core up to 4, or $P2R_STILLS_JOBS)")

    pl = add("plan", cmd_plan, "decide when every still appears")
    pl.add_argument("slug")
    pl.add_argument("--motion", choices=["none", "dissolve", "dissolve+reveal"])
    pl.add_argument("--lead-ms", type=int, dest="lead_ms")

    en = add("encode", cmd_encode, "render the clips (resumable)")
    en.add_argument("slug")
    en.add_argument("--limit", type=int, default=10)
    en.add_argument("--all", action="store_true")
    en.add_argument("--preview", action="store_true", help="fast nvenc pass")
    en.add_argument("--jobs", type=int, default=None,
                    help="encode this many clips concurrently (default 1, or "
                         "3 on NVENC; $P2R_ENCODE_JOBS overrides). Each clip "
                         "is its own ffmpeg process, so this can never change "
                         "the bitstream — time it and keep what is faster")

    fi = add("finish", cmd_finish, "concat, mux, caption, chapter")
    fi.add_argument("slug"); fi.add_argument("--burn", action="store_true")
    fi.add_argument("--style", choices=["srt", "ass"], default="srt")

    ck = add("check", cmd_check, "run the quality gates")
    ck.add_argument("slug"); ck.add_argument("--strict", action="store_true")

    def add_pipeline_args(sp):
        """--motion/--speed/.../--scene-jobs: the flags `_run_pipeline` reads,
        shared between `build` (script.md already written) and `auto`."""
        sp.add_argument("--motion", choices=["none", "dissolve", "dissolve+reveal"])
        sp.add_argument("--speed", type=float); sp.add_argument("--voice")
        sp.add_argument("--lufs", type=float)
        sp.add_argument("--burn", action="store_true")
        sp.add_argument("--strict", action="store_true")
        sp.add_argument("--jobs", type=int, default=None,
                        help="parallel encode workers (default 1, or 3 on "
                             "NVENC, or $P2R_ENCODE_JOBS)")
        sp.add_argument("--scene-jobs", type=int, default=None, dest="scene_jobs",
                        help="parallel storyboard calls (default 3, "
                             "or $P2R_SCENE_JOBS)")
        sp.add_argument("--harness", action="store_true", 
                        help="route the build through the new harness layer (evaluation & repair)")
        sp.add_argument("--manim", action="store_true",
                        help="experimental: use Manim to generate scenes instead of scenekit")
        sp.add_argument("--aspect", choices=["16:9", "9:16", "1:1", "portrait", "landscape", "shorts", "reel", "reels", "square"],
                        default=None, help="override video aspect ratio (16:9, 9:16, 1:1)")
        sp.add_argument("--hitl-mode", dest="hitl_mode",
                        choices=["autonomous", "human_on_failure", "human_approval"],
                        default="autonomous",
                        help="Tier 4 HITL mode over the same hitl_feedback.json contract: "
                             "autonomous (default, today's behaviour), human_on_failure "
                             "(drafts hitl_review_needed.json on a hard gate failure instead "
                             "of just exiting), human_approval (blocks generator_publish "
                             "until every section has an explicit hitl_feedback.json accept)")

    bd = add("build", cmd_build, "voice -> align -> scenes -> ... -> check")
    bd.add_argument("slug")
    bd.add_argument("--config", help="path to harness config.yaml")
    add_pipeline_args(bd)

    au = add("auto", cmd_auto,
            "new --ai -> draft -> build, unattended: topic in, checked video out")
    au.add_argument("slug")
    au.add_argument("--title")
    au.add_argument("--minutes", type=float,
                    help="target length for a fresh project (default 10 "
                         "min = 6 sections); ignored if the project already "
                         "exists")
    au.add_argument("--sections", type=int,
                    help="exact section count for a fresh project instead "
                         "of deriving it from --minutes")
    au.add_argument("--redraft", action="store_true",
                    help="redraft every section's narration even if it's "
                         "already written, not just the placeholders")
    au.add_argument("--dialogue", action="store_true",
                    help="draft narration as pedagogical conversational dialogue between speakers")
    au.add_argument("--speakers", default=None,
                    help="comma-separated speaker=voice pairs, e.g. 'Teacher=af_heart,Student=am_adam'")
    au.add_argument("--lang", default="en",
                    help="target language (en, hi, ur, ks, ar)")
    add_pipeline_args(au)

    def _add_reel_subparser(cmd_name: str, help_text: str):
        rl = add(cmd_name, cmd_reel, help_text)
        rl.add_argument("slug", help="project slug or topic, e.g. beam-vs-column-reel")
        rl.add_argument("--title", default=None, help="custom display title for the 9:16 reel")
        rl.add_argument("--platform", choices=["both", "instagram", "youtube"], default="both",
                        help="target vertical short-form platform (both, instagram, youtube)")
        rl.add_argument("--seconds", type=float, default=48.0,
                        help="target duration in seconds (clamped to 30-60s; default 48s)")
        rl.add_argument("--sections", type=int, default=4,
                        help="number of concise beats/sections (3 to 5; default 4)")
        rl.add_argument("--engine", choices=["hybrid", "diorama", "pyvista", "manim_3d", "blender", "threejs"],
                        default="hybrid",
                        help="3D/2D visualization stack (default: hybrid = PyVista VTK 3D + Diorama + 2D Motion Canvas + Blender/Three.js bridges)")
        rl.add_argument("--voice", default="am_eric", help="Kokoro voice ID (default: am_eric)")
        rl.add_argument("--speed", type=float, default=1.06, help="speech speed multiplier (default: 1.06)")
        rl.add_argument("--burn", action="store_true", help="also burn extra ASS subtitles")
        rl.add_argument("--force", action="store_true", help="force re-synthesis and re-render of all beats")
        return rl

    _add_reel_subparser("reel", "build a 30-60s 9:16 vertical 3D Reel for Instagram Reels & YouTube Shorts")
    _add_reel_subparser("reels", "alias of `reel`: build a 30-60s 9:16 vertical 3D Reel for Instagram & YouTube")
    _add_reel_subparser("shorts", "alias of `reel`: build a 30-60s 9:16 vertical 3D YouTube Short & Instagram Reel")

    wm = add("watermark", cmd_watermark,
             "prewarm or apply the cached 'Ishfaq Nazir X Prompt2Render' cinematic outro watermark")
    wm.add_argument("target", nargs="?", default=None,
                    help="optional project slug or .mp4 path to watermark (omit to prewarm 16:9 and 9:16 cache)")
    wm.add_argument("--prewarm", action="store_true",
                    help="pre-render and cache both 16:9 (1920x1080) and 9:16 (1080x1920) watermark outros")
    wm.add_argument("--duration", type=float, default=2.8,
                    help="outro duration in seconds (default: 2.8s)")
    wm.add_argument("--force", action="store_true",
                    help="force re-rendering of cached outro or re-applying to video")

    # --- escape hatches -----------------------------------------------------
    im = add("import", cmd_import, "import section clips from a folder")
    im.add_argument("slug"); im.add_argument("src")

    ph = add("placeholders", cmd_placeholders, "title cards for missing sections")
    ph.add_argument("slug")

    mn = add("manim", cmd_manim, "render one hand-authored Manim scene")
    mn.add_argument("slug"); mn.add_argument("pyfile"); mn.add_argument("scene")
    mn.add_argument("index", type=int)

    ab = add("assemble", cmd_assemble, "legacy sync path, for imported clips")
    ab.add_argument("slug"); ab.add_argument("--burn", action="store_true")

    pb = add("publish", cmd_publish, "write the upload packet")
    pb.add_argument("slug")

    an = add("animate", cmd_animate, "(retired — use `scenes`)")
    an.add_argument("slug", nargs="?")

    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
            sys.stderr.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    a = p.parse_args()
    try:
        a.fn(a)
    except KeyboardInterrupt:
        sys.exit("\n[prompt2render] interrupted")
    except SystemExit:
        raise
    except Exception as exc:
        sys.exit(f"[prompt2render] {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()