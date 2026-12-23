from pathlib import Path
import numpy as np
import pytest
from streamlit.testing.v1 import AppTest
from src.audio_dsp import add_noise, example, score
from src.selective import MODES, selective, wind, declick


@pytest.mark.parametrize("kind,mode", [("Taps","De-click"),("Rumble","Wind reduction")])
def test_recovery(kind,mode):
    x = example()
    y = add_noise(x,kind,5)
    assert score(x,selective(y,mode)) > score(x,y)+8


@pytest.mark.parametrize("mode",MODES)
def test_length_and_silence(mode):
    x = np.zeros(4011)
    np.testing.assert_allclose(selective(x,mode),x,atol=1e-12)
    x[111:115] = .5
    out = selective(x,mode)
    assert len(out)==len(x) and np.all(np.isfinite(out))


def test_settings():
    with pytest.raises(ValueError):
        wind(example(),0)
    x = add_noise(example(),"Taps",5)
    assert abs(declick(x,"Strong")).max()<abs(declick(x,"Gentle")).max()


def test_selective_interface():
    app=AppTest.from_file(str(Path(__file__).resolve().parents[1]/"app.py"),default_timeout=60).run()
    app.radio[0].set_value("Audio Processing Lab").run()
    for noise,mode in [("Taps","De-click"),("Rumble","Wind reduction"),("None","Combined")]:
        app.selectbox[0].set_value(noise).run()
        app.selectbox[1].set_value(mode).run()
        assert not app.exception
        assert len(app.get("audio"))==4
        assert any(m.label=="Removed RMS" and float(m.value)>0 for m in app.metric)
    assert next(m.value for m in app.metric if m.label=="Output SNR")=="—"
    next(r for r in app.radio if "Removed sound" in r.options).set_value("Removed sound").run()
    assert not app.exception
