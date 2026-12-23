from pathlib import Path
import pytest
import numpy as np
from streamlit.testing.v1 import AppTest
from src.audio_dsp import example,simulated_noise,score, wav, FS
from src.restore import adaptive, cancel, seeded_wav


@pytest.mark.parametrize("kind",["White noise","1 kHz tone"])
def test_cancellation(kind):
    x=example()
    n=simulated_noise(x,kind,5)
    assert np.max(abs(cancel(x+n,n)-x))<1e-14


@pytest.mark.parametrize("level",["Gentle","Balanced","Strong"])
def test_adaptive(level):
    x=example()[:-19]
    y=x+simulated_noise(x,"White noise",5)
    out=adaptive(y,level)
    assert out.shape==x.shape and score(x,out)>10
    assert np.allclose(adaptive(x,level,(4500,7000)),x,atol=1e-5)


def test_seed_match():
    x=example()
    n=simulated_noise(x,"White noise",5)
    recovered,c=seeded_wav(x+n)
    assert score(x,recovered)>30
    with pytest.raises(ValueError):
        seeded_wav(np.random.default_rng(123).normal(size=FS))


def test_modes():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=50).run()
    app.radio[0].set_value("Audio Processing Lab").run()
    app.selectbox[0].set_value("White noise").run()
    assert not app.exception
    app.selectbox[1].set_value("Known-noise cancellation").run()
    assert not app.exception and 'Maximum sample error' in app.success[0].value
