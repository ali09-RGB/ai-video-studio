# QA Checklist, Common Pitfalls, and Post-Stitching Guide

## 1. Common Failure Modes and Exact Fixes

| Failure Mode | Likely Cause | Fix |
| --- | --- | --- |
| Clip compressed to 10s | Duration not written explicitly in prompt | Write exact target seconds in `[FORMAT]` and timestamp beats continuously from `0.00s` to end |
| Dialogue repeats at end of clip | Spare seconds left unguided after last line | Add `Say each quoted line just ONCE in its allotted interval, in order` + `Leave any spare time to location noise, no repeated dialogue` |
| Unwanted BGM / narration | Audio rules left implicit | Explicitly state `No voiceover, no music` (or `COMPLETELY SILENT` block for post-scored clips) |
| Upstream `HTTP 400` on upload | Non-ASCII (e.g., Chinese) reference filename | Rename all reference images to pure ASCII (`hero_canon.png`, `shot01_setup.png`) |
| `403 video_not_available` | Region or account restriction | Stop immediately; do not burn attempts tweaking prompts. Switch account/endpoint |
| `model_overloaded` | Transient upstream load | Retry later with the exact same final prompt |
| Veo API `Image and reference images cannot be both set` | Simultaneous first-frame + reference-image args | Generate an approved static Setup Frame first, then run pure image-to-video (one action, 5-10s) |
| Face drifts across chained 30s segments | Relying on `snapshot` as a face lock | Treat `snapshot != face lock`. Use shorter independent clips anchored on approved still frames, or switch strict face-lock jobs to multi-reference/LoRA tools |
| Stiff, posed acting | Subjects have no task to perform | Give hands an active physical task and open mid-action |
| Plastic/over-smoothed skin | Generic "beautiful/cinematic" wording | Replace with unretouched texture words, ordinary available light, slight shadow grain |
| Small product scales way too large | Missing real-world scale anchor | Describe size relative to body part (e.g., width of nose bridge, fits between thumb and forefinger) |
| Bystanders stare into lens | Unconstrained crowd behavior | Explicitly add `passersby ignore the camera and do not look at the lens` |

## 2. Reference-Video Replica Checklist (Pre-Prompting)

When replicating an existing viral/reference clip:

1. Measure specs with `ffprobe` (duration, resolution, FPS, aspect ratio).
2. Extract contact frames (2fps) and identify hard cut timestamps and audio BPM.
3. Overlay a 10% grid on key frames to read head/eye/shoulder positions and separate camera movement from subject movement.
4. Pick prompt density by framing:
   - Close-up / selfie / micro-expression: detailed physiological beats (gaze, blinks, breathing, exposure lag).
   - Full-body / dance / fast multi-cut: crisp action verbs and exact beat timestamps.
5. Check whether frame 0 has watermarks, stickers, blink, or black fade. If dirty, generate a clean English first-frame image first.

## 3. Experiment and Cost Ledger (`ledger.csv`)

Track real reliability instead of cherry-picking winners:

```csv
shot_id,model,aspect,target_sec,actual_sec,attempts,pass_at_1,cost_usd,qa_status,notes
S01,muse-video-2,9:16,8,8.0,1,yes,0.32,ready,clean motion and light
S02,muse-video-2,9:16,10,10.0,3,no,0.96,post_fix,trim last 0.8s slight hand warp
```

## 4. Low-Cost Post-Stitching (Better Than Raw Concat)

After clips pass QA, avoid bare hard-concat seams when joining multiple segments:

1. **Trim bad tails first** (0-cost fix before any regeneration).
2. **Color/exposure match**: Align white balance and slight grain LUT across segments.
3. **Audio crossfade**: Apply `0.2-0.5s` crossfade at every cut so ambient noise does not snap.
4. **Continuous Room Tone bed**: Lay one unbroken subtle ambient track beneath all clips to glue separate generations into one shared physical space.

Example `ffmpeg` loudness/silence probe for silent tracks:

```bash
ffmpeg -i shot02.mp4 -af volumedetect -f null -
```

Example `ffmpeg` video concat (after verifying identical resolution/FPS/codec):

```bash
ffmpeg -f concat -safe 0 -i concat_list.txt -c copy draft_full.mp4
```

## 5. Human Final-Review Boundary

Automated scripts cannot reliably judge:

- Motion smoothness, micro-jitter, or subtle temporal morphing.
- Lip-sync accuracy and natural vocal accent/inflection.
- Emotional pacing and comedic timing.

Always flag those items explicitly for human watch/listen before final delivery.
