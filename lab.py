import numpy as np
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from src.experiments import sweep_pair, short_fft, alias_case
from src.signal_analyzer import calculate_spectrum

BLUE, RED = "#1263ad", "#bf4820"


def draw(fig, x, y, height=275):
    fig.update_layout(height=height, margin=dict(l=10, r=15, t=5, b=5),
                      xaxis_title=x, yaxis_title=y, legend=dict(orientation="h"))
    st.plotly_chart(fig, width='stretch', theme=None)


def sweep_lab():
    st.subheader("Can FFT magnitude distinguish a rising sweep from a falling one?")
    st.write("A runs from 20 to 180 Hz. B plays the same samples backwards. Compare the brightest paths.")
    length = st.sidebar.selectbox("Frame length (samples)", [100, 200, 400], index=1)
    fs = 1000
    t, up, down = sweep_pair()
    st.caption(f"2 seconds at 1,000 samples/s   •   Hann window   •   75% overlap   •   {length} ms frames   •   {fs/length:g} Hz bin spacing")
    data = {}
    for col, x, label in zip(st.columns(2), [up, down], ["A · Rising sweep", "B · Reversed sweep"]):
        times, freq, m = short_fft(x, fs, length)
        ridge = freq[m.argmax(axis=0)]
        data[label] = ridge
        with col:
            st.markdown(f"**{label}**")
            keep = freq <= 220
            db = 20 * np.log10(np.maximum(m[keep] / m.max(), 1e-6))
            fig = go.Figure(go.Heatmap(x=times, y=freq[keep], z=db, colorscale="Viridis",
                zmin=-60, zmax=0, colorbar=dict(title="dB"),hovertemplate="%{x:.3f} s · %{y} Hz · %{z:.1f} dB<extra></extra>"))
            draw(fig, "Frame centre (s)", "Frequency (Hz)", 300)
            st.write(f"First and last frame peaks: **{ridge[0]:g} → {ridge[-1]:g} Hz**")
    f, a = calculate_spectrum(up, fs)
    _, b = calculate_spectrum(down, fs)
    st.markdown("**Whole-record FFT magnitudes**")
    fig = go.Figure()
    for y, label, color, dash in [(a, "A", BLUE, "solid"), (b, "B", RED, "dash")]:
        fig.add_scatter(x=f[f<=220], y=y[f<=220], name=label, line=dict(color=color,dash=dash))
    draw(fig, "Frequency (Hz)", "Amplitude", 240)
    st.write(f"Maximum absolute difference across all bins: **{np.max(abs(a-b)):.2e}**. The curves overlap because reversing real samples preserves FFT magnitude. Phase can change.")
    st.caption("Each spectrogram uses its own peak as 0 dB. Frame peaks describe the centres of complete windows, so they do not reach the sweep endpoints.")
    st.download_button("Download frame peaks", pd.DataFrame({"seconds":times, **data}).to_csv(index=False), "sweep_peaks.csv")


def sampling_lab():
    st.subheader("Can a 90 Hz vibration look like 10 Hz?")
    st.write("A simulated machine vibration stays at 90 Hz. Change only the sampling rate.")
    fs = st.radio("Samples per second", [100, 150, 200, 500], horizontal=True)
    t, x, alias, observed = alias_case(fs)
    for col, label, value in zip(st.columns(3), ["Nyquist frequency", "Predicted peak", "Measured FFT peak"], [fs/2, alias, observed]):
        col.metric(label, f"{value:g} Hz")
    fine = np.linspace(0, .2, 2001)
    fig = go.Figure()
    fig.add_scatter(x=fine, y=np.cos(2*np.pi*90*fine), name="90 Hz source", line_color=BLUE)
    if alias != 90:
        fig.add_scatter(x=fine, y=np.cos(2*np.pi*alias*fine),name=f"{alias:g} Hz alternative",line=dict(color=RED,dash="dash"))
    fig.add_scatter(x=t[t<=.2], y=x[t<=.2], mode="markers", marker=dict(size=9,color="#111827"), name="Samples")
    draw(fig, "Time (s)", "Amplitude", 350)
    st.caption("The graph shows 0.2 s. The FFT uses the full one-second record after mean removal.")
    if alias != 90:
        st.warning("Both curves pass through every sample. These samples alone cannot distinguish the two sources.")
    else:
        st.success("The 90 Hz tone is below half the sampling rate. This single-tone experiment recovers its frequency.")
    st.write("For an actual sensor, choose a sufficient sampling rate and limit the input bandwidth before sampling.")
    st.download_button("Download vibration samples", pd.DataFrame({"seconds":t,"amplitude":x}).to_csv(index=False), "vibration.csv")
