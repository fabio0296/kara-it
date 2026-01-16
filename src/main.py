import typer
import json
import os
from typing import Optional, List
from .pipeline import KaraokePipeline
from .interfaces import TranscriptSegment
from .impl import StableWhisperTranscriber, CutletRomanizer, AssFormatter, SrtFormatter
from .encoder import Encoder

app = typer.Typer(help="Kara-It: Video to Romaji Karaoke Tool")

@app.command()
def transcribe(
    video: str = typer.Argument(..., help="Path to input video file"),
    output: str = typer.Option(None, help="Path to output JSON file"),
    model: str = typer.Option("base", help="Whisper model size")
):
    """
    Step 1: Transcribe video to JSON (Japanese text & timestamps).
    """
    if not os.path.exists(video):
        typer.echo(f"Error: File '{video}' not found.", err=True)
        raise typer.Exit(code=1)

    transcriber = StableWhisperTranscriber(model_size=model)
    segments = transcriber.transcribe(video)
    
    data = [min_seg.to_dict() for min_seg in segments]
    
    if output is None:
        base_name = os.path.splitext(video)[0]
        output = f"{base_name}_transcript.json"
        
    with open(output, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    typer.echo(f"Transcription saved to: {output}")

@app.command()
def romanize(
    input_json: str = typer.Argument(..., help="Path to transcript JSON file"),
    output: str = typer.Option(None, help="Path to output JSON file")
):
    """
    Step 2: Add Romaji to the transcript JSON.
    """
    if not os.path.exists(input_json):
        typer.echo(f"Error: File '{input_json}' not found.", err=True)
        raise typer.Exit(code=1)

    with open(input_json, "r", encoding="utf-8") as f:
        data = json.load(f)
        segments = [TranscriptSegment.from_dict(d) for d in data]

    romanizer = CutletRomanizer()
    segments = romanizer.romanize(segments)
    
    out_data = [s.to_dict() for s in segments]
    
    if output is None:
        base_name = os.path.splitext(input_json)[0]
        output = f"{base_name}_romaji.json"

    with open(output, "w", encoding="utf-8") as f:
        json.dump(out_data, f, ensure_ascii=False, indent=2)
        
    typer.echo(f"Romanized transcript saved to: {output}")

@app.command()
def format(
    input_json: str = typer.Argument(..., help="Path to transcript JSON file"),
    output: str = typer.Option(None, help="Path to output subtitle file"),
    format: str = typer.Option("ass", help="Subtitle format: 'ass' or 'srt'"),
    karaoke: bool = typer.Option(True, help="Enable karaoke timing effects (ASS only)")
):
    """
    Step 3: Convert JSON transcript to subtitle file (.ass/.srt).
    """
    if not os.path.exists(input_json):
        typer.echo(f"Error: File '{input_json}' not found.", err=True)
        raise typer.Exit(code=1)

    with open(input_json, "r", encoding="utf-8") as f:
        data = json.load(f)
        segments = [TranscriptSegment.from_dict(d) for d in data]

    if format.lower() == 'ass':
        formatter = AssFormatter()
        ext = '.ass'
    else:
        formatter = SrtFormatter()
        ext = '.srt'

    content = formatter.format(segments, karaoke_mode=karaoke)

    if output is None:
        base_name = os.path.splitext(input_json)[0]
        # remove _romaji or _transcript suffix if present to avoid piling up
        base_name = base_name.replace("_romaji", "").replace("_transcript", "")
        output = f"{base_name}{ext}"

    with open(output, "w", encoding="utf-8") as f:
        f.write(content)
        
    typer.echo(f"Subtitle file saved to: {output}")

@app.command()
def burn(
    video: str = typer.Argument(..., help="Path to input video file"),
    subtitles: str = typer.Argument(..., help="Path to subtitle file"),
    output: str = typer.Option(None, help="Path to output video file (overrides --video-format)"),
    video_format: str = typer.Option("mkv", help="Output video format: 'mkv' (default) or 'mp4'")
):
    """
    Step 4: Burn subtitles into video. (Alias: only-burn)
    """
    if not os.path.exists(video):
        typer.echo(f"Error: Video '{video}' not found.", err=True)
        raise typer.Exit(code=1)
    if not os.path.exists(subtitles):
        typer.echo(f"Error: Subtitle '{subtitles}' not found.", err=True)
        raise typer.Exit(code=1)

    if video_format not in ["mkv", "mp4"]:
        typer.echo(f"Error: Invalid format '{video_format}'. Supported: mkv, mp4", err=True)
        raise typer.Exit(code=1)

    encoder = Encoder()
    
    if output is None:
        base_name = os.path.splitext(video)[0]
        output = f"{base_name}_karaoke.{video_format}"

    encoder.burn_subtitles(video, subtitles, output)
    typer.echo(f"Burned video saved to: {output}")

@app.command(name="only-burn")
def only_burn(
    video: str = typer.Argument(..., help="Path to input video file"),
    subtitles: str = typer.Argument(..., help="Path to subtitle file"),
    output: str = typer.Option(None, help="Path to output video file"),
    video_format: str = typer.Option("mkv", help="Output video format: 'mkv' or 'mp4'")
):
    """
    Alias for 'burn'. Only burn files into the video.
    """
    burn(video, subtitles, output, video_format)

@app.command()
def generate(
    video: str = typer.Argument(..., help="Path to input video file"),
    model: str = typer.Option("base", help="Whisper model size"),
    format: str = typer.Option("ass", help="Subtitle format: 'ass' or 'srt'"),
    karaoke: bool = typer.Option(True, help="Enable karaoke timing effects (ASS only)"),
    burn: bool = typer.Option(True, help="Burn subtitles into a new video file"),
    extract_only: bool = typer.Option(False, help="Only extract/format subtitles (Imply --no-burn)"),
    video_format: str = typer.Option("mkv", help="Output video format: 'mkv' (default) or 'mp4'")
):
    """
    All-in-one: Generate Romaji lyrics and subtitles for a video.
    """
    if not os.path.exists(video):
        typer.echo(f"Error: File '{video}' not found.", err=True)
        raise typer.Exit(code=1)

    if video_format not in ["mkv", "mp4"]:
        typer.echo(f"Error: Invalid format '{video_format}'. Supported: mkv, mp4", err=True)
        raise typer.Exit(code=1)

    typer.echo(f"Starting Kara-It for: {video}")
    
    # Handle overrides
    if extract_only:
        burn = False
        
    typer.echo(f"Settings: Model={model}, Format={format}, Karaoke={karaoke}, Burn={burn}, VideoOut={video_format}")

    try:
        pipeline = KaraokePipeline(model_size=model)
        output = pipeline.run(
            input_video=video,
            output_format=format,
            karaoke_mode=karaoke,
            burn_in=burn,
            video_format=video_format
        )
        typer.echo(f"Success! Output saved to: {output}")
        
    except Exception as e:
        typer.echo(f"An error occurred: {e}", err=True)
        raise typer.Exit(code=1)

@app.command(name="only-karaoke")
def only_karaoke(
    video: str = typer.Argument(..., help="Path to input video file"),
    model: str = typer.Option("base", help="Whisper model size")
):
    """
    Extract, time, and output in karaoke format (.ass with tags).
    Equivalent to: generate --extract-only --format ass --karaoke
    """
    generate(
        video=video, 
        model=model, 
        format="ass", 
        karaoke=True, 
        burn=False, 
        extract_only=True,
        video_format="mkv" # Ignored but required arg
    )

if __name__ == "__main__":
    app()
