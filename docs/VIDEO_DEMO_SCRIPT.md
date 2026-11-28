# SP18 Mid-Term Video Demo Script (target: 3–5 minutes)

**Before recording:** Run the app, maximize the browser, close unrelated tabs and verify the displayed values. Record only the actual running application.

## 0:00–0:30 — Introduction
“Hello. Our EE4999 project is titled Design and Development of a Software-Based Signal Generator and Analyzer Using Python. The aim is to generate standard signals and analyze their time-domain and frequency-domain properties through a web-based interface. The team members are Ravi Shankar Kumar and Bikky Gupta.”

## 0:30–1:30 — Signal generator
Show the sidebar. Select Sine, set amplitude to 2, frequency to 10 Hz, sampling frequency to 1000 Hz and duration to 1 second. Show the waveform.
“The application allows the user to select a waveform and configure its amplitude, frequency, phase, sampling frequency and duration. The generated samples are displayed against time.”

Switch through square, triangular and sawtooth waveforms briefly.

## 1:30–2:20 — Measurements
Point to mean, RMS, maximum, minimum and peak-to-peak values.
“The application calculates basic measurements directly from the generated samples. For the selected sine wave, the peak amplitude is approximately 2 and the RMS value is approximately 1.414.”

## 2:20–3:30 — Frequency analysis
Show the FFT graph and dominant-frequency output.
“The frequency-domain analyzer computes the one-sided FFT magnitude spectrum. For the 10 Hz input, the dominant spectral component should appear close to 10 Hz.”

Change the frequency to 25 Hz and show the spectrum peak moving.

## 3:30–4:15 — Additional feature and conclusion
Enable Gaussian noise, show the waveform and spectrum changing. Optionally demonstrate CSV export.
“The prototype also supports additive Gaussian noise and export of the generated samples as a CSV file. Further work will include additional sampling experiments, aliasing demonstrations, windowing and spectral leakage analysis.”

End with: “Thank you.”
