import numpy as np


def calculate_metrics(samples):
    """Calculate basic time-domain measurements."""
    x = np.asarray(samples, dtype=float)
    if x.size == 0:
        raise ValueError("Signal must contain at least one sample.")
    return {
        "mean": float(np.mean(x)),
        "rms": float(np.sqrt(np.mean(np.square(x)))),
        "maximum": float(np.max(x)),
        "minimum": float(np.min(x)),
        "peak_to_peak": float(np.max(x) - np.min(x)),
    }


def calculate_spectrum(samples, sampling_rate):
    """Return one-sided frequency axis and amplitude spectrum."""
    x = np.asarray(samples, dtype=float)
    if x.size < 2:
        raise ValueError("At least two samples are required for FFT.")
    if sampling_rate <= 0:
        raise ValueError("Sampling frequency must be positive.")

    n = x.size
    # Remove DC offset before spectrum calculation so the dominant tone is easier to identify.
    x_centered = x - np.mean(x)
    spectrum = np.fft.rfft(x_centered)
    magnitude = np.abs(spectrum) / n

    if n > 1:
        if n % 2 == 0:
            magnitude[1:-1] *= 2
        else:
            magnitude[1:] *= 2

    frequencies = np.fft.rfftfreq(n, d=1.0 / sampling_rate)
    return frequencies, magnitude
