import numpy as np
import pytest
from src.audio_dsp import FS, wav, read_clip, clip_info, example, compare_filters, response, add_noise


def test_select():
    data=wav(example(),1)
    assert clip_info(data)==3
    x=read_clip(data,1,.5)[0]
    np.testing.assert_allclose(x,example()[FS:FS+FS//2],atol=.00004)


def test_end():
    x=read_clip(wav(example(),1),2.5,5)[0]
    assert len(x)==FS//2


def test_long():
    x=read_clip(wav(np.tile(example(),21),1),2,60)[0]
    assert len(x)==60*FS


@pytest.mark.parametrize("start,length",[(3,1),(-1,1),(0,61)])
def test_bad_bounds(start,length):
    with pytest.raises(ValueError):
        read_clip(wav(example(),1),start,length)


def test_adjustable_notch():
    x=example()
    y=add_noise(x,"1 kHz tone",5)
    rows=compare_filters(x,y,2300,1000)
    assert len(rows)==14
    assert rows[0]['gain_dB']==0
    assert rows[1]['output_dB']>compare_filters(x,y,2300,1500)[1]['output_dB']+20
    assert rows[1]['RMSE']<rows[0]['RMSE']


def test_response():
    f,low,notch=response(3400,1000)
    assert low[3400]==pytest.approx(-6.0206,abs=.001)
    assert notch[1000]<-100
