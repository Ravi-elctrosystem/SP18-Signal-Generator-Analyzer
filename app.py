import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.signal_generator import generate_signal
from src.signal_analyzer import calculate_metrics, calculate_spectrum

st.set_page_config(page_title="SP18 Signal Generator & Analyzer", page_icon="📡", layout="wide")

st.title("📡 SP18 — Signal Generator and Analyzer")
st.caption("Software-based signal generation, time-domain measurements and frequency-domain analysis")

with st.sidebar:
    st.header("Signal configuration")
    waveform = st.selectbox(
        "Waveform",
        ["Sine", "Cosine", "Square", "Triangular", "Sawtooth"],
    )
    amplitude = st.slider("Amplitude", min_value=0.1, max_value=10.0, value=2.0, step=0.1)
    frequency = st.slider("Frequency (Hz)", min_value=1, max_value=200, value=10, step=1)
    phase_deg = st.slider("Phase (degrees)", min_value=-180, max_value=180, value=0, step=5)
    sampling_rate = st.select_slider(
        "Sampling frequency (samples/second)",
        options=[100, 200, 500, 1000, 2000, 5000, 10000],
        value=1000,
    )
    duration = st.slider("Duration (seconds)", min_value=0.1, max_value=5.0, value=1.0, step=0.1)
    noise_enabled = st.checkbox("Add Gaussian noise", value=False)
    noise_std = st.slider("Noise standard deviation", 0.0, 2.0, 0.2, 0.05, disabled=not noise_enabled)
    seed = st.number_input("Noise seed (reproducible)", min_value=0, max_value=99999, value=7, step=1)

time, signal = generate_signal(
    waveform=waveform,
    amplitude=amplitude,
    frequency=frequency,
    sampling_rate=sampling_rate,
    duration=duration,
    phase_deg=phase_deg,
)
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
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.markdown("#### Signal settings")
    st.write(f"**Waveform:** {waveform}")
    st.write(f"**Frequency:** {frequency} Hz")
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
st.plotly_chart(spectrum_fig, use_container_width=True)

if len(magnitude) > 1:
    dominant_index = int(np.argmax(magnitude[1:]) + 1) if np.any(magnitude[1:] > 0) else 0
    dominant_frequency = float(freqs[dominant_index])
else:
    dominant_frequency = 0.0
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
        - Windowing, spectral leakage comparison, audio-file input and digital filtering are possible future extensions.
        """
    )

st.divider()
st.caption("EE4999 Signal Processing Project • SP18 • Team: Ravi Shankar Kumar and Bikky Gupta")
