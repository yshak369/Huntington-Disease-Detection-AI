import numpy as np
import pytest
import soundfile as sf

from audio_utils import N_MFCC, extract_features


def make_tone(path, seconds=1.0, sr=22050, freq=220.0):
    t = np.linspace(0, seconds, int(sr * seconds), endpoint=False)
    rng = np.random.default_rng(0)
    signal = 0.5 * np.sin(2 * np.pi * freq * t) + 0.01 * rng.standard_normal(t.size)
    sf.write(path, signal, sr)


def test_extract_features_shape_and_finite(tmp_path):
    wav = tmp_path / "tone.wav"
    make_tone(wav)
    features = extract_features(str(wav))
    assert features.shape == (N_MFCC,)
    assert np.all(np.isfinite(features))


def test_extract_features_handles_different_sample_rates(tmp_path):
    a, b = tmp_path / "a.wav", tmp_path / "b.wav"
    make_tone(a, sr=16000)
    make_tone(b, sr=44100)
    assert extract_features(str(a)).shape == extract_features(str(b)).shape


def test_silent_audio_is_rejected(tmp_path):
    wav = tmp_path / "silence.wav"
    sf.write(wav, np.zeros(22050), 22050)
    with pytest.raises(ValueError):
        extract_features(str(wav))
