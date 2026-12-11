"""Transcricao da fala do video (Whisper local, sem custos).

Muitos reels nao escrevem a receita em lado nenhum: dizem-na em voz alta, e
as legendas no ecra sao a fala palavra a palavra, depressa demais para o OCR
(que tira um fotograma por segundo) apanhar mais do que palavras soltas. O
audio tem a frase inteira. Descarrega-se so a faixa de audio (no Instagram vem
separada do video e pesa umas centenas de KB) e transcreve-se com o
faster-whisper no CPU, deteta a lingua sozinho.
"""

import subprocess
from pathlib import Path

MODEL_SIZE = "small"  # "base" e mais rapido mas erra mais em espanhol falado depressa

_model = None


class SpeechUnavailable(RuntimeError):
    pass


class SpeechError(RuntimeError):
    pass


def available() -> bool:
    try:
        import faster_whisper  # noqa: F401
    except ImportError:
        return False
    return True


def transcribe_url(url: str, tmpdir: Path) -> str:
    """Texto falado no video, um segmento por linha. "" se nao houver fala."""
    if not available():
        raise SpeechUnavailable(
            "Falta o faster-whisper (fala do video). Instala com: "
            "python -m pip install faster-whisper"
        )
    return transcribe_file(_download_audio(url, tmpdir))


def transcribe_file(path: Path) -> str:
    global _model
    from faster_whisper import WhisperModel

    audio = _decode(path)
    try:
        if _model is None:
            # a primeira vez descarrega o modelo (~460 MB) para a cache do Hugging Face
            _model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
        segments, _info = _model.transcribe(audio, vad_filter=True)
        return "\n".join(s.text.strip() for s in segments if s.text.strip())
    except Exception as exc:
        raise SpeechError(f"Falhou a transcricao do audio: {exc}") from exc


def _decode(path: Path):
    """Audio em mono 16 kHz float32, o formato que o Whisper espera.

    Descodifica-se com o ffmpeg (ja e requisito do OCR) em vez de deixar o
    faster-whisper usar o PyAV: as versoes recentes do PyAV partiram a chamada
    que ele faz, e as antigas nao tem pacote pronto para o Python 3.12.
    """
    import numpy as np

    try:
        out = subprocess.run(
            ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path),
             "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
            capture_output=True, check=True, timeout=180,
        )
    except FileNotFoundError as exc:
        raise SpeechUnavailable("Falta o ffmpeg (necessario para ler o audio).") from exc
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise SpeechError("O ffmpeg nao conseguiu ler o audio do video.") from exc
    return np.frombuffer(out.stdout, np.int16).astype(np.float32) / 32768.0


def _download_audio(url: str, tmpdir: Path) -> Path:
    from yt_dlp import YoutubeDL

    options = {
        "quiet": True,
        "no_warnings": True,
        "noprogress": True,
        "noplaylist": True,
        # o formato mais leve que tenha som (TikTok/YouTube curto: video com audio)
        "format": "bestaudio/worst[acodec!=none]/worst",
        "outtmpl": str(tmpdir / "audio.%(ext)s"),
    }
    try:
        with YoutubeDL(options) as ydl:
            ydl.extract_info(url, download=True)
    except Exception as exc:
        raise SpeechError(f"Nao foi possivel descarregar o audio: {exc}") from exc

    files = [p for p in tmpdir.iterdir() if p.is_file() and p.name.startswith("audio.")]
    if not files:
        raise SpeechError("O download do audio nao produziu ficheiro.")
    return files[0]
