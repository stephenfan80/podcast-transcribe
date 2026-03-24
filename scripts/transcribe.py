#!/usr/bin/env python3
"""
Transcribe an audio file using faster-whisper.
Outputs timestamped text segments, one per line.

Usage:
    python3 transcribe.py --input audio.m4a --output transcript.txt
    python3 transcribe.py --input audio.m4a --output transcript.txt --language zh --model base
"""

import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="Transcribe audio using faster-whisper")
    parser.add_argument("--input", required=True, help="Input audio file path")
    parser.add_argument("--output", required=True, help="Output transcript file path")
    parser.add_argument(
        "--model",
        default="base",
        choices=["tiny", "base", "small", "medium", "large-v2", "large-v3"],
        help="Whisper model size (default: base). Larger = more accurate but slower.",
    )
    parser.add_argument(
        "--language",
        default="auto",
        help="Language code ('zh', 'en', 'ja', etc.) or 'auto' for detection. Default: auto",
    )
    args = parser.parse_args()

    # Check input file exists
    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    # Import faster-whisper
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        print(
            "faster-whisper not installed. Run:\n  pip3 install faster-whisper",
            file=sys.stderr,
        )
        sys.exit(1)

    # Load model
    print(f"Loading model '{args.model}' (device=cpu, compute_type=int8)...", file=sys.stderr)
    model = WhisperModel(args.model, device="cpu", compute_type="int8")

    # Transcribe
    lang = None if args.language == "auto" else args.language
    print(f"Transcribing: {args.input}", file=sys.stderr)
    if lang:
        print(f"Language: {lang}", file=sys.stderr)
    else:
        print("Language: auto-detect", file=sys.stderr)

    segments, info = model.transcribe(
        args.input,
        language=lang,
        beam_size=5,
    )

    detected_lang = info.language
    duration = info.duration
    print(
        f"Detected language: {detected_lang} | Duration: {duration:.1f}s ({duration/60:.1f} min)",
        file=sys.stderr,
    )

    # Write output
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    count = 0
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"# Duration: {duration:.1f}s ({duration/60:.1f} min), Language: {detected_lang}\n")
        for seg in segments:
            text = seg.text.strip()
            if text:
                f.write(f"[{seg.start:.1f}s-{seg.end:.1f}s] {text}\n")
                count += 1
                # Progress indicator every 100 segments
                if count % 100 == 0:
                    pct = (seg.end / duration * 100) if duration > 0 else 0
                    print(f"  Progress: {pct:.0f}% ({seg.end:.0f}s / {duration:.0f}s)", file=sys.stderr)

    print(f"\nDone. {count} segments → {args.output}", file=sys.stderr)


if __name__ == "__main__":
    main()
