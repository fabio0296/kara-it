import stable_whisper
from typing import List
from ..interfaces import ITranscriber, TranscriptSegment, WordSegment

class StableWhisperTranscriber(ITranscriber):
    def __init__(self, model_size: str = "base"):
        self.model = stable_whisper.load_model(model_size)

    def transcribe(self, audio_path: str) -> List[TranscriptSegment]:
        print(f"Transcribing {audio_path} with stable-ts...")
        # Transcribe with word timestamps enabled
        result = self.model.transcribe(audio_path, language="ja", regroup=False)
        
        segments: List[TranscriptSegment] = []
        
        # stable-ts 2.x returns an object where .segments or iterator yields segments
        # Each segment has .words if available.
        
        for seg in result.segments:
            # Map words
            word_list = []
            if seg.words:
                for w in seg.words:
                    word_list.append(WordSegment(
                        text=w.word,
                        start=w.start,
                        end=w.end
                    ))
            
            # Create TranscriptSegment
            segments.append(TranscriptSegment(
                start=seg.start,
                end=seg.end,
                text_kanji=seg.text.strip(),
                words=word_list
            ))
            
        print(f"Transcription complete. Generated {len(segments)} segments.")
        return segments
