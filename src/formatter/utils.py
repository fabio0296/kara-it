import datetime

def seconds_to_ass_time(seconds: float) -> str:
    """Converts seconds to H:MM:SS.cs format for ASS."""
    td = datetime.timedelta(seconds=seconds)
    # Total seconds
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    # Centiseconds (microseconds / 10000)
    cs = int(td.microseconds / 10000)
    return f"{hours}:{minutes:02}:{secs:02}.{cs:02}"

def seconds_to_srt_time(seconds: float) -> str:
    """Converts seconds to HH:MM:SS,mmm format for SRT."""
    td = datetime.timedelta(seconds=seconds)
    total_seconds = int(td.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60
    millis = int(td.microseconds / 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"
