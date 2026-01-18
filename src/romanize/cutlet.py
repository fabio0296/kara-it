import cutlet
from typing import List
from ..shared.types import IRomanizer, TranscriptSegment

class CutletRomanizer(IRomanizer):
    """Romanizer using Cutlet for Japanese text."""
    
    def __init__(self, system: str = "hepburn"):
        self.katsu = cutlet.Cutlet(system)
        
    def romanize(self, segments: List[TranscriptSegment]) -> List[TranscriptSegment]:
        print("Romanizing segments with Cutlet...")
        for seg in segments:
            # 1. Romanize the full sentence for the segment-level text
            seg.text_romaji = self.katsu.romaji(seg.text_kanji)
            
            # 2. Romanize each word individually for karaoke timing
            # Note: This might lose context for some particles, but is necessary for 
            # 1:1 mapping with stable-ts timestamps.
            for w in seg.words:
                w.romaji = self.katsu.romaji(w.text)
                if not w.romaji: # Fallback if empty
                    w.romaji = w.text
                    
        return segments
