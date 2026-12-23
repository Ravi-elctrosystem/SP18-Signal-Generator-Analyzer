from io import BytesIO
from pathlib import Path
import numpy as np
import soundfile as sf
import pytest
from streamlit.testing.v1 import AppTest
from src.audio_dsp import FS, read_clip, example, rms, add_noise, process, score, wav, spectrogram


@pytest.mark.parametrize("kind,mode,minimum",[("1 kHz tone","1 kHz notch",35),("White noise","Low-pass",8)])
def test_gain(kind,mode,minimum):
    x=example()
    y=add_noise(x,kind,5)
    assert score(x,y)==pytest.approx(5)
    assert score(x,process(y,mode))>minimum
    assert np.array_equal(process(y,"Bypass"),y)


def test_output():
    x=example()
    y,fs,c,limited=read_clip(wav(x,1))
    assert (fs,c,limited)==(FS,1,False)
    assert np.max(abs(x-y))<1/32000
    f,t,m=spectrogram(x)
    assert m.shape==(257,len(t))
    assert abs(f[m.mean(axis=1).argmax()]-220)<20


@pytest.mark.parametrize("fmt",["WAV","MP3"])
def test_stereo(fmt):
    buf=BytesIO()
    x=np.sin(2*np.pi*250*np.arange(44100)/44100)*.5
    sf.write(buf,np.column_stack([x,x]),44100,format=fmt)
    samples,rate,c,_=read_clip(buf.getvalue())
    assert rate==44100 and c==2 and abs(len(samples)-FS)<2
    assert abs(rms(samples)-.354)<.05


def test_clip_length():
    y,_,_,limited=read_clip(wav(np.tile(example(),8),1))
    assert limited and len(y)==20*FS


@pytest.mark.parametrize("data",[b"not an audio file",wav(np.zeros(5000),1),wav(np.ones(400),1)])
def test_invalid(data):
    with pytest.raises(ValueError):
        read_clip(data)


def test_audio_app():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=40).run()
    app.radio[0].set_value("Audio Processing Lab").run()
    assert not app.exception
    assert next(m.value for m in app.metric if m.label=='Output SNR')=='39.54 dB'
