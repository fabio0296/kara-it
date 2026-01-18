from typing import List
from ..shared.types import IFormatter, TranscriptSegment
from .utils import seconds_to_srt_time

class SrtFormatter(IFormatter):
    """Formatter for SubRip (.srt) subtitle format."""
    
    def format(self, segments: List[TranscriptSegment], karaoke_mode: bool = False) -> str:
        lines = []
        for i, seg in enumerate(segments, 1):
            lines.append(str(i))
            start_str = seconds_to_srt_time(seg.start)
            end_str = seconds_to_srt_time(seg.end)
            lines.append(f"{start_str} --> {end_str}")
            
            text_block = seg.text_kanji
            if seg.text_romaji:
                text_block += "\n" + seg.text_romaji
            
            lines.append(text_block)
            lines.append("") # Empty line
            
        return "\n".join(lines)
