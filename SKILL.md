---
name: ai-video-studio
description: End-to-end AI video production and prompt-engineering workflow for single clips (10-30s) and multi-shot videos (60s+). Use when the user asks to write or refine realistic/UGC/cinematic video prompts (Muse Video 2, Veo, Seedance, Kling, Wan, etc.), decompose a reference video into a replica prompt pack, keep character continuity across shots, stitch multi-segment clips, or run automated video QA and targeted rework.
---

# ai-video-studio

A pragmatic, model-agnostic workflow for producing realistic AI videos without "AI slop" or uncontrolled character drift. It fuses static-first continuity discipline, concrete physical prompting, deterministic local QA, and low-cost editorial stitching.

## When to Use

- Writing UGC, documentary, product-ad, or cinematic video prompts (especially 10-30s native-audio clips).
- Planning or executing a 60s+ multi-shot video with consistent characters, wardrobe, and props.
- Deconstructing a reference video into measurable timing, camera, and prompt instructions.
- Reviewing generated clips for duration drift, unwanted audio/BGM, face drift, or seam jumps.
- Running targeted rework on specific failing shots instead of regenerating the whole project.

## Core Principles

1. **Physical instructions beat adjectives.** Replace vague praise ("cinematic", "stunning") with measurable camera, lighting, timing, and human-kinematic cues (e.g., gaze moves first, camera lags slightly behind).
2. **Static before motion.** Lock identity, framing, lighting, and screen direction with cheap still frames before spending video credits. Many APIs reject simultaneous first-frame and character-reference inputs; animating approved stills avoids that mutex.
3. **Verbatim identity locks.** Paste the exact same `Locked Identity Block` into every shot. Rewording descriptions is the primary driver of face drift.
4. **Decouple audio and video deliberately.** Decide upfront between native synced dialogue (budget about 2 words/second) or a `COMPLETELY SILENT` video track for post-production music/VO.
5. **Respect honest model limits.** Frame snapshots (`resume_from_snapshot_id`) do not guarantee face-locking in group shots or complex cuts. Keep non-ASCII filenames out of uploads, and never auto-retry permission errors (`403 video_not_available`).
6. **Deterministic QA first, human eyes last.** Use scripts for duration, silence, and contact sheets. Always hand off motion smoothness, lip-sync, accent, and micro-expression judgment to the human reviewer.

## Workflow (6 Steps)

### Step 1: Lock Boundaries and Spec

Before writing any prompt, confirm these 4 items:

- **Target format**: Aspect ratio (`9:16`, `16:9`, `21:9`), total runtime, and register (candid documentary, found footage, UGC selfie, or feature film).
- **Audio mode**: Native synced dialogue vs. completely silent track for post-production audio.
- **Continuity expectation**: Single-person close-up vs. multi-character dialogue (route strict face-lock requirements to multi-reference tools or LoRA/FaceID rather than assuming single-model text/snapshot continuity).
- **Explicit clip durations**: Always state exact target seconds in every prompt so models do not silently compress beats down to default 10s.

### Step 2: Build Canon Assets and Setup Frames

1. Create or pick one approved **canon frame** (distinctive, unretouched features beat generic "pretty" faces) plus optional turnaround/product views.
2. Save all reference files with **pure ASCII filenames** (e.g., `hero_canon.png`, `prod_ref.png`) to avoid upstream `HTTP 400` upload failures.
3. Draft the **Locked Identity Block** (age, face geometry, hair, wardrobe fabric + hex color anchor, signature marks/props). Freeze it. Do not paraphrase it later.
4. Generate cheap **Setup Frames (stills)** for each shot before animating. Apply the casting iron rule: *reject any sharper image that looks less like the same person.*

### Step 3: Decompose Beats and Draft Prompts

For videos longer than one native clip (e.g., 60s), split into **6-8 focused shots of 6-10s each** (reserve 15-20s only for continuous emotional/interview beats).

- Draft each shot using the templates in `references/prompt-templates.md`.
- Keep `Identity Block` verbatim across shots; modify only `Scene & Action Block`.
- Give subjects an ongoing physical task (hands busy), include natural imperfections and camera lag, and budget dialogue at about **2 words/second**.
- If using native dialogue, add `Say each quoted line just ONCE in its allotted interval, in order` and reserve the **final 3 seconds wordless** for reaction and ambient sound.
- Add shot-specific negative constraints (no passersby looking at camera, no captions/UI/logos, no unwanted BGM, exact real-world size for small products).
- If the user asks to review/finalize prompts before generation, present the exact final prompts and do not silently rewrite or "polish" them afterward.

### Step 4: Generate in Small Batches and Track Cost

1. Pass image references **before** text prompts (`image -> text` order).
2. Run 1-2 exploratory takes per shot first instead of blind bulk retries.
3. Log every attempt in a compact ledger: `shot_id | model | duration_target | attempts | pass_at_1 | cost | notes`.
4. Separate hard blocks (`403 video_not_available` -> stop, do not retry with tweaked params) from transient load (`model_overloaded` -> retry later).

### Step 5: Run Deterministic QA Before Human Review

Run the local QA script on generated clips (requires `ffmpeg` and `ffprobe`):

```bash
python3 scripts/qa_contact_sheet.py --clips shots/ --canon refs/hero_canon.png --out qa_out/ --silent-shots S02,S05
```

Check the generated report and contact sheet for:

- **Spec match**: Actual duration, resolution, and FPS match the edit plan.
- **Silent check**: Designated silent clips contain no stray speech or music spikes (`volumedetect`).
- **Drift audit**: Compare middle/late frames of every shot side-by-side against `hero_canon.png` (slot 1). Flag face/wardrobe drift or 180-degree axis flips.
- **Optional upgrades**: If local Whisper or face-embedding libraries are available, transcribe dialogue clips to catch repeated/dropped lines and score cosine similarity against the canon frame.

Explicitly list **human final-review items**: motion jitter, physical clipping, lip-sync timing, vocal tone/accent, and emotional pacing.

### Step 6: Targeted Rework and Editorial Stitching

1. **Triage fixes by cost** (lowest cost first):
   - **0-cost trim**: If only the last 0.5-1s breaks, trim it in edit.
   - **Targeted rework**: If a specific second drifts (e.g., camera pushes in at 4s), edit only the 1-2 sentences controlling that beat. Do not rewrite working blocks.
   - **Full regen**: Only when identity, physics, or audio fails throughout the shot.
2. **Stitch like film, not raw concat**:
   - Match basic color temperature/exposure across adjacent segments.
   - Apply `0.2-0.5s` audio crossfades at cuts.
   - Lay one continuous **Room Tone** ambient bed across the full timeline to hide segment seams.

## Reference Files

- `references/prompt-templates.md`: Copy-paste templates for Locked Identity Block, 5-block UGC/realism, silent-layer video, video-edit isolation, and negative constraint bank.
- `references/qa-and-pitfalls.md`: Common failure modes with exact fixes, reference-video replica checklist, cost/pass@1 ledger template, and Room Tone stitching commands.
- `scripts/qa_contact_sheet.py`: Local `ffprobe`/`ffmpeg` script to verify clip specs, detect unexpected audio in silent tracks, and build a canon-anchored contact sheet.
