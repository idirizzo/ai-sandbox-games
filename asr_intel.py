import sys as _u8_sys
if hasattr(_u8_sys.stdout, "reconfigure"):
    _u8_sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(_u8_sys.stderr, "reconfigure"):
    _u8_sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import gc
import os
import threading

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import av
import numpy as np
import openvino as ov
import openvino_genai as ov_genai

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_intel_gpu_device() -> str:
    core = ov.Core()
    for dev in core.available_devices:
        if dev.startswith("GPU"):
            name = core.get_property(dev, "FULL_DEVICE_NAME")
            if "Intel" in name:
                return dev
    return "CPU"


def decode_to_16k_mono(media_path: str) -> np.ndarray:
    with av.open(media_path) as container:
        audio_stream = next((s for s in container.streams if s.type == "audio"), None)
        if audio_stream is None:
            raise ValueError("В файле отсутствует аудиодорожка")
        resampler = av.AudioResampler(format="flt", layout="mono", rate=16000)
        chunks = []
        for frame in container.decode(audio_stream):
            for out_frame in resampler.resample(frame):
                chunks.append(out_frame.to_ndarray().reshape(-1))
        for out_frame in resampler.resample(None):
            chunks.append(out_frame.to_ndarray().reshape(-1))
        if not chunks:
            return np.zeros(0, dtype=np.float32)
        return np.ascontiguousarray(np.concatenate(chunks), dtype=np.float32)


class IntelQwenASR:
    def __init__(self, model_dir: str | None = None):
        cache_dir = os.path.join(BASE_DIR, "ov_cache")
        os.makedirs(cache_dir, exist_ok=True)
        self._lock = threading.Lock()
        self.pipe = None
        self.device = "CPU"
        self.model_name = ""

        p17 = os.path.join(BASE_DIR, "models", "qwen3-asr-1.7b-int8-ov")
        p06 = os.path.join(BASE_DIR, "models", "qwen3-asr-0.6b-int8-ov")
        candidates = [model_dir] if model_dir else [p17, p06]

        target_dev = get_intel_gpu_device()
        devices = [target_dev, "CPU"] if target_dev != "CPU" else ["CPU"]

        last_err = None
        for mdir in candidates:
            if not mdir or not os.path.isdir(mdir):
                continue
            for dev in devices:
                try:
                    kwargs = {
                        "CACHE_DIR": cache_dir,
                        "PERFORMANCE_HINT": "LATENCY",
                        "NUM_STREAMS": "1",
                        "ENABLE_MMAP": True,
                    }
                    if dev == "CPU":
                        kwargs["INFERENCE_NUM_THREADS"] = 4
                    self.pipe = ov_genai.ASRPipeline(mdir, dev, **kwargs)
                    self.device = dev
                    self.model_name = os.path.basename(mdir)
                    gc.collect()
                    return
                except Exception as e:
                    last_err = e
                    print(f"[ASR] Не удалось загрузить {os.path.basename(mdir)} на {dev}: {e}", flush=True)
                    gc.collect()
        raise RuntimeError(f"Не удалось инициализировать ни одну ASR-модель: {last_err}")

    def transcribe(self, media_path: str, language: str | None = None) -> str:
        audio_16k = decode_to_16k_mono(media_path)
        if audio_16k.size == 0:
            return ""
        with self._lock:
            try:
                config = ov_genai.ASRGenerationConfig()
                if language:
                    config.language = language
                result = self.pipe.generate(audio_16k, config)
                text = str(result).strip()
                del result, config
                return text
            finally:
                del audio_16k
                gc.collect()
