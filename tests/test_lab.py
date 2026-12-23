from pathlib import Path
import numpy as np
import pytest
from src.experiments import sweep_pair, short_fft, alias_case
from src.signal_analyzer import calculate_spectrum
from src.signal_generator import generate_signal
from streamlit.testing.v1 import AppTest


@pytest.mark.parametrize("fs,expected", [(100,10),(150,60),(200,90),(500,90)])
def test_alias(fs, expected):
    t, x, theory, measured = alias_case(fs)
    assert theory == measured == expected
    assert np.allclose(x, np.cos(2*np.pi*expected*t), atol=1e-11)


@pytest.mark.parametrize("length", [100,200,400])
def test_direction(length):
    t, a, b = sweep_pair()
    assert np.max(abs(calculate_spectrum(a,1000)[1] - calculate_spectrum(b,1000)[1])) < 1e-12
    for x, direction in [(a,1),(b,-1)]:
        times, f, m = short_fft(x,1000,length)
        peaks = f[m.argmax(axis=0)]
        expected = 100 + direction*160*(times/t[-1]-.5)
        assert max(abs(peaks-expected)) <= 1000/length


def test_duty():
    t,x = generate_signal("Square",2,10,1000,1,1,duty=.25)
    assert np.mean(x>0)==.25


def test_dashboard():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=30).run()
    assert not app.exception
    assert app.metric[1].value == '1.4142'
    assert '10.00 Hz' in app.info[0].value
    for mode in ['Sweep comparison','Sampling and aliasing']:
        app.radio[0].set_value(mode).run()
        assert not app.exception


def test_sinc():
    _,x = generate_signal("Sinc",2,10,1000,1)
    assert x[500] == 2
    assert np.allclose(x[[400,600]],0)


def test_mix_and_noise():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"),default_timeout=30).run()
    app.selectbox[0].set_value("Two tones").run()
    assert app.metric[1].value == "1.5811"
    app.selectbox[0].set_value("Sine").run()
    app.checkbox[0].check().run()
    assert app.metric[1].value == "1.4163"
    assert not app.exception
