#!/usr/bin/env python3
"""Deterministic local QA helper for AI video clips.

Checks clip specs (duration, resolution, FPS, audio streams), runs silence
detection on designated silent shots, extracts evenly spaced frames, and
builds a canon-anchored contact sheet PNG using ffprobe and ffmpeg.
"""

import argparse
import json
import math
import re
import subprocess
import sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm"}
MEAN_VOL_RE = re.compile(r"mean_volume:\s*([-\d.]+|inf)\s*dB")
MAX_VOL_RE = re.compile(r"max_volume:\s*([-\d.]+|inf)\s*dB")


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def probe_clip(path: Path) -> dict:
    proc = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration:stream=codec_type,width,height,r_frame_rate",
        "-of", "json", str(path),
    ])
    if proc.returncode != 0:
        return {"file": path.name, "error": proc.stderr.strip() or "ffprobe failed"}

    data = json.loads(proc.stdout)
    duration = float(data.get("format", {}).get("duration", 0.0))
    v_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)

    fps = None
    if v_stream and v_stream.get("r_frame_rate"):
        num, den = v_stream["r_frame_rate"].split("/")
        fps = round(float(num) / float(den), 3) if float(den) else None

    return {
        "file": path.name,
        "duration_sec": round(duration, 3),
        "width": v_stream.get("width") if v_stream else None,
        "height": v_stream.get("height") if v_stream else None,
        "fps": fps,
        "has_audio": a_stream is not None,
    }


def check_volume(path: Path) -> dict:
    proc = run_cmd(["ffmpeg", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"])
    text = proc.stderr
    mean_match = MEAN_VOL_RE.search(text)
    max_match = MAX_VOL_RE.search(text)
    mean_db = None if not mean_match else (float("-inf") if "inf" in mean_match.group(1) else float(mean_match.group(1)))
    max_db = None if not max_match else (float("-inf") if "inf" in max_match.group(1) else float(max_match.group(1)))
    is_silent = (max_db is None) or (max_db <= -45.0)
    return {"mean_volume_db": mean_db, "max_volume_db": max_db, "passes_silence": is_silent}


def extract_frame(clip_path: Path, timestamp_sec: float, out_path: Path, height: int = 360) -> bool:
    proc = run_cmd([
        "ffmpeg", "-y", "-ss", f"{timestamp_sec:.3f}",
        "-i", str(clip_path), "-frames:v", "1",
        "-vf", f"scale=-2:{height}", str(out_path),
    ])
    return proc.returncode == 0 and out_path.exists()


def build_contact_sheet(images: list[Path], out_path: Path, cols: int = 4, thumb_w: int = 320, thumb_h: int = 320) -> bool:
    if not images:
        return False
    rows = math.ceil(len(images) / cols)
    cmd = ["ffmpeg", "-y"]
    for img in images:
        cmd.extend(["-i", str(img)])

    filter_parts = []
    for idx in range(len(images)):
        filter_parts.append(
            f"[{idx}:v]scale={thumb_w}:{thumb_h}:force_original_aspect_ratio=decrease,"
            f"pad={thumb_w}:{thumb_h}:(ow-iw)/2:(oh-ih)/2:color=black[v{idx}]"
        )

    inputs = "".join(f"[v{i}]" for i in range(len(images)))
    layout_parts = []
    for i in range(len(images)):
        r = i // cols
        c = i % cols
        layout_parts.append(f"{c * thumb_w}_{r * thumb_h}")

    if len(images) == 1:
        filter_complex = f"{filter_parts[0]};[v0]copy[out]"
    else:
        filter_complex = ";".join(filter_parts) + f";{inputs}xstack=inputs={len(images)}:layout={'|'.join(layout_parts)}:fill=black[out]"

    cmd.extend(["-filter_complex", filter_complex, "-map", "[out]", str(out_path)])
    proc = run_cmd(cmd)
    if proc.returncode != 0:
        print(f"Warning: contact sheet generation failed: {proc.stderr.strip()}", file=sys.stderr)
        return False
    return out_path.exists()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run local QA on generated AI video clips.")
    parser.add_argument("--clips", required=True, help="Directory of video clips or single video file.")
    parser.add_argument("--canon", help="Optional canon reference image to place in slot 1 of contact sheet.")
    parser.add_argument("--out", required=True, help="Output directory for frames, contact_sheet.png, and qa_report.json.")
    parser.add_argument("--samples", type=int, default=2, help="Frames sampled per clip (default: 2).")
    parser.add_argument("--silent-shots", default="", help="Comma-separated filename substrings expected to be silent.")
    args = parser.parse_args()

    clip_target = Path(args.clips)
    out_dir = Path(args.out)
    frames_dir = out_dir / "frames"
    frames_dir.mkdir(parents=True, exist_ok=True)

    if clip_target.is_file():
        clips = [clip_target]
    elif clip_target.is_dir():
        clips = sorted(p for p in clip_target.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS)
    else:
        print(f"Error: clips path not found: {clip_target}", file=sys.stderr)
        return 1

    silent_keys = [k.strip().lower() for k in args.silent_shots.split(",") if k.strip()]
    report: dict = {"clips": [], "warnings": [], "contact_sheet": None}
    sheet_images: list[Path] = []

    if args.canon:
        canon_path = Path(args.canon)
        if canon_path.exists():
            sheet_images.append(canon_path)
        else:
            report["warnings"].append(f"Canon image not found: {canon_path}")

    resolutions = set()
    fps_set = set()

    for clip in clips:
        info = probe_clip(clip)
        if "error" in info:
            report["clips"].append(info)
            report["warnings"].append(f"{clip.name}: {info['error']}")
            continue

        if info["width"] and info["height"]:
            resolutions.add(f"{info['width']}x{info['height']}")
        if info["fps"]:
            fps_set.add(info["fps"])

        expects_silent = any(k in clip.name.lower() for k in silent_keys)
        if info["has_audio"]:
            vol = check_volume(clip)
            info["audio_check"] = vol
            if expects_silent and not vol["passes_silence"]:
                report["warnings"].append(
                    f"{clip.name}: expected silent, but max_volume={vol['max_volume_db']} dB"
                )
        elif expects_silent:
            info["audio_check"] = {"passes_silence": True, "note": "no audio stream"}

        dur = info["duration_sec"]
        if dur > 0 and args.samples > 0:
            for i in range(args.samples):
                t = dur * (i + 0.5) / args.samples
                frame_out = frames_dir / f"{clip.stem}_f{i + 1}.png"
                if extract_frame(clip, t, frame_out):
                    sheet_images.append(frame_out)

        report["clips"].append(info)

    if len(resolutions) > 1:
        report["warnings"].append(f"Inconsistent resolutions across clips: {sorted(resolutions)}")
    if len(fps_set) > 1:
        report["warnings"].append(f"Inconsistent FPS across clips: {sorted(fps_set)}")

    sheet_path = out_dir / "contact_sheet.png"
    if sheet_images and build_contact_sheet(sheet_images, sheet_path):
        report["contact_sheet"] = str(sheet_path)

    report_path = out_dir / "qa_report.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"QA complete: {len(report['clips'])} clip(s) checked.")
    print(f"Report: {report_path}")
    if report["contact_sheet"]:
        print(f"Contact sheet: {report['contact_sheet']}")
    if report["warnings"]:
        print("Warnings:")
        for w in report["warnings"]:
            print(f"  - {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
