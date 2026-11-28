import numpy as np
from src.signal_generator import generate_signal
from src.signal_analyzer import calculate_metrics, calculate_spectrum


def test_sine_generation_and_sample_count():
    t, x = generate_signal("Sine", 2.0, 10.0, 1000.0, 1.0)
    assert len(t) == 1000
    assert len(x) == 1000
    assert np.isclose(np.max(x), 2.0, atol=0.02)


def test_rms_for_sine():
    _, x = generate_signal("Sine", 4.0, 10.0, 2000.0, 1.0)
    result = calculate_metrics(x)
    assert np.isclose(result["rms"], 4 / np.sqrt(2), atol=0.01)


def test_fft_detects_frequency():
    _, x = generate_signal("Sine", 1.0, 25.0, 1000.0, 1.0)
    f, mag = calculate_spectrum(x, 1000.0)
    detected = f[1 + np.argmax(mag[1:])]
    assert np.isclose(detected, 25.0)
