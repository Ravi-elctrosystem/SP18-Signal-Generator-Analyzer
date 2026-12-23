# SP18 | Signal Generator and Analyzer
EE4999 • Ravi Shankar Kumar (25f2100378) and Bikky Gupta (25f2100369)

Local final candidate built from the archived mid-term package. It runs independently of the public deployment. Python 3.12 recommended.

## Windows 11
Extract the ZIP. In VS Code open the folder containing app.py. Open a PowerShell terminal there.
Run these commands one at a time. Internet is needed for the first installation.

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe -m pytest -q
    .\.venv\Scripts\python.exe -m streamlit run app.py

Use the displayed local link. Stop with Ctrl+C. For another demo only repeat the last command.
No external account, secrets, hardware or cloud hosting required after installation.

## Live sequence
1. Signal generator → Sine, amplitude 2, 10 Hz, phase 0°, 1000 samples/s, 1 second. Check RMS 1.4142 and 10 Hz. Export CSV.
2. Two tones → 10 Hz + 40 Hz. Expect amplitudes 2 and 1. Keep both below Nyquist and separate for this test.
3. Square → change duty to 25%. Mean shifts toward −1 while RMS stays 2. Small transition errors are possible.
4. Sinc → B=10. Pulse centre 0.5 s. First zeros at 0.4 and 0.6 s. This is a truncated pulse.
5. Sweep comparison → select 200 samples. Compare the sloping paths with the overlapping FFT curves. Export frame peaks.
6. Sampling and aliasing → select 100, 150, 200 and 500. Read 10, 60, 90 and 90 Hz.

## Source map
app.py handles controls, mixing, noise, measurements, plots and output. lab.py presents the two controlled experiments.
src/signal_generator.py returns time first, then amplitude. src/signal_analyzer.py computes statistics and one-sided FFT.
src/experiments.py contains the three short functions behind both experiments. Run python verify.py for the numerical tables after activating the environment or use the same interpreter as above.
No field data are used. Spectrogram colours are relative amplitude in dB. The generator guard checks the fundamental, not all harmonics. This is a teaching simulation.

## Audio Processing Lab
For Windows, extract into a NEW folder and double-click START_SP18.bat. It installs SoundFile alongside the original dependencies. Expect 46 tests. Use Chrome at the address printed by the launcher. Keep the terminal open.

1. Choose Audio Processing Lab. Start with Demo clip. At low volume play Reference, Filter input and Filter output. The default interference is a synthetic 1 kHz tone and the notch removes a narrow band around it. Check the peak at 1 kHz. The example goes from 5.00 to about 39.54 dB SNR.
2. Choose Microphone. Allow microphone access for the local site, record 5 to 10 seconds of speech, then stop. Analysis runs on the finished clip. If unavailable, choose Upload and select a mono or stereo WAV or MP3 up to 25 MB. Export a PCM WAV from your recorder if an MP3 cannot be decoded. Use only audio you have permission to process.
3. Choose None and Bypass to inspect your recording unchanged after mono conversion and resampling. For a controlled experiment, add White noise at 5 dB. Choose Low-pass at 3400 Hz. Switch between filter input and output in the plot selector. Compare SNR and listen for softened consonants. Try a 1000 Hz cutoff to hear more distortion.
4. Download the output WAV and measurements CSV. Save a separate CSV for each setting. Reopen the source to repeat a test. A 16 kHz processing rate limits the frequency range to 8 kHz. Stereo averaging can cancel opposite-phase channels. Start and duration select a segment anywhere in the file (default 20 seconds, maximum 60). The last segment ends at the end of the recording if shorter.
5. Local use keeps processing on the computer running the app. No automatic audio file archive is created by this code. Do not upload private recordings to a shared server.

### Viva in brief
We compare a recording with two versions of itself. For input SNR the error is the added noise. For output SNR the error includes residual noise plus changes to the useful recording. An imperfect filter may lower SNR. The program does not claim to measure pre-existing room noise or diagnose a machine.

src/audio_dsp.py contains decoding, resampling, noise scaling, filtering, SNR, WAV encoding and STFT. audio_lab.py connects these operations to Streamlit. tests/test_audio.py adds 10 test cases. tests/test_compare.py adds 8 more. No additional cloud service or API key is needed.

## Comparing filters
One reference segment and one noisy input are shared by every row. White noise uses seed 7.
The 11 fixed low-pass cutoffs are 500, 1000, 1500, 2000, 2500, 3000, 3400, 4000, 5000, 6000 and 7000 Hz. A different slider value adds one more trial.
The adjustable notch has Q=30. Bypass leaves the signal unchanged. RMSE is the RMS of output minus reference.
SNR in dB is 20 log10(reference RMS / RMSE). For one reference the lowest RMSE and highest SNR rank identically.
The best tested value is specific to the clip and noise. It is not a claim about perceived audio quality.
The WAV and stage measurements follow the sidebar setting. The comparison export covers the full sweep.
The graphs show time relative to the selected segment. The export records source start and end in seconds.
For the built-in 3 s demo, use the entire clip. Microphone and file modes accept 0.25 to 60 seconds per selection.

## Restoration experiment
- Adaptive uses only the noisy audio. Estimate stationary white noise from the lower quartile of STFT power, smooth the local power, and apply a soft Wiener-style gain floor to the selected frequency band. Use 1024-sample Hann frames, 256-sample hops, original phase and inverse STFT. Low-level instruments can be attenuated. Band transitions are approximate because of frame overlap. The comparison chart uses full-band Balanced regardless of playback settings.
- Known-noise cancellation stores the actual synthesized noise n before mixing and returns (x+n)-n. The cancellation function receives the noisy signal and the synchronized noise only. This is a controlled demonstration, excluded from filter rankings. Only the app's mono reference at 16 kHz is compared. Floating-point subtraction can leave tiny differences. The app checks the two encoded WAVs for equality.
- Recover seed-7 WAV works on an unedited mono 16 kHz noisy WAV starting at sample zero with interference set to None. It regenerates unit noise n and estimates its gain from the projection sum(y*n)/sum(n*n). A correlation check declines weak matches. Correlation is not proof of provenance. Quantization, clipping, imperfect gain estimation, time shifts and compression can prevent exact restoration. This is not a generic denoiser.
- For the viva, distinguish preservation of known synchronized noise from estimation of unknown noise. In the first case the extra information is why recovery can be exact. The automatic filter table only compares methods that process the noisy signal without the stored noise.

## Selective noise reduction
For a microphone recording or a file choose None under Add interference. Start with one filter. Choose the lowest strength that controls the disturbance. A high output level alone cannot establish intelligibility.

| Setting | Purpose | What to listen for |
|---|---|---|
| De-click | Short taps across many frequencies | Lost consonants or drum hits |
| Wind reduction | Bass rumble, default cutoff 90 Hz | Thinner voices and bass |
| Adaptive | Steady broadband hiss | Soft sounds disappearing |
| Combined | De-click, then high-pass, then Adaptive | Cumulative changes to speech |
| Notch | One stable tone | Reduced musical notes close to the selected frequency |

The fourth player and purple trace show the input minus output. This difference can include speech. The same playback gain applies to all four clips. Measurements use floating-point samples before WAV scaling. The CSV leaves SNR blank for natural recordings without a separate clean reference.

src/selective.py uses 256-sample Hann frames with a 32-sample hop at 16 kHz. Each bin is compared with a local median spanning approximately 120 ms. When many bins rise together the algorithm smoothly reduces the suspect components. Wind reduction uses a third-order Butterworth high-pass, forward and backward. The displayed design cutoff gives approximately -6 dB after both passes. Wind noise above that frequency can remain.

## Reproducible demo
In Demo clip choose 5 dB input SNR. Taps uses short synthetic noise bursts every half second. Rumble uses 35 Hz and 55 Hz tones. The following measurements apply only to the built-in three-second harmonic signal.

| Interference | Filter | Output SNR |
|---|---|---|
| Taps | De-click, Balanced | 17.92 dB |
| Rumble | Wind reduction, 90 Hz | 38.78 dB |
| 1 kHz tone | Notch, 1000 Hz | 39.54 dB |

For each run compare with Bypass at the same input SNR. The comparison table adds the active selective mode to the baseline methods. Download measurements to retain the settings. Exact known-noise cancellation requires the simulated interference samples and is excluded from rankings.
