"""Reproduce the report tables using the code behind the dashboard."""
import numpy as np
from src.experiments import sweep_pair, short_fft, alias_case
from src.signal_analyzer import calculate_spectrum

t, a, b = sweep_pair()
difference = abs(calculate_spectrum(a,1000)[1]-calculate_spectrum(b,1000)[1])
print("Largest FFT magnitude gap", max(difference))
print("Frame length | Frames | First peak | Last peak | Mean absolute error (Hz)")
for length in [100,200,400]:
    times,f,m = short_fft(a,1000,length)
    peaks = f[m.argmax(axis=0)]
    expected = 20 + 160*times/t[-1]
    print(length,len(times),peaks[0],peaks[-1],np.mean(abs(peaks-expected)))
print("Rate | Predicted | Measured (Hz)")
for fs in [100,150,200,500]:
    print(fs,*alias_case(fs)[2:])
