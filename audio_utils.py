"""Shared audio preprocessing used by both training (train.py) and inference (app.py).

Keeping a single implementation guarantees the model sees identically processed
audio at training time and at prediction time.
"""
import librosa
import noisereduce as nr
import numpy as np

TARGET_SR = 16000
N_MFCC = 40
ALLOWED_EXTENSIONS = {".wav", ".mp3"}


def enhance_audio(audio: np.ndarray, sr: int):
    """Resample to 16 kHz, reduce noise, trim silence and normalise amplitude."""
    if sr != TARGET_SR:
        audio = librosa.resample(audio, orig_sr=sr, target_sr=TARGET_SR)
        sr = TARGET_SR
    audio = nr.reduce_noise(y=audio, sr=sr)
    # noisereduce can emit NaN/inf on stretches of digital silence (division by zero)
    audio = np.nan_to_num(audio, nan=0.0, posinf=0.0, neginf=0.0)
    audio, _ = librosa.effects.trim(audio)
    audio = librosa.util.normalize(audio)
    return audio, sr


def extract_features(file_path: str) -> np.ndarray:
    """Return the mean MFCC vector (shape: [N_MFCC]) for an audio file.

    Raises ValueError if the file contains no usable audio.
    """
    audio, sr = librosa.load(file_path, sr=None)
    audio, sr = enhance_audio(audio, sr)
    if audio.size == 0 or not np.any(audio):
        raise ValueError("Audio is empty or silent after preprocessing")
    mfccs = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=N_MFCC)
    return np.mean(mfccs.T, axis=0)
