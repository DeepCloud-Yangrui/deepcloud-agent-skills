"""Offline 44.1 kHz stereo accompaniment inference for UVR-MDX-NET-Inst_HQ_4."""

import numpy as np
import onnxruntime as ort
from scipy import signal


FFT = 5120
HOP = 1024
FRAMES = 256
BLOCK = (FRAMES - 1) * HOP
TRIM = FFT // 2
VALID = BLOCK - 2 * TRIM
STRIDE = VALID // 2
WINDOW = signal.windows.hann(FFT, sym=False).astype(np.float32)
STFT_ARGS = dict(window=WINDOW, nperseg=FFT, noverlap=FFT - HOP)


def _predict(session, input_name, block):
    # Match centered, unnormalized STFT. SciPy divides by sum(window).
    _, _, spectrum = signal.stft(block.T, boundary="even", padded=False, **STFT_ARGS)
    spectrum *= WINDOW.sum()
    # The model omits Nyquist and expects L.real, L.imag, R.real, R.imag.
    bins = spectrum[:, :-1, :]
    features = np.stack((bins.real, bins.imag), axis=1).reshape(1, 4, FFT // 2, FRAMES)
    prediction = session.run(None, {input_name: np.ascontiguousarray(features)})[0]
    if prediction.shape != features.shape or not np.isfinite(prediction).all():
        raise ValueError("伴奏模型输出的形状或数值无效")
    bins.real = prediction[0, 0::2]
    bins.imag = prediction[0, 1::2]
    spectrum[:, -1, :] = 0
    spectrum /= WINDOW.sum()
    _, audio = signal.istft(spectrum, boundary=True, **STFT_ARGS)
    return audio.T[TRIM:-TRIM]


def separate(samples, model_path, result=None):
    """Return float32 stereo instrumental samples with exactly the original length."""
    samples = np.asarray(samples, dtype=np.float32)
    if samples.ndim != 2 or samples.shape[1] != 2:
        raise ValueError("音频必须为 44.1 kHz 双声道")
    n = len(samples)
    if result is None:
        result = np.zeros_like(samples)
    else:
        result[:] = 0
    if n == 0:
        return result
    session = ort.InferenceSession(str(model_path), providers=["CPUExecutionProvider"])
    input_name = session.get_inputs()[0].name

    # Center short clips and distribute any final padding across both ends.
    blocks = 1 + max(0, (n - VALID + STRIDE - 1) // STRIDE)
    margin = (VALID + (blocks - 1) * STRIDE - n) // 2
    fades = signal.windows.hann(VALID, sym=False).astype(np.float32)[:, None]
    for i in range(blocks):
        start = i * STRIDE - margin
        left = start - TRIM
        lo, hi = max(0, left), min(n, left + BLOCK)
        block = np.zeros((BLOCK, 2), dtype=np.float32)
        block[lo - left : hi - left] = samples[lo:hi]
        if not np.isfinite(block).all():
            raise ValueError("音频中有无效采样值")
        audio = _predict(session, input_name, block)
        # Adjacent Hann halves sum to 1. Keep the two outer edges at full gain.
        if i:
            audio[:STRIDE] *= fades[:STRIDE]
        if i + 1 < blocks:
            audio[STRIDE:] *= fades[STRIDE:]
        lo, hi = max(0, start), min(n, start + VALID)
        result[lo:hi] += audio[lo - start : hi - start]
    return np.clip(result, -1.0, 1.0, out=result)
