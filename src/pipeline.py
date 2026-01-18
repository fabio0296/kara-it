from .shared.types import ITranscriber, IRomanizer, IFormatter
from .transcribe import WhisperTranscriber
from .romanize import CutletRomanizer
from .formatter import AssFormatter, SrtFormatter, TxtFormatter
from .burn import Encoder
import os

class KaraokePipeline:
    def __init__(self, model_size: str = "base"):
        self.transcriber: ITranscriber = WhisperTranscriber(model_size)
        self.romanizer: IRomanizer = CutletRomanizer()
        self.encoder: Encoder = Encoder()
        
    def run(self, 
            input_video: str, 
            output_format: str = "ass", 
            karaoke_mode: bool = False,
            burn_in: bool = True,
            video_format: str = "mkv",
            demucs: bool = False,
            vad: bool = False,
            save_vocals: bool = False):
        """
        Executes the main pipeline.
        
        Args:
            input_video: Path to input video file.
            output_format: 'ass' or 'srt'.
            karaoke_mode: If True, adds karaoke effects (only for ASS).
            burn_in: If True, encodes the subtitles into a new video file.
            video_format: 'mkv' or 'mp4' (used for default output filename).
        """
        
        if not os.path.exists(input_video):
            raise FileNotFoundError(f"Input file not found: {input_video}")
            
        base_name = os.path.splitext(input_video)[0]
        
        # 1. Transcribe
        transcribe_kwargs = {}
        if save_vocals and demucs:
            vocals_filename = f"{base_name}_vocals.wav"
            transcribe_kwargs["save_vocals_path"] = vocals_filename
            print(f"Vocals will be saved to: {vocals_filename}")
            
        segments = self.transcriber.transcribe(input_video, demucs=demucs, vad=vad, **transcribe_kwargs)
        
        # 2. Romanize
        segments = self.romanizer.romanize(segments)
        
        # 3. Format
        formatter: IFormatter
        if output_format.lower() == 'ass':
            formatter = AssFormatter()
            ext = '.ass'
        elif output_format.lower() == 'txt':
            formatter = TxtFormatter()
            ext = '.txt'
        else:
            formatter = SrtFormatter()
            ext = '.srt'
            if karaoke_mode:
                print("Warning: Karaoke mode is not supported for SRT. Ignoring.")
                
        subtitle_content = formatter.format(segments, karaoke_mode=karaoke_mode)
        
        # Save subtitle file
        # base_name is already defined above if we moved it, but let's be safe and ensure it is available if we reordered
        if 'base_name' not in locals():
            base_name = os.path.splitext(input_video)[0]
            
        subtitle_path = f"{base_name}{ext}"
        
        with open(subtitle_path, "w", encoding="utf-8") as f:
            f.write(subtitle_content)
        print(f"Generated subtitle file: {subtitle_path}")
        
        # 4. Burn-in (Optional)
        if burn_in:
            output_video = f"{base_name}_karaoke.{video_format}"
            self.encoder.burn_subtitles(input_video, subtitle_path, output_video)
            return output_video
        
        return subtitle_path
