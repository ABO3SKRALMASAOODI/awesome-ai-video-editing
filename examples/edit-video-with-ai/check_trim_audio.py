"""Locate three passages from the exported audio in the original recording."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess

import numpy as np


DECODE_RATE = 48_000
SAMPLE_RATE = DECODE_RATE // 4
TRIM_START = 1.5
SEARCH_SECONDS = 0.2
WINDOWS = ((0.32, 2.10), (1.95, 3.30), (3.10, 5.00))


def decode(path, ffmpeg):
    audio = subprocess.run(
        [ffmpeg, "-v", "error", "-i", str(path), "-map", "0:a:0", "-vn",
         "-ac", "1", "-ar", str(DECODE_RATE), "-f", "f32le", "pipe:1"],
        stdout=subprocess.PIPE,
        check=True,
    ).stdout
    return np.frombuffer(audio, dtype="<f4")[::4].astype(np.float64)


def locate(source, output, start, end):
    interval_start, interval_end = round(start * SAMPLE_RATE), round(end * SAMPLE_RATE)
    speech = output[interval_start:interval_end]
    size = interval_end - interval_start
    nominal_start = round(TRIM_START * SAMPLE_RATE) + interval_start
    radius = round(SEARCH_SECONDS * SAMPLE_RATE)
    search = source[nominal_start - radius:nominal_start + radius + size]
    if len(speech) != size or len(search) != 2 * radius + size:
        raise ValueError(f"The audio does not cover the {start:.2f}–{end:.2f} s window.")
    speech = speech - speech.mean()
    speech_norm = np.linalg.norm(speech)
    if speech_norm == 0:
        raise ValueError(f"The export is silent in the {start:.2f}–{end:.2f} s window.")

    sums = np.concatenate(([0.0], np.cumsum(search)))
    squares = np.concatenate(([0.0], np.cumsum(search ** 2)))
    variance = squares[size:] - squares[:-size] - (sums[size:] - sums[:-size]) ** 2 / size
    denominator = speech_norm * np.sqrt(np.maximum(variance, 0.0))
    scores = np.full(2 * radius + 1, -np.inf)
    np.divide(np.correlate(search, speech, mode="valid"), denominator,
              out=scores, where=denominator > 0)
    best = int(scores.argmax())
    if not np.isfinite(scores[best]):
        raise ValueError(f"No speech could be matched in the {start:.2f}–{end:.2f} s window.")
    return {
        "export_window_seconds": [start, end],
        "correlation": round(float(scores[best]), 6),
        "source_offset_ms": round((best - radius) / SAMPLE_RATE * 1_000, 2),
    }


def identity(path):
    return {"filename": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original source.mp4")
    parser.add_argument("exports", type=Path, nargs="+", help="Downloaded MP4s in the exercise")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()

    try:
        version = subprocess.run(
            [args.ffmpeg, "-version"], capture_output=True, text=True, check=True,
        ).stdout.splitlines()[0].split()
        original = decode(args.source, args.ffmpeg)
        results = []
        for path in args.exports:
            audio = decode(path, args.ffmpeg)
            results.append({
                **identity(path),
                "matches": [locate(original, audio, start, end) for start, end in WINDOWS],
            })
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))

    info = {
        "ffmpeg_version": version[2],
        "decoded_sample_rate_hz": DECODE_RATE,
        "compared_sample_rate_hz": SAMPLE_RATE,
        "requested_source_start_seconds": TRIM_START,
        "search_radius_ms": round(SEARCH_SECONDS * 1_000),
        "source": identity(args.source),
        "exports": results,
    }
    print(json.dumps(info, indent=2))


if __name__ == "__main__":
    main()
