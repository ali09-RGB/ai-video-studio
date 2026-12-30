# Prompt Templates and Realism Phrase Bank

Use these parameterized templates to keep prompts consistent, concrete, and free of vague filler words.

## 1. Locked Identity Block (Paste Verbatim Into Every Shot)

```text
IDENTITY (LOCKED - DO NOT MODIFY):
Subject: [age, gender, ethnicity/region if needed], [distinctive face geometry, eyebrows, nose, jawline], [real skin texture, subtle marks/freckles/tiny imperfections], [exact hairstyle, length, color, parting].
Wardrobe: [garment type, fit, texture/wear], local color anchored at [#HEXCODE] under neutral daylight.
Accessories / Props: [exact item, size relative to body part, placement - e.g., thin black strip strictly across nose bridge, not reaching cheeks].
```

## 2. Five-Block Realism / UGC Template (10-30s Native Audio)

```text
[FORMAT]: [duration]s, [aspect ratio], single unbroken real-time shot (or N distinct camera setups).

[GENRE & SCENE]: [plain statement of what is already happening as recording starts - no staged waiting].

[IDENTITY & LOOK]:
[Paste Locked Identity Block verbatim]
Look: Ordinary available light, honest unretouched faces, fine pores, clothing lived in. [2-3 color palette, e.g., warm wood, muted olive, cream]. Handheld phone / candid documentary texture, slight shadow grain, auto-exposure lags slightly.

[SOUND & DIALOGUE RULES]:
Specific ambient bed: [room tone / traffic / wind / distant kitchen clatter].
Voices: [speaker count, pitch/tone, pacing].
Say each quoted line just ONCE in its allotted interval, in order. Allow slight breath catches, hesitation, or mid-sentence self-correction. Uneven natural pace. Budget ~2 words/second.
No voiceover, no background music.

[TIMESTAMPED BEATS]:
0-5s: [action already in progress + camera position] [Speaker]: "[short line]"
5-12s: [physical task with hands + gaze moves first, face and shoulders follow] [Speaker]: "[short line]"
12-20s: [reaction / micro-shift / camera lags a little behind action] [Speaker]: "[short line]"
20-27s: [resolution or product used naturally in hand] [Speaker]: "[short line]"
27-30s: Keep the final 3 seconds wordless for reaction, with location sound continuing.

[NEGATIVE & ENDING]:
The conversation spills beyond the recording. Leave any spare time to location noise, moving hands and glances, no repeated dialogue. No poses or theatrical acting. No passersby looking at the camera. No captions, subtitles, graphics, logos, or recording interface.
```

## 3. Silent-Layer Template (For Post-Production Music / VO)

Use whenever you plan to add external music, voiceover, or sound design in editing.

```text
[FORMAT & SCENE]: [duration]s, [aspect ratio], [shot description].
[IDENTITY & ACTION]: [Paste Locked Identity Block verbatim + timestamped physical beats].

=== AUDIO LAYER (COMPLETELY SILENT) ===
Generate the entire video with no audio. No dialogue, singing, lip-syncing, footsteps, breathing, clothing rustle, environmental sounds, or background music.
```

## 4. Video-Edit / Reference Role-Isolation Template

Explicitly separate what comes from each image or video reference to prevent blending.

```text
REFERENCE ROLES:
Use {image1} ONLY for identity: keep exact face, proportions, hair, and skin tone. Do not inherit the original video subject's face or makeup.
Use {image2} ONLY for product: [life-size physical scale relative to hand/nose/body].
Use {video1} for EVERYTHING ELSE: camera movement, cut timing, gestures, lighting direction, and background world.
```

## 5. Multi-Shot / 60s Pacing Blueprint (6-8 Independent Clips)

- **Shot 1 (0-8s)**: In-progress action hook (hands busy, immediate context).
- **Shot 2-3 (8-22s)**: Establish location, task, and lighting palette.
- **Shot 4-5 (22-40s)**: Friction, reveal, or key demonstration (cut on reaction).
- **Shot 6-7 (40-52s)**: Payoff or emotional shift (use silence/eye-line match).
- **Shot 8 (52-60s)**: Open ending with at least 3s wordless hold for clean fade-out.

## 6. High-Leverage Realism Phrase Bank

- **Anti-plastic skin**: `honest unretouched faces`, `fine pores`, `natural sweat sheen`, `slightly wonky teeth`, `clothing lived in`.
- **Natural kinematics**: `gaze moves first, face and shoulders follow`, `slight timing offsets among eyes, chin, and shoulders`, `hair ends lag slightly then settle`.
- **Camera imperfection**: `camera lags a little behind the action`, `one slightly misjudged zoom`, `let auto-exposure lag slightly`, `plain phone video, a little grainy in the shadows, no cinematic look, no heavy color grade`.
- **Negative guardrails**: `no repeated dialogue`, `no voiceover, no music`, `no captions, graphics, logos, or recording interface`, `no passersby looking at the camera`, `no teleporting, no whip pans, no speed ramps`.
