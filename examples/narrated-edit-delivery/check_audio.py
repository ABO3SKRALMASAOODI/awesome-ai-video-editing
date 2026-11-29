"""Compare an audio window in a source recording and its exported cuts."""

import argparse
from array import array
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys


SAMPLE_RATE = 48_000


def decode(file, ffmpeg):
    result = subprocess.run(
        [ffmpeg, "-hide_banner", "-v", "error", "-i", str(file), "-map", "0:a:0",
         "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"],
        capture_output=True,
        check=False,
    )
    if result.returncode:
        message = result.stderr.decode(errors="replace")
        if "matches no streams" in message:
            return None
        raise RuntimeError(f"Could not decode {file.name}: {message.strip()}")
    samples = array("f")
    samples.frombytes(result.stdout)
    if sys.byteorder != "little":
        samples.byteswap()
    return samples


def sha256(file):
    digest = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def compare(file, ffmpeg, reference, start, end):
    result = {"file": file.name, "sha256": sha256(file)}
    samples = decode(file, ffmpeg)
    if samples is None:
        return {**result, "audio": "no audio stream"}
    if len(samples) < end:
        return {**result, "audio": "track ends before the requested window"}
    selected = samples[start:end]
    differing = sum(left != right for left, right in zip(reference, selected))
    squared_error = math.fsum((left - right) ** 2 for left, right in zip(reference, selected))
    dbfs = round(10 * math.log10(squared_error / len(reference)), 2) if squared_error else None
    return {
        **result,
        "audio": "decoded",
        "samples": len(reference),
        "samples_different": differing,
        "difference_rms_dbfs": dbfs,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("exports", type=Path, nargs="+")
    parser.add_argument("--start", type=float, default=4.35)
    parser.add_argument("--end", type=float, default=6.45)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    if not all(map(math.isfinite, (args.start, args.end))) or not 0 <= args.start < args.end:
        parser.error("expected finite times with 0 <= start < end")
    start = round(args.start * SAMPLE_RATE)
    end = round(args.end * SAMPLE_RATE)
    source = decode(args.source, args.ffmpeg)
    if source is None or len(source) < end or start == end:
        parser.error("source audio must cover the requested window of at least one sample")
    reference = source[start:end]
    data = {
        "sample_rate_hz": SAMPLE_RATE,
        "window_seconds": [start / SAMPLE_RATE, end / SAMPLE_RATE],
        "source": {"file": args.source.name, "sha256": sha256(args.source)},
        "exports": [compare(file, args.ffmpeg, reference, start, end) for file in args.exports],
    }
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
