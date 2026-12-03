"""denoise: surface-noise removal for acoustic-era records, built on Moliner and Valimaki's two-stage U-Net.

    from denoise import load, process, save
    x = load("record.flac")
    res = process(x, strength=1.0, lowpass="auto", notch="auto", report=True)
    save("record-denoised.flac", res.audio)
"""
from .api import Result, load, process, run, save

__all__ = ["Result", "load", "process", "run", "save"]
__version__ = "0.1.0"
