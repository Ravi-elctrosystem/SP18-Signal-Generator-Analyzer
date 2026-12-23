"""Offline filters for mono 16 kHz input. No clean reference is used."""
import numpy as np
from scipy import signal, ndimage
from .audio_dsp import FS
from .restore import adaptive


def declick(y, level="Balanced"):
    """Attenuate brief broadband peaks relative to nearby spectral magnitudes."""
    f, t, z = signal.stft(y, FS, nperseg=256, noverlap=224)
    mag = np.abs(z)
    # Estimate a local baseline over about 120 ms. Use every third frame
    # for the median to keep processing affordable on longer clips.
    nearby = ndimage.median_filter(mag[:, ::3], size=(1, 21))
    baseline = nearby[:, np.arange(len(t)) // 3]
    scale, depth = {"Gentle": (2.1, .65), "Balanced": (1.6, .96),
                    "Strong": (1.25, 1.)}[level]
    ratio = np.minimum(1, (scale*baseline + 1e-8)/(mag + 1e-8))
    # A click lifts many bins together. A single musical tone rarely does.
    activity = np.clip((.87 - np.median(ratio, axis=0))/.47, 0, 1)
    reduction = ndimage.gaussian_filter((1-ratio)*activity, (1.1, 1.8))
    result = signal.istft(z*(1-depth*reduction), FS, nperseg=256, noverlap=224)[1]
    return result[:len(y)]


def wind(y, hz=90):
    """Reduce low rumble with a third-order high-pass applied in both directions."""
    if not 40 <= hz <= 250:
        raise ValueError("Rumble cutoff must be between 40 and 250 Hz.")
    sections = signal.butter(3, hz, btype="highpass", fs=FS, output="sos")
    return signal.sosfiltfilt(sections, y)


MODES = ("De-click", "Wind reduction", "Combined")


def selective(y, mode, level="Balanced", hz=90, strength="Balanced", band=(0,8000)):
    if mode not in MODES:
        raise ValueError("Unknown selective filter")
    z = np.asarray(y, dtype=float)
    if mode in ("De-click", "Combined"):
        z = declick(z, level)
    if mode in ("Wind reduction", "Combined"):
        z = wind(z, hz)
    if mode == "Combined":
        z = adaptive(z, strength, band)
    return z
