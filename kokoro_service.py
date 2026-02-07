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
# Prefix convention: {lang}{gender}_{name}
#   lang: a=American, b=British, e=Spanish, f=French, h=Hindi,
#         i=Italian, j=Japanese, p=Brazilian Portuguese, z=Mandarin
#   gender: f=Female, m=Male
# Full list: https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md
VOICES: dict[str, str] = {
    # ── American English female (11 + 2 from v1.1-zh) ──
    "heart":    "af_heart",
    "alloy":    "af_alloy",
    "aoede":    "af_aoede",
    "bella":    "af_bella",
    "jessica":  "af_jessica",
    "kore":     "af_kore",
    "maple":    "af_maple",
    "nicole":   "af_nicole",
    "nova":     "af_nova",
    "river":    "af_river",
    "sarah":    "af_sarah",
    "sky":      "af_sky",
    "sol":      "af_sol",
    # ── American English male (9 voices) ──
    "adam":     "am_adam",
    "echo":    "am_echo",
    "eric":    "am_eric",
    "fenrir":  "am_fenrir",
    "liam":    "am_liam",
    "michael": "am_michael",
    "onyx":    "am_onyx",
    "puck":    "am_puck",
    "santa":   "am_santa",
    # ── British English female (5 voices) ──
    "alice":    "bf_alice",
    "emma":     "bf_emma",
    "isabella": "bf_isabella",
    "lily":     "bf_lily",
    "vale":     "bf_vale",
    # ── British English male (4 voices) ──
    "daniel":  "bm_daniel",
    "fable":   "bm_fable",
    "george":  "bm_george",
    "lewis":   "bm_lewis",
    # ── Spanish female (1 voice) ──
    "dora":     "ef_dora",
    # ── Spanish male (2 voices) ──
    "alex":     "em_alex",
    "em_santa": "em_santa",       # prefixed to avoid clash with am_santa
    # ── French female (1 voice) ──
    "siwis":    "ff_siwis",
    # ── Hindi female (2 voices) ──
    "hf_alpha": "hf_alpha",
    "hf_beta":  "hf_beta",
    # ── Hindi male (2 voices) ──
    "omega":    "hm_omega",
    "psi":      "hm_psi",
    # ── Italian female (1 voice) ──
    "sara":     "if_sara",
    # ── Italian male (1 voice) ──
    "nicola":   "im_nicola",
    # ── Japanese female (4 voices) — requires misaki[ja] ──
    "gongitsune": "jf_gongitsune",
    "nezumi":     "jf_nezumi",
    "tebukuro":   "jf_tebukuro",
    "jf_alpha":   "jf_alpha",
    # ── Japanese male (1 voice) — requires misaki[ja] ──
    "kumo":     "jm_kumo",
    # ── Brazilian Portuguese female (1 voice) ──
    "pf_dora":  "pf_dora",       # prefixed to avoid clash with ef_dora
    # ── Brazilian Portuguese male (2 voices) ──
    "pm_alex":  "pm_alex",       # prefixed to avoid clash with em_alex
    "pm_santa": "pm_santa",      # prefixed to avoid clash
    # ── Mandarin Chinese female (4 voices) — requires misaki[zh] ──
    "xiaobei":  "zf_xiaobei",
    "xiaoni":   "zf_xiaoni",
    "xiaoxiao": "zf_xiaoxiao",
    "xiaoyi":   "zf_xiaoyi",
    # ── Mandarin Chinese male (4 voices) — requires misaki[zh] ──
    "yunjian":  "zm_yunjian",
    "yunxi":    "zm_yunxi",
    "yunxia":   "zm_yunxia",
    "yunyang":  "zm_yunyang",
}

# Voice prefix → KPipeline lang_code
_PREFIX_TO_LANG: dict[str, str] = {
    "a": "a",   # American English
    "b": "b",   # British English
    "e": "e",   # Spanish
    "f": "f",   # French
    "h": "h",   # Hindi
    "i": "i",   # Italian
    "j": "j",   # Japanese
    "p": "p",   # Brazilian Portuguese
    "z": "z",   # Mandarin Chinese
}


def resolve_voice(voice: str) -> str:
    """Resolve a short name like 'puck' to full ID 'am_puck'. Passes full IDs through."""
    if voice in VOICES:
        return VOICES[voice]
    # Already a full ID (e.g. "am_puck")
    if any(voice == v for v in VOICES.values()):
        return voice
    return voice  # unknown — pass through and let Kokoro handle it


def _lang_from_voice(voice_id: str) -> str:
    """Infer KPipeline lang_code from a voice ID like 'am_puck' → 'a'."""
    if len(voice_id) >= 2 and voice_id[0] in _PREFIX_TO_LANG:
        return _PREFIX_TO_LANG[voice_id[0]]
    return "a"  # default to American English


def list_voices() -> dict[str, str]:
    """Return dict of short name → full voice ID."""
    return dict(VOICES)


class KokoroService(SpeechService):
    """SpeechService using local Kokoro TTS.

    Args:
        voice: Short name ("puck", "heart") or full ID ("am_puck").
        lang_code: Language code for Kokoro pipeline ("a" = American English).
    """

    def __init__(self, voice="am_puck", lang_code=None, **kwargs):
        SpeechService.__init__(self, **kwargs)
        self.voice = resolve_voice(voice)
        # Auto-detect language from voice prefix, or use explicit override
        self.lang_code = lang_code if lang_code else _lang_from_voice(self.voice)
        self._pipeline = None
        self._pipeline_lang = None

    @property
    def pipeline(self):
        # Re-create pipeline if language changed (e.g. after set_voice())
        if self._pipeline is None or self._pipeline_lang != self.lang_code:
            from kokoro import KPipeline
            self._pipeline = KPipeline(lang_code=self.lang_code)
            self._pipeline_lang = self.lang_code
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
