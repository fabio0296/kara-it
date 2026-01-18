from typing import List
from ..shared.types import IFormatter, TranscriptSegment

class TxtFormatter(IFormatter):
    """Formatter for plain text (.txt) output."""
    
    def format(self, segments: List[TranscriptSegment], karaoke_mode: bool = False) -> str:
        lines = []
        for seg in segments:
            # Format:
            # [Kanji]
            # [Romaji]
            # (Empty Line)
            if seg.text_kanji:
                lines.append(seg.text_kanji)
            if seg.text_romaji:
                lines.append(seg.text_romaji)
            lines.append("") # Separator
            
        return "\n".join(lines)
