from dataclasses import dataclass, field
from typing import List, Optional
from abc import ABC, abstractmethod

@dataclass
class WordSegment:
    """Represents a single word with timestamp and optional romaji."""
    text: str
    start: float
    end: float
    romaji: Optional[str] = None
    duration_cs: int = 0  # Duration in centiseconds (for .ass \k tags)

    def to_dict(self):
        return {
            "text": self.text,
            "start": self.start,
            "end": self.end,
            "romaji": self.romaji,
            "duration_cs": self.duration_cs
        }

    @staticmethod
    def from_dict(data: dict):
        return WordSegment(
            text=data["text"],
            start=data["start"],
            end=data["end"],
            romaji=data.get("romaji"),
            duration_cs=data.get("duration_cs", 0)
        )

@dataclass
class TranscriptSegment:
    """Represents a segment of transcript (sentence/phrase scope)."""
    start: float
    end: float
    text_kanji: str
    text_romaji: Optional[str] = None
    words: List[WordSegment] = field(default_factory=list)

    def to_dict(self):
        return {
            "start": self.start,
            "end": self.end,
            "text_kanji": self.text_kanji,
            "text_romaji": self.text_romaji,
            "words": [w.to_dict() for w in self.words]
        }
    
    @staticmethod
    def from_dict(data: dict):
        words = [WordSegment.from_dict(w) for w in data.get("words", [])]
        return TranscriptSegment(
            start=data["start"],
            end=data["end"],
            text_kanji=data["text_kanji"],
            text_romaji=data.get("text_romaji"),
            words=words
        )

class ITranscriber(ABC):
    @abstractmethod
    def transcribe(self, audio_path: str, demucs: bool = False, vad: bool = False, **kwargs) -> List['TranscriptSegment']:
        """
        Transcribes the given audio/video file.
        
        Args:
            audio_path: Path to the input media file.
            demucs: If True, use Demucs for vocal isolation.
            vad: If True, use Voice Activity Detection.
            **kwargs: Additional parameters for specific implementations (e.g., save_vocals_path).
        """
        pass

class IRomanizer(ABC):
    @abstractmethod
    def romanize(self, segments: List[TranscriptSegment]) -> List[TranscriptSegment]:
        """Augments segments with Romaji text."""
        pass

class IFormatter(ABC):
    @abstractmethod
    def format(self, segments: List[TranscriptSegment], karaoke_mode: bool = False) -> str:
        """Formats segments into a subtitle string (e.g., ASS, SRT)."""
        pass
