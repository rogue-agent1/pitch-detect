#!/usr/bin/env python3
"""pitch_detect - Pitch detection via autocorrelation and zero-crossing."""
import sys, math

def autocorrelate(signal, min_freq=50, max_freq=2000, sample_rate=44100):
    min_lag = sample_rate // max_freq
    max_lag = sample_rate // min_freq
    max_lag = min(max_lag, len(signal) // 2)
    if min_lag >= max_lag:
        return 0
    best_lag = min_lag
    best_corr = -float('inf')
    for lag in range(min_lag, max_lag):
        corr = sum(signal[i] * signal[i + lag] for i in range(len(signal) - lag))
        if corr > best_corr:
            best_corr = corr
            best_lag = lag
    return sample_rate / best_lag

def zero_crossing_rate(signal, sample_rate=44100):
    crossings = sum(1 for i in range(1, len(signal)) if (signal[i-1] >= 0) != (signal[i] >= 0))
    duration = len(signal) / sample_rate
    return crossings / (2 * duration) if duration > 0 else 0

def freq_to_note(freq):
    if freq <= 0:
        return "?"
    notes = ["C","C#","D","D#","E","F","F#","G","G#","A","A#","B"]
    midi = 69 + 12 * math.log2(freq / 440)
    note_idx = round(midi) % 12
    octave = round(midi) // 12 - 1
    cents = (midi - round(midi)) * 100
    return f"{notes[note_idx]}{octave}", round(cents, 1)

def test():
    sr = 44100
    # generate 440 Hz sine (A4)
    duration = 0.1
    n = int(sr * duration)
    signal = [math.sin(2 * math.pi * 440 * i / sr) for i in range(n)]
    freq = autocorrelate(signal, sample_rate=sr)
    assert abs(freq - 440) < 5
    note, cents = freq_to_note(freq)
    assert note == "A4"
    assert abs(cents) < 5
    # zero crossing
    zcr = zero_crossing_rate(signal, sr)
    assert abs(zcr - 440) < 10
    # 261.6 Hz = C4
    signal2 = [math.sin(2 * math.pi * 261.6 * i / sr) for i in range(n)]
    freq2 = autocorrelate(signal2, sample_rate=sr)
    assert abs(freq2 - 261.6) < 5
    note2, _ = freq_to_note(freq2)
    assert note2 == "C4"
    print("OK: pitch_detect")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test()
    else:
        print("Usage: pitch_detect.py test")
