from typing import List
from ..shared.types import IFormatter, TranscriptSegment
from .utils import seconds_to_ass_time

class AssFormatter(IFormatter):
    """Formatter for Advanced SubStation Alpha (.ass) subtitle format."""
    
    def format(self, segments: List[TranscriptSegment], karaoke_mode: bool = False) -> str:
        lines = []
        # Header
        lines.append("[Script Info]")
        lines.append("Title: Kara-It Generated Subtitles")
        lines.append("ScriptType: v4.00+")
        lines.append("WrapStyle: 0")
        lines.append("PlayResX: 1920")
        lines.append("PlayResY: 1080")
        lines.append("")
        lines.append("[V4+ Styles]")
        lines.append("Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding")
        # Define styles
        # Default (Kanji): Top or Middle? Let's put Kanji smaller on top? 
        # Actually standard Karaoke: Romaji big, Kanji small on top.
        # Let's define one style for Romaji and one for Kanji.
        lines.append("Style: Default,Arial,60,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,10,10,50,1")
        lines.append("Style: Kanji,Arial,40,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,10,10,110,1") 
        # Alignment 2 = Bottom Center. Kanji MarginV=110 pushes it up.
        
        lines.append("")
        lines.append("[Events]")
        lines.append("Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text")
        
        for seg in segments:
            start_str = seconds_to_ass_time(seg.start)
            end_str = seconds_to_ass_time(seg.end)
            
            # --- Romaji Line (Main Karaoke Line) ---
            romaji_text = ""
            if karaoke_mode and seg.words:
                # Build {\kXX}word string
                for w in seg.words:
                    duration = w.end - w.start
                    dur_cs = int(duration * 100) # centiseconds
                    # Determine text to show: romaji if available, else text
                    txt = w.romaji if w.romaji else w.text
                    romaji_text += f"{{\\k{dur_cs}}}{txt} " 
            else:
                # Plain romaji
                romaji_text = seg.text_romaji if seg.text_romaji else ""
            
            lines.append(f"Dialogue: 0,{start_str},{end_str},Default,,0,0,0,,{romaji_text.strip()}")
            
            # --- Kanji Line (Static translation/original above) ---
            # Usually Kanji is static while Romaji wipes.
            kanji_text = seg.text_kanji
            lines.append(f"Dialogue: 0,{start_str},{end_str},Kanji,,0,0,0,,{kanji_text}")
            
        return "\n".join(lines)
