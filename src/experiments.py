"""Two controlled experiments. All frequencies are in Hz and times in seconds."""
import numpy as np
from scipy.signal import chirp
from .signal_analyzer import calculate_spectrum


def sweep_pair(fs=1000, seconds=2):
    t = np.arange(fs * seconds) / fs
    up = chirp(t, f0=20, f1=180, t1=t[-1], method="linear")
    return t, up, up[::-1].copy()


def short_fft(x, fs, length=200):
    """Stack overlapping Hann-windowed FFTs. No padding or incomplete frames."""
    if not 4 <= length <= len(x):
        raise ValueError("Choose a frame between 4 samples and the record length.")
    window = np.hanning(length)
    starts = np.arange(0, len(x) - length + 1, length // 4)
    columns = []
    for start in starts:
        frame = x[start:start + length]
        columns.append(np.abs(np.fft.rfft(frame * window)))
    magnitude = np.column_stack(columns)
    freq = np.fft.rfftfreq(length, 1 / fs)
    center = (starts + (length - 1) / 2) / fs
    return center, freq, magnitude


def alias_case(fs):
    t = np.arange(fs) / fs
    x = np.cos(2 * np.pi * 90 * t)
    alias = abs((90 + fs / 2) % fs - fs / 2)
    freq, spectrum = calculate_spectrum(x, fs)
    return t, x, alias, freq[np.argmax(spectrum)]
