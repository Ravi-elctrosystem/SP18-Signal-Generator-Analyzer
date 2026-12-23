"""Offline audio experiment. Arrays contain mono samples at 16 kHz."""
from io import BytesIO
from math import gcd
import numpy as np
import soundfile as sf
from scipy import signal

FS = 16000
SECONDS = 20


def clip_info(data):
    if len(data)>25*1024**2:
        raise ValueError("Choose a clip under 25 MB.")
    try:
        with sf.SoundFile(BytesIO(data)) as f:
            return f.frames/f.samplerate
    except (sf.SoundFileError, OSError, RuntimeError) as exc:
        raise ValueError("Could not read this file. Try PCM WAV.") from exc


def read_clip(data, start=0, duration=SECONDS):
    if start < 0 or not 0.25 <= duration <= 60:
        raise ValueError("Choose a start at or after zero and a duration of 0.25 to 60 seconds.")
    if len(data) > 25 * 1024**2:
        raise ValueError("Choose a clip under 25 MB.")
    try:
        with sf.SoundFile(BytesIO(data)) as f:
            rate, channels = f.samplerate, f.channels
            if not 8000 <= rate <= 96000 or channels not in (1, 2):
                raise ValueError("Use an 8–96 kHz mono or stereo file.")
            offset = round(start * rate)
            length = round(duration * rate)
            if offset >= f.frames:
                raise ValueError("Start must be before the end of the file.")
            f.seek(offset)
            raw = f.read(length + 1, always_2d=True)
    except (sf.SoundFileError, OSError, RuntimeError) as exc:
        raise ValueError("Could not decode this clip. Try exporting it as PCM WAV.") from exc
    limited = len(raw) > length
    x = raw[:length].mean(axis=1)
    if len(x) < rate / 4 or not np.isfinite(x).all():
        raise ValueError("Use a valid recording at least 0.25 s long.")
    if rate != FS:
        factor = gcd(rate, FS)
        x = signal.resample_poly(x, FS // factor, rate // factor)
    if np.max(abs(x)) < 1e-6 or np.max(abs(x)) > 100:
        raise ValueError("The mono recording is silent or out of range. Try another clip.")
    return x, rate, channels, limited


def example():
    t = np.arange(3 * FS) / FS
    # A known harmonic signal with a changing envelope, not a voice recording.
    env = np.sin(2 * np.pi * t) ** 2
    return env * (0.45*np.sin(2*np.pi*220*t) + 0.2*np.sin(2*np.pi*440*t))


def rms(x):
    return np.sqrt(np.mean(x*x))


def simulated_noise(x, kind, snr_db):
    if kind == "None":
        return np.zeros_like(x)
    t = np.arange(len(x))/FS
    if kind == "White noise":
        noise = np.random.default_rng(7).normal(size=len(x))
    elif kind == "Taps":
        noise = np.zeros(len(x))
        rng = np.random.default_rng(7)
        for i in range(min(len(x)//2, FS//3), len(x), FS//2):
            n = min(320, len(x)-i)
            noise[i:i+n] = rng.normal(size=n)*np.exp(-np.arange(n)/75)
    elif kind == "Rumble":
        noise = np.sin(2*np.pi*35*t) + .4*np.sin(2*np.pi*55*t)
    else:
        noise = np.sin(2*np.pi*1000*t)
    scale = rms(x) / (rms(noise) * 10**(snr_db / 20))
    return scale*noise


def add_noise(x, kind, snr_db):
    return x + simulated_noise(x, kind, snr_db)


def process(y, mode, cutoff=3400, notch=1000):
    if mode == "Bypass":
        return y.copy()
    if mode in ("1 kHz notch","Notch"):
        b, a = signal.iirnotch(notch, Q=30, fs=FS)
        return signal.filtfilt(b, a, y)
    sos = signal.butter(4, cutoff, btype="lowpass", fs=FS, output="sos")
    return signal.sosfiltfilt(sos, y)


def score(reference, measured):
    error = rms(measured - reference)
    if error == 0:
        return np.inf
    return 20*np.log10(rms(reference)/error)


def wav(x, gain):
    buf = BytesIO()
    sf.write(buf, x*gain, FS, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def spectrogram(x):
    f, t, z = signal.stft(x, fs=FS, nperseg=512, noverlap=384,
                          window="hann", boundary=None, padded=False)
    return f, t, 20*np.log10(np.maximum(np.abs(z), 1e-6))


def compare_filters(x, y, cutoff=3400, notch=1000):
    """Every row uses the same reference and exactly the same noisy samples."""
    rows = []
    before = score(x, y)
    def measure(label, hz, output):
        value = score(x, output)
        rows.append(dict(filter=label, frequency_Hz=hz, input_dB=before,
                         output_dB=value, gain_dB=value-before if np.isfinite(before) else None,
                         RMSE=rms(output-x)))
    measure("Bypass", None, y)
    measure("Notch", notch, process(y,"Notch",notch=notch))
    for hz in sorted({500,1000,1500,2000,2500,3000,3400,4000,5000,6000,7000,cutoff}):
        measure("Low-pass", hz, process(y,"Low-pass",hz))
    return rows


def response(cutoff, notch):
    # Forward-backward filtering squares the single-pass magnitude.
    f = np.arange(8001)
    b,a = signal.iirnotch(notch,30,fs=FS)
    sos = signal.butter(4,cutoff,fs=FS,output="sos")
    lp = signal.sosfreqz(sos,worN=f,fs=FS)[1]
    bandstop = signal.freqz(b,a,worN=f,fs=FS)[1]
    return f, *(40*np.log10(np.maximum(abs(h),0.001)) for h in (lp, bandstop))
