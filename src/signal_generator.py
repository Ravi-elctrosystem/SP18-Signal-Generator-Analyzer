import numpy as np
from scipy import signal as scipy_signal


def generate_signal(
    waveform: str,
    amplitude: float,
    frequency: float,
    sampling_rate: float,
    duration: float,
    phase_deg: float = 0.0,
    duty: float = 0.5,
):
    """Return (time, samples) for a selected periodic waveform."""
    if sampling_rate <= 0:
        raise ValueError("Sampling frequency must be positive.")
    if duration <= 0:
        raise ValueError("Duration must be positive.")
    if frequency < 0:
        raise ValueError("Frequency cannot be negative.")
    if frequency >= sampling_rate / 2:
        raise ValueError("Choose a sampling frequency greater than twice the signal frequency.")

    sample_count = max(2, int(round(sampling_rate * duration)))
    time = np.arange(sample_count, dtype=float) / sampling_rate
    phase_rad = np.deg2rad(phase_deg)
    angle = 2 * np.pi * frequency * time + phase_rad

    key = waveform.strip().lower()
    if key == "sinc":
        samples = amplitude * np.sinc(frequency * (time - duration/2))
    elif key == "sine":
        samples = amplitude * np.sin(angle)
    elif key == "cosine":
        samples = amplitude * np.cos(angle)
    elif key == "square":
        samples = amplitude * scipy_signal.square(angle, duty=duty)
    elif key == "triangular":
        samples = amplitude * scipy_signal.sawtooth(angle, width=0.5)
    elif key == "sawtooth":
        samples = amplitude * scipy_signal.sawtooth(angle)
    else:
        raise ValueError(f"Unsupported waveform: {waveform}")

    return time, np.asarray(samples, dtype=float)
