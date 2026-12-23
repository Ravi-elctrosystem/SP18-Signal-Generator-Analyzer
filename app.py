import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.signal_generator import generate_signal
from src.signal_analyzer import calculate_metrics, calculate_spectrum

st.set_page_config(page_title="SP18 Signal Generator & Analyzer", page_icon="📡", layout="wide")

st.title("📡 SP18 — Signal Generator and Analyzer")
st.caption("Software-based signal generation, time-domain measurements and frequency-domain analysis")

from lab import sweep_lab, sampling_lab
mode = st.sidebar.radio("Experiment", ["Signal generator", "Sweep comparison", "Sampling and aliasing", "Audio Processing Lab"])
if mode == "Audio Processing Lab":
    from audio_lab import audio_lab
    audio_lab()
    st.stop()
if mode != "Signal generator":
    (sweep_lab if mode == "Sweep comparison" else sampling_lab)()
    st.stop()

with st.sidebar:
    st.header("Signal configuration")
    waveform = st.selectbox(
        "Waveform",
        ["Sine", "Cosine", "Square", "Triangular", "Sawtooth", "Sinc", "Two tones"],
    )
    duty = st.slider("Duty cycle (%)", 10, 90, 50, 5) if waveform == "Square" else 50
    amplitude = st.slider("Amplitude", min_value=0.1, max_value=10.0, value=2.0, step=0.1)
    frequency = st.slider("First zero offset, reciprocal (Hz)" if waveform=="Sinc" else "Frequency (Hz)", min_value=1, max_value=200, value=10, step=1)
    second = st.slider("Second tone (Hz, half amplitude)", 1, 200, 40) if waveform == "Two tones" else 0
    phase_deg = 0 if waveform == "Sinc" else st.slider("Phase (degrees)", min_value=-180, max_value=180, value=0, step=5)
    sampling_rate = st.select_slider(
        "Sampling frequency (samples/second)",
        options=[100, 200, 500, 1000, 2000, 5000, 10000],
        value=1000,
    )
    duration = st.slider("Duration (seconds)", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
    noise_enabled = st.checkbox("Add Gaussian noise", value=False)
    noise_std = st.slider("Noise standard deviation", 0.0, 2.0, 0.2, 0.05, disabled=not noise_enabled)
    seed = st.number_input("Noise seed (reproducible)", min_value=0, max_value=99999, value=7, step=1)

if max(frequency,second) >= sampling_rate / 2:
    st.warning("Increase the sample rate above twice the fundamental or lower the frequency.")
    st.stop()
if waveform in ("Square", "Triangular", "Sawtooth"):
    st.caption("The rate check covers the fundamental. Higher harmonics can alias.")
time, signal = generate_signal(
    waveform="Sine" if second else waveform,
    amplitude=amplitude,
    frequency=frequency,
    sampling_rate=sampling_rate,
    duration=duration,
    phase_deg=phase_deg, duty=duty/100,
)
if second:
    signal += 0.5 * amplitude * np.sin(2*np.pi*second*time)
    st.caption(f"Second tone at {second} Hz with half the first amplitude and zero phase.")
if waveform == "Sinc":
    st.caption("Centred pulse A sinc(Bt) with first zeros at ±1/B from centre. B is a scale, not a periodic frequency. FFT excludes DC.")
if noise_enabled and noise_std > 0:
    rng = np.random.default_rng(int(seed))
    signal = signal + rng.normal(0, noise_std, size=signal.shape)

metrics = calculate_metrics(signal)
freqs, magnitude = calculate_spectrum(signal, sampling_rate)

st.subheader("1. Time-domain signal")
left, right = st.columns([3, 1])
with left:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=time, y=signal, mode="lines", name="Signal"))
    fig.update_layout(
        xaxis_title="Time (seconds)",
        yaxis_title="Amplitude",
        height=420,
        margin=dict(l=20, r=20, t=35, b=20),
        template="plotly_white",
    )
    st.plotly_chart(fig, width='stretch')
with right:
    st.markdown("#### Signal settings")
    st.write(f"**Waveform:** {waveform}")
    st.write(f"**Scale:** {frequency} Hz") if waveform == "Sinc" else st.write(f"**Frequency:** {frequency} Hz")
    st.write(f"**Sampling rate:** {sampling_rate} Hz")
    st.write(f"**Samples:** {len(signal):,}")
    st.write(f"**Duration:** {duration:.2f} s")
    st.write(f"**Noise:** {'On' if noise_enabled else 'Off'}")

st.subheader("2. Signal measurements")
metric_cols = st.columns(5)
metric_values = [
    ("Mean", metrics["mean"], ".4f"),
    ("RMS", metrics["rms"], ".4f"),
    ("Peak maximum", metrics["maximum"], ".4f"),
    ("Peak minimum", metrics["minimum"], ".4f"),
    ("Peak-to-peak", metrics["peak_to_peak"], ".4f"),
]
for col, (label, value, fmt) in zip(metric_cols, metric_values):
    col.metric(label, format(value, fmt))

st.subheader("3. Frequency-domain analysis (FFT)")
spectrum_fig = go.Figure()
spectrum_fig.add_trace(go.Scatter(x=freqs, y=magnitude, mode="lines", name="Magnitude spectrum"))
spectrum_fig.update_layout(
    xaxis_title="Frequency (Hz)",
    yaxis_title="Magnitude",
    height=380,
    margin=dict(l=20, r=20, t=35, b=20),
    template="plotly_white",
)
st.plotly_chart(spectrum_fig, width='stretch')

if len(magnitude) > 1:
    dominant_index = int(np.argmax(magnitude[1:]) + 1) if np.any(magnitude[1:] > 0) else 0
    dominant_frequency = float(freqs[dominant_index])
else:
    dominant_frequency = 0.0
if waveform != "Sinc":
    st.info(f"Estimated dominant non-DC frequency: **{dominant_frequency:.2f} Hz**")

st.subheader("4. Export generated samples")
csv_df = pd.DataFrame({"time_seconds": time, "amplitude": signal})
csv_bytes = csv_df.to_csv(index=False).encode("utf-8")
st.download_button(
    "Download signal samples (CSV)",
    data=csv_bytes,
    file_name="sp18_signal_samples.csv",
    mime="text/csv",
)

with st.expander("Project information and assumptions"):
    st.markdown(
        """
        - This is a software simulation; no external signal-generator hardware is connected.
        - The FFT is computed from the generated finite-duration sampled signal.
        - The displayed spectrum is a one-sided amplitude spectrum for real-valued signals.
        - Open Audio Processing Lab to compare filters on recordings or simulated interference.
        """
    )

st.divider()
st.caption("EE4999 Signal Processing Project • SP18 • Team: Ravi Shankar Kumar and Bikky Gupta")
