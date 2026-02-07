"""Kokoro TTS service for manim-voiceover.

Supports multiple voices via short names or full Kokoro voice IDs.

Usage:
    KokoroService(voice="puck")       # short name → am_puck
    KokoroService(voice="am_puck")    # full ID works too
    KokoroService(voice="heart")      # short name → af_heart

See VOICES dict or call list_voices() for all options.
"""

from pathlib import Path
from manim_voiceover.services.base import SpeechService
from manim_voiceover.helper import remove_bookmarks

# Patch get_duration to handle WAV (not just MP3)
import mutagen
import manim_voiceover.modify_audio as _ma
import manim_voiceover.tracker as _tracker

def _get_duration(path: str) -> float:
    audio = mutagen.File(str(path))
    return audio.info.length

_ma.get_duration = _get_duration
_tracker.get_duration = _get_duration


# ── Voice presets ────────────────────────────────────────────────
# Short name → full Kokoro voice ID.
# Prefix: af_ = American Female, am_ = American Male,
#          bf_ = British Female, bm_ = British Male,
#          zf_ = Mandarin Female, zm_ = Mandarin Male.
# Full list: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
VOICES: dict[str, str] = {
    # American female (11 + 2 from v1.1-zh)
    "heart":    "af_heart",
    "alloy":    "af_alloy",
    "aoede":    "af_aoede",
    "bella":    "af_bella",
    "jessica":  "af_jessica",
    "kore":     "af_kore",
    "maple":    "af_maple",     # v1.1-zh — new English voice
    "nicole":   "af_nicole",
    "nova":     "af_nova",
    "river":    "af_river",
    "sarah":    "af_sarah",
    "sky":      "af_sky",
    "sol":      "af_sol",       # v1.1-zh — new English voice
    # American male (9 voices)
    "adam":     "am_adam",
    "echo":    "am_echo",
    "eric":    "am_eric",
    "fenrir":  "am_fenrir",
    "liam":    "am_liam",
    "michael": "am_michael",
    "onyx":    "am_onyx",
    "puck":    "am_puck",
    "santa":   "am_santa",
    # British female (4 + 1 from v1.1-zh)
    "alice":    "bf_alice",
    "emma":     "bf_emma",
    "isabella": "bf_isabella",
    "lily":     "bf_lily",
    "vale":     "bf_vale",      # v1.1-zh — older British female
    # British male (4 voices)
    "daniel":  "bm_daniel",
    "fable":   "bm_fable",
    "george":  "bm_george",
    "lewis":   "bm_lewis",
    # Mandarin Chinese female (4 voices) — requires misaki[zh], lang_code="z"
    "xiaobei":  "zf_xiaobei",
    "xiaoni":   "zf_xiaoni",
    "xiaoxiao": "zf_xiaoxiao",
    "xiaoyi":   "zf_xiaoyi",
    # Mandarin Chinese male (4 voices) — requires misaki[zh], lang_code="z"
    "yunjian":  "zm_yunjian",
    "yunxi":    "zm_yunxi",
    "yunxia":   "zm_yunxia",
    "yunyang":  "zm_yunyang",
}


def resolve_voice(voice: str) -> str:
    """Resolve a short name like 'puck' to full ID 'am_puck'. Passes full IDs through."""
    if voice in VOICES:
        return VOICES[voice]
    # Already a full ID (e.g. "am_puck")
    if any(voice == v for v in VOICES.values()):
        return voice
    return voice  # unknown — pass through and let Kokoro handle it


def list_voices() -> dict[str, str]:
    """Return dict of short name → full voice ID."""
    return dict(VOICES)


class KokoroService(SpeechService):
    """SpeechService using local Kokoro TTS.

    Args:
        voice: Short name ("puck", "heart") or full ID ("am_puck").
        lang_code: Language code for Kokoro pipeline ("a" = American English).
    """

    def __init__(self, voice="am_puck", lang_code="a", **kwargs):
        SpeechService.__init__(self, **kwargs)
        self.voice = resolve_voice(voice)
        self.lang_code = lang_code
        self._pipeline = None

    @property
    def pipeline(self):
        if self._pipeline is None:
            from kokoro import KPipeline
            self._pipeline = KPipeline(lang_code=self.lang_code)
        return self._pipeline

    def generate_from_text(
        self, text: str, cache_dir: str = None, path: str = None, **kwargs
    ) -> dict:
        if cache_dir is None:
            cache_dir = self.cache_dir
        cache_dir = Path(cache_dir)

        input_text = remove_bookmarks(text)
        input_data = {
            "input_text": input_text,
            "service": "kokoro",
            "voice": self.voice,
        }

        cached_result = self.get_cached_result(input_data, cache_dir)
        if cached_result is not None:
            return cached_result

        if path is None:
            audio_path = self.get_audio_basename(input_data) + ".wav"
        else:
            audio_path = path

        import numpy as np
        import soundfile as sf

        # Generate all chunks and concatenate
        chunks = []
        for _, _, audio in self.pipeline(input_text, voice=self.voice):
            chunks.append(audio)

        full_audio = np.concatenate(chunks) if len(chunks) > 1 else chunks[0]
        sf.write(str(Path(cache_dir) / audio_path), full_audio, 24000)

        return {
            "input_text": text,
            "input_data": input_data,
            "original_audio": audio_path,
        }
