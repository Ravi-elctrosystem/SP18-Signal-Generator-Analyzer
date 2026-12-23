import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from src.audio_dsp import compare_filters, response, FS, rms, score
from src.restore import adaptive


def panel(x, y, start, kind, cutoff, notch, source, balanced=None, selected=None):
    st.subheader("Which filter gets closest to the recording?")
    st.caption("All rows use the same noisy samples. Lower RMSE means less total error. The highest SNR may still sound muffled.")
    st.caption("Adaptive uses Balanced across the full band for comparison. Known-noise cancellation is excluded because it has extra information.")
    rows = compare_filters(x,y,cutoff,notch)
    if balanced is None:
        balanced = adaptive(y)
    before, after = score(x,y),score(x,balanced)
    rows.append(dict(filter="Adaptive",frequency_Hz=None,input_dB=before,output_dB=after,gain_dB=after-before,RMSE=rms(balanced-x)))
    if selected is not None:
        name, out = selected
        value = score(x,out)
        rows.append(dict(filter=name,frequency_Hz=None,input_dB=before,output_dB=value,gain_dB=value-before,RMSE=rms(out-x)))
        st.caption(f"{name} uses the current sidebar settings. Full settings are in the measurements CSV.")
    result = pd.DataFrame(rows)
    lp = result[result['filter']=="Low-pass"]
    winner = result.loc[result.output_dB.idxmax()]
    label = winner['filter']
    if label in ("Low-pass","Notch"):
        label += f" at {winner.frequency_Hz:.0f} Hz"
    st.markdown(f"**Highest SNR tested** · {label} · {winner.output_dB:.2f} dB ({winner.gain_dB:+.2f} dB vs. input)")
    fig = go.Figure(go.Scatter(x=lp.frequency_Hz,y=lp.output_dB,mode="lines+markers",
                         line_color="#14a99c",name="Low-pass"))
    for i,color in enumerate(["#89959f","#e99745"]):
        row = result.iloc[i]
        fig.add_scatter(x=[500,7000],y=[row.output_dB]*2,line=dict(color=color,dash="dash"),
                        name="Bypass" if i==0 else f"Notch at {notch} Hz")
    fig.add_scatter(x=[500,7000],y=[after,after],line=dict(color="#a47add",dash="dot"),name="Adaptive")
    if selected is not None:
        fig.add_scatter(x=[500,7000],y=[value,value],line=dict(color="#4285ed",dash="dashdot"),name=name)
    fig.update_layout(xaxis_title="Low-pass cutoff (Hz)", yaxis_title="Output SNR (dB)",
                      height=295,legend=dict(orientation="h"),margin=dict(t=15,b=5))
    st.plotly_chart(fig,width="stretch")
    with st.expander("Compare all measurements and filter responses"):
        st.dataframe(result.round(5),hide_index=True,width="stretch")
        f,low,stop = response(cutoff,notch)
        plot = go.Figure()
        for name,vals in [(f"LPF {cutoff} Hz",low),(f"Notch {notch} Hz",stop)]:
            plot.add_scatter(x=f,y=vals,name=name)
        plot.update_layout(height=320,xaxis_title="Frequency (Hz)",yaxis_title="Gain (dB)",
                           margin=dict(t=10,b=5),legend=dict(orientation="h"))
        st.plotly_chart(plot,width="stretch")
        st.caption("Theoretical forward-backward responses. The low-pass cutoff is about −6 dB after both passes. Notch Q = 30. Display floor = −120 dB.")
    result = result.assign(source=source,start_s=start,end_s=start+len(x)/FS,processing_Hz=FS,
                           interference=kind,seed=7 if kind in ("White noise","Taps") else None)
    st.download_button("Download comparison CSV",result.to_csv(index=False,float_format="%.7f"),
                       f"SP18_comparison_{start:g}s.csv","text/csv")
