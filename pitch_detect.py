#!/usr/bin/env python3
"""pitch_detect - Pitch detection using autocorrelation and zero-crossing."""
import sys, math

def generate_sine(freq, duration=0.1, sr=44100):
    return [math.sin(2 * math.pi * freq * t / sr) for t in range(int(sr * duration))]

def zero_crossing_rate(samples, sr=44100):
    crossings = sum(1 for i in range(1, len(samples)) if samples[i-1] * samples[i] < 0)
    duration = len(samples) / sr
    return crossings / (2 * duration) if duration > 0 else 0

def autocorrelation_pitch(samples, sr=44100, min_freq=50, max_freq=2000):
    min_lag = sr // max_freq
    max_lag = sr // min_freq
    max_lag = min(max_lag, len(samples) // 2)
    if min_lag >= max_lag:
        return 0
    n = len(samples)
    # Compute autocorrelation
    corrs = []
    for lag in range(min_lag, max_lag):
        corr = sum(samples[i] * samples[i + lag] for i in range(n - lag))
        corrs.append((lag, corr))
    if not corrs:
        return 0
    # Find first peak (not global max — avoids subharmonic confusion)
    best_lag = corrs[0][0]
    best_corr = corrs[0][1]
    for i in range(1, len(corrs) - 1):
        lag, c = corrs[i]
        if c > corrs[i-1][1] and c > corrs[i+1][1] and c > 0:
            best_lag = lag
            best_corr = c
            break
    return sr / best_lag if best_lag > 0 else 0

def freq_to_note(freq):
    if freq <= 0:
        return "?"
    notes = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    midi = 69 + 12 * math.log2(freq / 440)
    note_idx = round(midi) % 12
    octave = round(midi) // 12 - 1
    cents = (midi - round(midi)) * 100
    return f"{notes[note_idx]}{octave} ({cents:+.0f}c)"

def rms(samples):
    if not samples:
        return 0
    return math.sqrt(sum(s*s for s in samples) / len(samples))

def test():
    s440 = generate_sine(440, 0.1)
    detected = autocorrelation_pitch(s440)
    assert abs(detected - 440) < 5, f"Expected ~440, got {detected}"
    s261 = generate_sine(261.63, 0.1)
    detected2 = autocorrelation_pitch(s261)
    assert abs(detected2 - 261.63) < 5, f"Expected ~261.63, got {detected2}"
    zcr = zero_crossing_rate(s440)
    assert abs(zcr - 440) < 20, f"ZCR expected ~440, got {zcr}"
    note = freq_to_note(440)
    assert "A4" in note
    note2 = freq_to_note(261.63)
    assert "C4" in note2
    r = rms(s440)
    assert 0.6 < r < 0.8
    silence = [0.0] * 100
    assert rms(silence) == 0
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("pitch_detect: Pitch detection. Use --test")
