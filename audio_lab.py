import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from src.audio_dsp import FS, read_clip, example, rms, add_noise, process, score, wav, spectrogram
from src.selective import MODES, selective
from src.restore import adaptive, cancel, seeded_wav
from src.audio_dsp import simulated_noise
from src.signal_analyzer import calculate_spectrum

COLORS = ["#008579", "#ce6524", "#4261bf", "#ab70cf"]


def audio_lab():
    from src.audio_dsp import clip_info
    from comparisons import panel
    start = 0.0
    st.subheader("Audio Processing Lab")
    st.write("Compare the recording, filtered sound and what the filter removed.")
    source = st.radio("Audio source", ["Demo clip", "Microphone", "Upload"], horizontal=True)
    if source == "Demo clip":
        x = example()
        st.caption("Synthetic 220 Hz and 440 Hz tones with changing amplitude. No microphone needed.")
    else:
        st.caption("Use a short clip you have permission to process. Select any segment up to 60 seconds. Processing uses mono audio at 16 kHz. A hosted app sends the recording to its server.")
        if source == "Microphone":
            file = st.audio_input("Record a sentence, then press Stop", sample_rate=FS)
        else:
            file = st.file_uploader("WAV or MP3 · up to 25 MB", type=["wav","mp3"])
        if file is None:
            return
        try:
            data = file.getvalue()
            total = clip_info(data)
            if total < 0.25:
                raise ValueError("Select at least 0.25 seconds of audio.")
            st.caption(f"Recording length · {total:.2f} s. For 00:45–01:05, enter 45 and 20.")
            left,right = st.columns(2)
            start = left.number_input("Start (seconds)",0.0,max(0.,total-0.25),0.0,step=1.,format="%.3f")
            duration = right.number_input("Duration (seconds)",0.25,60.0,20.0,step=1.)
            x, rate, channels, limited = read_clip(data,start,duration)
        except ValueError as err:
            st.error(str(err))
            return
        st.caption(f"Source: {rate:,} samples/s · {channels} channel(s)" + f" · analysing {start:.3f}–{start+len(x)/FS:.3f} s")
    st.sidebar.subheader("Audio controls")
    kind = st.sidebar.selectbox("Add interference", ["1 kHz tone", "White noise", "None", "Taps", "Rumble"], index=0 if source=="Demo clip" else 2, key="noise_"+source)
    target = st.sidebar.slider("Input SNR (dB)", -5, 30, 5, disabled=kind=="None")
    choices = ["Notch", "Low-pass", "Bypass", "Adaptive", *MODES]
    if kind != "None":
        choices.append("Known-noise cancellation")
    elif source == "Upload":
        choices.append("Recover seed-7 WAV")
    mode = st.sidebar.selectbox("Filter", choices, index={"1 kHz tone":0,"White noise":3,"None":4,"Taps":4,"Rumble":5}[kind], key="mode_"+kind+source)
    strength, band = "Balanced", (0, 8000)
    level, hz = "Balanced", 90
    hiss = mode in ("Adaptive", "Combined")
    if mode=="Combined":
        st.caption("Combined runs De-click, Wind reduction and Adaptive in that order. Try a single filter first to preserve more detail.")
    if mode in ("De-click","Combined"):
        level = st.sidebar.radio("Tap suppression",["Gentle","Balanced","Strong"], index=1)
        st.sidebar.caption("Targets short broadband peaks. Strong settings can soften consonants and drums.")
    if mode in ("Wind reduction","Combined"):
        hz = st.sidebar.slider("Rumble cutoff (Hz)",40,250,90,5)
        st.sidebar.caption("Higher cutoffs reduce more bass and can thin a voice.")
    if hiss:
        strength = st.sidebar.radio("Hiss reduction",["Gentle","Balanced","Strong"],index=1)
        band = st.sidebar.slider("Denoise band (Hz)",0,8000,(0,8000),100)
        st.caption("Adaptive estimates broadband hiss from the filter input alone. The selected band controls where spectral gain is applied. For a single whistle use Notch.")
    cutoff = st.sidebar.slider("Low-pass cutoff (Hz)", 500, 7000, 3400, 100, disabled=mode!="Low-pass" and kind=="None")
    notch = st.sidebar.slider("Notch centre (Hz)",50,7500,1000,10)
    st.sidebar.caption("The added tone stays at 1000 Hz. Change the notch to study mistuning.")
    if hiss and band[0]>=band[1]:
        st.warning("Widen the selected frequency band.")
        return
    added = simulated_noise(x,kind,target)
    y = x + added
    if mode=="Known-noise cancellation":
        z = cancel(y,added)
        st.info("Controlled demonstration only. Subtracting the exact synchronized samples added by this app removes only simulated interference. Existing background sound remains.")
    elif mode=="Recover seed-7 WAV":
        if start != 0 or rate != FS or channels != 1 or not file.name.lower().endswith(".wav"):
            st.warning("Upload the original SP18 noisy mono 16 kHz WAV at start 0. Do not use a filtered or re-encoded file.")
            return
        try:
            z, corr = seeded_wav(y)
        except ValueError as err:
            st.warning(str(err))
            return
        st.info(f"Seed-7 correlation {corr:.3f}. This mode estimates the level of SP18 white noise from an aligned export. The uploaded WAV is noisy, so clean-reference SNR is unavailable.")
    elif mode in MODES:
        z = selective(y,mode,level,hz,strength,band)
    elif mode=="Adaptive":
        if band[0]>=band[1]:
            st.warning("Widen the selected frequency band.")
            return
        z = adaptive(y,strength,band)
    else:
        z = process(y,mode,cutoff,notch)
    names = ["Reference","Filter input","Filter output"]
    names.append("Removed sound")
    stages = [x,y,z,y-z]
    gain = min(1.0,0.96/max(np.max(abs(a)) for a in stages))
    before, after = score(x,y), score(x,z)
    a,b,c,d = st.columns(4)
    a.metric("Duration",f"{len(x)/FS:.2f} s")
    b.metric("Reference RMS",f"{rms(x):.4f}")
    fmt = lambda v: "Numerical match" if v>250 else f"{v:.2f} dB" if np.isfinite(v) else "Exact match"
    c.metric("Input SNR",fmt(before) if kind!="None" else "No added noise")
    d.metric("Output SNR",fmt(after) if kind!="None" else "—",f"{after-before:+.2f} dB" if kind!="None" and np.isfinite(after) and after<250 else None)
    st.caption("SNR uses the input recording as reference. Any existing background sound is part of that reference. A negative gain means the filter increased the total error.")
    encoded = [wav(a,gain) for a in stages]
    if mode=="Known-noise cancellation":
        st.success(f"Maximum sample error {np.max(abs(z-x)):.2e} · 16-bit WAV match: {'Yes' if encoded[0]==encoded[2] else 'No'}")
    if kind=="None":
        st.caption("Reference here means the uploaded or recorded audio. There is no separate clean ground truth.")
    for col, name, clip in zip(st.columns(4),names,encoded):
        col.markdown("**"+name+"**")
        col.audio(clip,format="audio/wav")
    st.caption("Removed sound = filter input − output. If words are audible here, try a gentler setting. Peak changes alone cannot measure speech quality.")
    a,b,c = st.columns(3)
    a.metric("Input peak",f"{max(abs(y)):.4f}")
    b.metric("Output peak",f"{max(abs(z)):.4f}")
    c.metric("Removed RMS",f"{rms(y-z):.5f}")
    st.caption(f"Start at low volume. All players and the WAV download use the same gain ({gain:.3f}×). Measurements use the unscaled arrays.")
    if kind!="None":
        panel(x,y,start,kind,cutoff,notch,source, z if mode=="Adaptive" and strength=="Balanced" and band==(0,8000) else None, (mode,z) if mode in MODES else None)
    st.subheader("Inspect the selected filter")
    focus = st.radio("Show spectrogram and waveform for",names,index=2,horizontal=True)
    idx = names.index(focus)
    u = stages[idx]
    spectra = [calculate_spectrum(a,FS) for a in stages]
    fig = go.Figure()
    for name,col,(freq,mag) in zip(names,COLORS,spectra):
        # Keep the strongest bin in each display interval.
        step = max(1,len(mag)//3500)
        padded = np.pad(mag,(0,(-len(mag))%step),constant_values=-1).reshape(-1,step)
        bins = np.arange(len(padded))*step + padded.argmax(axis=1)
        fig.add_scatter(x=freq[bins],y=20*np.log10(np.maximum(mag[bins],1e-6)),
                        name=name,line=dict(color=col,width=1.6))
    fig.update_layout(title="FFT comparison · click a legend item to hide it",height=340,
        xaxis_title="Frequency (Hz)",yaxis_title="Amplitude (dB re 1)",legend=dict(orientation="h"),margin=dict(t=55,b=15))
    st.plotly_chart(fig,width="stretch")
    f,t,m = spectrogram(u)
    fig = go.Figure(go.Heatmap(x=t,y=f,z=m,colorscale="Viridis",zmin=-95,zmax=0,colorbar=dict(title="dB")))
    fig.update_layout(title=focus+" · spectrogram",height=310,xaxis_title="Time (s)",yaxis_title="Frequency (Hz)",margin=dict(t=50,b=15))
    st.plotly_chart(fig,width="stretch")
    # Keep both extrema in each time interval to retain brief peaks.
    groups=np.array_split(np.arange(len(u)), min(len(u),2400))
    ix=np.sort([i for g in groups for i in (g[np.argmin(u[g])],g[np.argmax(u[g])])])
    wave=go.Figure(go.Scatter(x=ix/FS,y=u[ix],line=dict(color=COLORS[idx],width=1)))
    wave.update_layout(title=focus+" · waveform",height=260,xaxis_title="Time (s)",yaxis_title="Amplitude",margin=dict(t=50,b=15))
    st.plotly_chart(wave,width="stretch")
    table = pd.DataFrame([dict(stage=n, rms=rms(a), peak=np.max(abs(a)), error_rms=rms(a-x) if kind!="None" and n!="Removed sound" else None,
        tap_level=level if mode in ("De-click","Combined") else None,
        rumble_Hz=hz if mode in ("Wind reduction","Combined") else None,
        sample_rate_Hz=FS, playback_gain=gain, source=source, target_dB=target if kind!="None" else None,
        strength=strength if hiss else None,band_Hz=str(band) if hiss else None, start_s=start, end_s=start+len(x)/FS, noise=kind, filter=mode, notch_Hz=notch if mode=="Notch" else None, cutoff_Hz=cutoff if mode=="Low-pass" else None,
        snr_dB=score(x,a) if kind!="None" and n not in ("Reference","Removed sound") else None)
        for n,a in zip(names,stages)])
    left,right=st.columns(2)
    st.download_button("Download filter input WAV",encoded[1],"SP18_input.wav","audio/wav")
    st.download_button("Download removed sound WAV",encoded[3],"SP18_removed.wav","audio/wav")
    left.download_button("Download output WAV",encoded[2],"SP18_output.wav","audio/wav")
    right.download_button("Download measurements CSV",table.to_csv(index=False),"SP18_audio.csv","text/csv")
    with st.expander("How to explain this experiment"):
        st.write("We scale the added noise to a chosen input SNR. A narrow notch targets a 1,000 Hz whistle. A fourth-order Butterworth low-pass attenuates high frequencies, including some useful speech. Bypass leaves the input unchanged.")
        st.write("De-click looks for sudden increases across many frequencies in 16 ms frames. Wind reduction targets low rumble. The notch, high-pass and low-pass filters run forward and backward on a finished clip. This removes phase delay but squares the magnitude response. Edge effects remain. SNR = 20 log10(reference RMS / error RMS).")
        st.write("The FFT removes DC. The spectrogram uses Hann frames of 512 samples (32 ms) and hops of 128 samples (8 ms). Both displays use a reference amplitude of 1. Only the plotted curves are reduced for display.")
