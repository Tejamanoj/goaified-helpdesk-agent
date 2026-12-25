"""Voice interface: speech in, speech out.

Kept to two small functions so the microphone and the speech provider can be
swapped without touching the agent:

    transcribe(audio: bytes) -> str
    synthesize(text: str) -> bytes
    voice_loop(agent) -> None

Nothing is implemented yet.
"""

from __future__ import annotations

from typing import Protocol

from .agent import Answer, HelpdeskAgent

SAMPLE_RATE = 16_000
SILENCE_SECONDS = 1.2  # stop recording after this much quiet
MAX_RECORD_SECONDS = 20


class AgentLike(Protocol):
    def answer(self, question: str) -> Answer: ...


def record_until_silence() -> bytes:
    """Record from the default microphone until the speaker stops talking.

    TODO(voice): use sounddevice to record 16 kHz mono 16 bit audio, stop after
    SILENCE_SECONDS of quiet or MAX_RECORD_SECONDS total, and return WAV bytes.
    A simple energy threshold on the frames is enough; no need for a wake word.
    """
    raise NotImplementedError("TODO(voice): record audio from the microphone.")


def transcribe(audio: bytes) -> str:
    """Turn recorded audio into text.

    TODO(voice): send the audio to settings.stt_model and return the text.
    Return an empty string when nothing was said, and let voice_loop ask again
    instead of sending an empty question to the agent.
    """
    raise NotImplementedError("TODO(voice): speech to text.")


def synthesize(text: str) -> bytes:
    """Turn text into audio.

    TODO(voice): call settings.tts_model with settings.tts_voice and return the
    audio bytes. Keep the answer short before speaking it: an answer written for
    reading is usually too long to listen to.
    """
    raise NotImplementedError("TODO(voice): text to speech.")


def play(audio: bytes) -> None:
    """Play audio through the default speaker.

    TODO(voice): play the bytes with sounddevice, and return only when playback
    has finished so the next recording does not pick up the agent's own voice.
    """
    raise NotImplementedError("TODO(voice): play audio.")


def voice_loop(agent: AgentLike) -> None:
    """Talk to the agent until the user says stop.

    TODO(voice): record, transcribe, answer, speak, repeat. Stop on "stop",
    "exit" or an empty transcription twice in a row. Print what was heard and
    what was answered so a broken step is visible, and print the citations
    even though they are not spoken.
    """
    raise NotImplementedError("TODO(voice): implement the voice loop.")
