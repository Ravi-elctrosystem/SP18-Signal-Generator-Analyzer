# SP18 — Signal Generator and Analyzer

**Course:** EE4999 Signal Processing Project  
**Team members:** Ravi Shankar Kumar; Bikky Gupta  
**Platform:** Python + Streamlit (web application)  
**Project type:** Software simulation; no external hardware required for the current prototype.

## Implemented in this prototype

1. Sine, cosine, square, triangular and sawtooth signal generation.
2. Controls for amplitude, frequency, phase, sampling frequency and duration.
3. Time-domain waveform visualization.
4. Mean, RMS, maximum, minimum and peak-to-peak measurements.
5. One-sided FFT amplitude spectrum and dominant non-DC frequency estimate.
6. Optional additive Gaussian noise.
7. CSV export of generated samples.

## Windows 11 setup (VS Code)

Open the `SP18_Signal_Generator_Analyzer` folder in VS Code.

Open **Terminal → New Terminal**, then run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, use Command Prompt terminal instead:

```bat
.venv\Scripts\activate.bat
```

Then run:

```powershell
python -m streamlit run app.py
```

Streamlit will print a local URL, normally `http://localhost:8501`. Open it in your browser.

## Test the calculation modules

With the virtual environment activated:

```powershell
python -m pytest -q
```

All tests should pass. If a test fails, save the full error message and resolve it before recording the demo.

## Suggested first demo settings

- Waveform: Sine
- Amplitude: 2
- Frequency: 10 Hz
- Sampling frequency: 1000 Hz
- Duration: 1 second
- Noise: Off

Expected observations:
- The time plot shows approximately 10 cycles in one second.
- Peak amplitude is approximately +2 and minimum approximately -2.
- Peak-to-peak value is approximately 4.
- RMS value is approximately 1.414.
- FFT has a dominant component at approximately 10 Hz.

Then change frequency to 25 Hz and show that the time waveform has more cycles and the spectrum peak moves to 25 Hz.

## Team contribution record

Fill in the actual division of work before submission. Do not claim a contribution that was not performed.

- Ravi Shankar Kumar: [enter actual contribution]
- Bikky Gupta: [enter actual contribution]

## Important scope note

This is the initial software prototype. Do not describe proposed extensions as completed. Potential future work includes windowing and spectral leakage demonstrations, audio-file analysis, filtering, signal reconstruction and improved peak detection.
