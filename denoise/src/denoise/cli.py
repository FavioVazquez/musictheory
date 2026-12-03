"""denoise IN OUT [--strength S] [--lowpass auto|off|HZ] [--notch auto|off|HZ,...] [--report [PATH]]

Defaults: --strength 1.0 --lowpass auto --notch off (the owner's blind pick on 7 of 7 records, 2026-11-28)."""
from __future__ import annotations

import argparse
import sys


def _strength(v: str) -> float:
    s = float(v)
    if not 0.0 <= s <= 1.0:
        raise argparse.ArgumentTypeError("strength must be within 0..1")
    return s


def _peak(v: str) -> tuple[float, float, float]:
    try:
        f0, g, q = (float(a) for a in v.split(":"))
    except ValueError as e:
        raise argparse.ArgumentTypeError("--peak wants F0:GAIN_DB:Q, e.g. 2000:3:0.7") from e
    return f0, g, q


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="denoise",
        description="Remove surface noise from an acoustic-era record (78 rpm disc or cylinder, mono). It does not "
                    "restore or re-create music: it takes noise away and leaves the rest as it was.")
    p.add_argument("input", help="any audio file ffmpeg or soundfile can read; decoded to mono 44.1 kHz")
    p.add_argument("output", help=".wav (32-bit float) or .flac (24-bit)")
    p.add_argument("--strength", type=_strength, default=1.0,
                   help="mix O + s x (denoised - O), 0..1 (default 1.0; 0 skips the model)")
    p.add_argument("--lowpass", default="auto",
                   help="auto (default: 1.15 x the record's measured cutoff), off, or a frequency in Hz; "
                        "zero-phase Butterworth. The default preset (strength 1.0, lowpass auto) is the owner's blind "
                        "pick on 7 of 7 records, 2026-11-28")
    p.add_argument("--notch", default="off",
                   help="auto (steady tones found above the record's cutoff), off (default), or Hz[,Hz...]")
    p.add_argument("--notch-width", type=float, default=None, help="notch -3 dB width in Hz (default: from the tone)")
    p.add_argument("--peak", type=_peak, action="append", default=[], metavar="F0:GAIN_DB:Q",
                   help="peaking EQ after the low-pass (repeatable)")
    p.add_argument("--gain", type=float, default=0.0, help="plain gain in dB (no limiter, no compressor)")
    p.add_argument("--report", nargs="?", const="", default=None, metavar="PATH",
                   help="write measurements as JSON (default path: OUTPUT + .report.json)")
    p.add_argument("--weights-dir", default=None, help="an unpacked v0.0 checkpoint (checked by sha256)")
    p.add_argument("--threads", type=int, default=None, help="CPU threads for the model (default 4)")
    p.add_argument("--cutoff", type=float, default=None, metavar="HZ",
                   help="the record's musical cutoff, instead of measuring it on the input (e.g. when the input is "
                        "already denoised); lowpass auto uses 1.15 x this")
    p.add_argument("--modern", action="store_true", help="do not cap the measured cutoff at 6 kHz (electrical era)")
    return p


def main(argv: list[str] | None = None) -> int:
    a = parser().parse_args(argv)
    from . import api

    rp = None if a.report is None else (a.report or a.output + ".report.json")
    try:
        res = api.run(a.input, a.output, report_path=rp, strength=a.strength, lowpass=a.lowpass, notch=a.notch,
                      notch_width_hz=a.notch_width, peaks=a.peak, gain_db=a.gain, weights_dir=a.weights_dir,
                      threads=a.threads, acoustic=not a.modern, cutoff_hz=a.cutoff)
    except (ValueError, OSError) as e:
        print(f"denoise: {e}", file=sys.stderr)
        return 2
    print(f"denoise: wrote {a.output}: {len(res.audio) / res.sr:.1f} s; cutoff {res.cutoff['cutoff_hz']} Hz; "
          f"{res.describe() or 'no step'}" + (f"; report {rp}" if rp else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
