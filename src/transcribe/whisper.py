import torch
import torchaudio
import soundfile
import stable_whisper
from typing import List
from ..shared.types import ITranscriber, TranscriptSegment, WordSegment

# Monkey-patch torchaudio.save to use soundfile because torchaudio seems broken/misconfigured in this env
def custom_save(filepath, src, sample_rate, **kwargs):
    if isinstance(src, torch.Tensor):
        src = src.detach().cpu().numpy()
    if src.ndim == 2:
        src = src.T
    soundfile.write(filepath, src, sample_rate)

torchaudio.save = custom_save

class WhisperTranscriber(ITranscriber):
    """Transcriber using Stable Whisper for Japanese audio/video."""
    
    def __init__(self, model_size: str = "base"):
        self.model = stable_whisper.load_model(model_size)

    def transcribe(self, audio_path: str, demucs: bool = False, vad: bool = False, **kwargs) -> List[TranscriptSegment]:
        print(f"Transcribing {audio_path} with stable-ts (Demucs={demucs}, VAD={vad})...")
        # Transcribe with word timestamps enabled
        # demucs=True enables vocal isolation via Demucs
        # vad=True enables Silero VAD to filter non-speech
        # Fix deprecation: use denoiser='demucs' instead of demucs=True
        transcribe_args = {
            "language": "ja", 
            "regroup": False,
            "vad": vad
        }
        if demucs:
            transcribe_args["denoiser"] = "demucs"
            
            # Check if we need to save the isolated vocals
            save_vocals_path = kwargs.get("save_vocals_path")
            if save_vocals_path:
                print(f"Demucs enabled. Extracted vocals will be saved to: {save_vocals_path}")
                # stable-ts allows saving the audio of the denoiser output
                # We must pass it via demucs_options or denoiser_options as 'save_path'
                transcribe_args["demucs_options"] = {"save_path": save_vocals_path}

        result = self.model.transcribe(audio_path, **transcribe_args)
        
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
