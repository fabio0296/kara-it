import ffmpeg
import os

class Encoder:
    """FFmpeg-based video encoder for burning subtitles."""
    
    def burn_subtitles(self, video_path: str, subtitle_path: str, output_path: str):
        """
        Burns subtitles into the video using FFmpeg.
        
        Args:
            video_path: Absolute path to input video.
            subtitle_path: Absolute path to subtitle file (.ass/.srt).
            output_path: Absolute path to output video.
        """
        print(f"Burning subtitles from {subtitle_path} into {video_path}...")
        
        # Ensure paths are absolute for FFmpeg filters
        video_path = os.path.abspath(video_path)
        subtitle_path = os.path.abspath(subtitle_path)
        output_path = os.path.abspath(output_path)
        
        try:
            # Use safe filter method provided by ffmpeg-python
            stream = ffmpeg.input(video_path)
            audio = stream.audio
            video = stream.video.filter('subtitles', filename=subtitle_path)
            
            out = ffmpeg.output(video, audio, output_path, **{'c:a': 'copy'})
            out.overwrite_output().run()
            
            print(f"Encoding complete: {output_path}")
            
        except ffmpeg.Error as e:
            print("An error occurred during encoding:")
            if e.stderr:
                print(e.stderr.decode('utf8'))
            raise e
