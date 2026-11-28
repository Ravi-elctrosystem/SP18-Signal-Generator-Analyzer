# MID-TERM PROJECT REPORT — EE4999

## Project Title
**Design and Development of a Software-Based Signal Generator and Analyzer Using Python**

## Team Members
1. Ravi Shankar Kumar
2. Bikky Gupta

## 1. Problem Statement
Signal generation and analysis are fundamental activities in signal processing and electronic-system development. A physical laboratory setup may require separate instruments for generating waveforms and observing their time- and frequency-domain characteristics. This project aims to develop a browser-based software tool that simulates basic signal-generation and signal-analysis functions in one interface.

## 2. Objectives
- Generate standard periodic waveforms in software.
- Allow users to vary amplitude, frequency, phase, sampling frequency and signal duration.
- Visualize signals in the time domain.
- Calculate basic signal measurements including mean, RMS, extrema and peak-to-peak value.
- Compute and display the one-sided FFT magnitude spectrum.
- Provide a simple interactive web interface and CSV export.

## 3. Proposed Approach and Methodology
The application is implemented in Python. NumPy is used to create sampled signals and perform FFT calculations. SciPy provides standard waveform functions for square and sawtooth/triangular signals. Streamlit provides the browser-based interface, while Plotly displays interactive graphs.

The processing sequence is:
User parameters → sampled signal generation → time-domain display and measurements → FFT calculation → frequency-spectrum display.

## 4. Work Completed So Far
**Update this section after running the application and confirming the features.** The initial code package provides:
- Sine, cosine, square, triangular and sawtooth waveform generation.
- Adjustable signal parameters.
- Time-domain waveform visualization.
- Mean, RMS, maximum, minimum and peak-to-peak measurements.
- One-sided FFT amplitude spectrum.
- Optional additive Gaussian noise.
- CSV export of signal samples.

Insert genuine screenshots of the running application here:
- Figure 1: Main application and signal configuration.
- Figure 2: Time-domain waveform and measurements.
- Figure 3: FFT magnitude spectrum.

Do not insert mock screenshots or state that a feature works until it has been run and verified on your computer.

## 5. Preliminary Results
Use a sine wave with amplitude 2, frequency 10 Hz, sampling frequency 1000 Hz and duration 1 second.

The expected theoretical values are:
- Number of samples: 1000.
- Period: 0.1 seconds.
- Peak amplitude: 2.
- Peak-to-peak amplitude: 4.
- RMS value: 2/√2 ≈ 1.414.
- Dominant frequency: approximately 10 Hz.

After running the program, compare the actual displayed values with these expected values and report the observed results. These are expected reference values, not a substitute for measured application output.

## 6. Challenges and Mitigation
Potential implementation challenges include:
- Selecting a sampling frequency sufficiently greater than twice the signal frequency.
- Interpreting FFT frequency bins and amplitude scaling.
- Handling noise and finite-length sampled signals.
- Integrating numerical processing with an interactive web interface.

The application checks that the selected signal frequency is below the Nyquist frequency. The FFT is calculated using NumPy's real-valued FFT routine and displayed as a one-sided magnitude spectrum.

Record any additional issues actually encountered and how they were resolved.

## 7. Remaining Work
- Test all waveform types and parameter combinations.
- Validate FFT frequency estimates for multiple test frequencies.
- Add a controlled experiment demonstrating aliasing and sampling effects.
- Add windowing and spectral leakage analysis if time permits.
- Improve the interface and prepare final documentation.
- Perform final testing and record the demonstration.

## 8. Proposed Timeline
| Work package | Planned period |
|---|---|
| Initial generator and analyzer prototype | 27–28 November 2026 |
| Validation and additional DSP experiments | 29 November–7 December 2026 |
| Interface refinement and testing | 8–13 December 2026 |
| Final report and presentation preparation | 14–16 December 2026 |

Adjust this timeline to the official final-project schedule if one has been announced.

## 9. Conclusion
The project proposes a software-based signal laboratory that combines standard waveform generation, time-domain measurements and FFT-based frequency analysis in an interactive web application. The mid-term prototype establishes the core processing pipeline. Further validation and additional signal-processing experiments are planned.

## References
1. NumPy documentation, “Discrete Fourier Transform (numpy.fft)”, https://numpy.org/doc/stable/reference/routines.fft.html
2. SciPy documentation, “Signal processing (scipy.signal)”, https://docs.scipy.org/doc/scipy/reference/signal.html
3. Streamlit documentation, https://docs.streamlit.io/
4. Plotly Python documentation, https://plotly.com/python/

---
**Submission reminder:** Replace all instructions and placeholders with verified details. Add actual screenshots, actual contribution statements and any genuine challenges before exporting this report to PDF.
