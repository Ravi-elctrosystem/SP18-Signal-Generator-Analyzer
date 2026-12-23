"""Selective restoration at 16 kHz. None of these functions accepts clean music."""
import numpy as np
from scipy import signal, ndimage
from .audio_dsp import FS, rms


def adaptive(y, strength="Balanced", band=(0,8000)):
    """Approximate Wiener gain from the noisy signal only. Assumes steady white hiss."""
    size = 1024
    f,t,z = signal.stft(y,FS,window="hann",nperseg=size,noverlap=768)
    power = abs(z)**2
    # The median of an exponential noise power distribution is mean * ln(2).
    # Use the quieter bins within each octave-spanning frame to limit music bias.
    floor = np.median(np.quantile(power[1:-1],0.25,axis=0)) / -np.log(.75)
    if floor <= np.finfo(float).tiny:
        return y.copy()
    # Estimate local power over adjacent frames, preserving narrow musical peaks.
    smoothed = ndimage.gaussian_filter(power,(.65,1.45))
    factor,minimum = {"Gentle":(1.05,.18),"Balanced":(1.50,.055),"Strong":(2.1,.018)}[strength]
    gain = np.maximum(minimum,1-factor*floor/np.maximum(smoothed,1e-24))
    gain = ndimage.gaussian_filter(gain,(.55,.70))
    low,high = band
    if not 0 <= low < high <= FS/2:
        raise ValueError("Choose a nonempty frequency interval.")
    gain[(f<low)|(f>high),:] = 1
    _,out = signal.istft(z*gain,FS,window="hann",nperseg=size,noverlap=768)
    return out[:len(y)]


def cancel(y, added):
    """Subtract the exact synchronized interference retained by the simulator."""
    if y.shape != added.shape:
        raise ValueError("Noise and audio must have the same length.")
    return y - added


def seeded_wav(y):
    """Estimate gain of a known seed-7 sequence using only an aligned noisy WAV."""
    n = np.random.default_rng(7).normal(size=len(y))
    coef = np.mean(y*n)/np.mean(n*n)
    correlation = coef*rms(n)/max(rms(y),1e-20)
    if correlation < max(.02,6/np.sqrt(len(y))):
        raise ValueError("No strong seed-7 match. Use the original noisy WAV from its first sample, or choose Adaptive.")
    return y-coef*n, correlation
