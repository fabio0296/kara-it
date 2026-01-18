
---

## CLI Commands Reference

Kara-It provides both **individual step commands** for fine-grained control and an **all-in-one command** for quick processing.

> **Note**: All examples below use `poetry run`. If you've activated the Poetry shell with `poetry shell`, you can omit `poetry run`.

### Quick Start

**Generate karaoke video in one command:**
```bash
poetry run python -m src.main generate my_song.mp4
```

This will transcribe, romanize, create subtitles, and burn them into a new video file.

---

### Command Overview

| Command | Description |
|---------|-------------|
| [`generate`](#generate) | All-in-one: Complete pipeline from video to karaoke |
| [`transcribe`](#transcribe) | Step 1: Extract Japanese text with timestamps |
| [`romanize`](#romanize) | Step 2: Add Romaji to transcript |
| [`format`](#format) | Step 3: Create subtitle files (.ass/.srt/.txt) |
| [`burn`](#burn) | Step 4: Burn subtitles into video |
| [`only-karaoke`](#only-karaoke) | Extract karaoke subtitles only (no video) |

---

### `generate`

**All-in-one command** that runs the complete pipeline: transcribe → romanize → format → burn.

```bash
poetry run python -m src.main generate VIDEO [OPTIONS]
```

#### Arguments
- `VIDEO` (required) - Path to input video file

#### Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--model` | TEXT | `base` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large`. Larger models are more accurate but slower. |
| `--format` | TEXT | `ass` | Subtitle format: `ass` (karaoke), `srt` (standard), or `txt` (plain text) |
| `--karaoke` / `--no-karaoke` | FLAG | `--karaoke` | Enable/disable karaoke timing effects (`{\k}` tags). Only works with ASS format. |
| `--burn` / `--no-burn` | FLAG | `--burn` | Burn subtitles into a new video file. Use `--no-burn` to only generate subtitle files. |
| `--extract-only` | FLAG | `False` | Only extract subtitles (implies `--no-burn`). Useful for getting subtitle files without video processing. |
| `--video-format` | TEXT | `mkv` | Output video format: `mkv`, `mp4`, or `ts`. Only used when `--burn` is enabled. |
| `--demucs` / `--no-demucs` | FLAG | `--no-demucs` | Use Demucs for vocal isolation. **Slow but significantly better for music**. Recommended for songs with heavy instrumentation. |
| `--vad` / `--no-vad` | FLAG | `--no-vad` | Use Voice Activity Detection to filter non-speech segments. Can help reduce false transcriptions. |
| `--save-vocals` / `--no-save-vocals` | FLAG | `--no-save-vocals` | Save isolated vocals to a WAV file. Requires `--demucs`. Useful for debugging or reusing vocals. |

#### Examples

**Basic usage (fast):**
```bash
poetry run python -m src.main generate song.mp4
```

**High quality with vocal isolation (slow but best results):**
```bash
poetry run python -m src.main generate song.mp4 --model medium --demucs
```

**Generate subtitles only (no video burning):**
```bash
poetry run python -m src.main generate song.mp4 --no-burn
```

**Save isolated vocals for later use:**
```bash
poetry run python -m src.main generate song.mp4 --demucs --save-vocals
```

**MP4 output with plain text subtitles:**
```bash
poetry run python -m src.main generate song.mp4 --format txt --video-format mp4
```

---

### `transcribe`

**Step 1:** Transcribe audio/video to JSON with Japanese text and timestamps.

```bash
poetry run python -m src.main transcribe VIDEO [OPTIONS]
```

#### Arguments
- `VIDEO` (required) - Path to input video file

#### Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--output` | TEXT | `{video}_transcript.json` | Path to output JSON file |
| `--model` | TEXT | `base` | Whisper model size: `tiny`, `base`, `small`, `medium`, `large` |
| `--demucs` / `--no-demucs` | FLAG | `--no-demucs` | Use Demucs for vocal isolation before transcription |
| `--vad` / `--no-vad` | FLAG | `--no-vad` | Use Voice Activity Detection to filter non-speech events |
| `--save-vocals` / `--no-save-vocals` | FLAG | `--no-save-vocals` | Save isolated vocals to WAV file (requires `--demucs`) |

#### Examples

**Basic transcription:**
```bash
poetry run python -m src.main transcribe song.mp4
# Output: song_transcript.json
```

**With vocal isolation and save vocals:**
```bash
poetry run python -m src.main transcribe song.mp4 --demucs --save-vocals
# Output: song_transcript.json, song_vocals.wav
```

**Custom output path:**
```bash
poetry run python -m src.main transcribe song.mp4 --output my_transcript.json
```

---

### `romanize`

**Step 2:** Add Romaji (romanized Japanese) to an existing transcript JSON.

```bash
poetry run python -m src.main romanize INPUT_JSON [OPTIONS]
```

#### Arguments
- `INPUT_JSON` (required) - Path to transcript JSON file (from `transcribe` command)

#### Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--output` | TEXT | `{input}_romaji.json` | Path to output JSON file with Romaji |

#### Example

```bash
poetry run python -m src.main romanize song_transcript.json
# Output: song_transcript_romaji.json
```

---

### `format`

**Step 3:** Convert JSON transcript to subtitle file (.ass, .srt, or .txt).

```bash
poetry run python -m src.main format INPUT_JSON [OPTIONS]
```

#### Arguments
- `INPUT_JSON` (required) - Path to transcript JSON file with Romaji

#### Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--output` | TEXT | `{input}.{ext}` | Path to output subtitle file |
| `--format` | TEXT | `ass` | Subtitle format: `ass`, `srt`, or `txt` |
| `--karaoke` / `--no-karaoke` | FLAG | `--karaoke` | Enable karaoke timing effects (ASS only) |

#### Examples

**ASS with karaoke effects:**
```bash
poetry run python -m src.main format song_romaji.json --format ass --karaoke
# Output: song_romaji.ass
```

**SRT subtitles:**
```bash
poetry run python -m src.main format song_romaji.json --format srt
# Output: song_romaji.srt
```

**Plain text lyrics:**
```bash
poetry run python -m src.main format song_romaji.json --format txt
# Output: song_romaji.txt
```

---

### `burn`

**Step 4:** Burn subtitles into video using FFmpeg.

```bash
poetry run python -m src.main burn VIDEO SUBTITLES [OPTIONS]
```

#### Arguments
- `VIDEO` (required) - Path to input video file
- `SUBTITLES` (required) - Path to subtitle file (.ass or .srt)

#### Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--output` | TEXT | `{video}_karaoke.{format}` | Path to output video file (overrides `--video-format`) |
| `--video-format` | TEXT | `mkv` | Output video format: `mkv`, `mp4`, or `ts` |

#### Examples

**Burn ASS subtitles to MKV:**
```bash
poetry run python -m src.main burn song.mp4 song.ass
# Output: song_karaoke.mkv
```

**Burn to MP4:**
```bash
poetry run python -m src.main burn song.mp4 song.ass --video-format mp4
# Output: song_karaoke.mp4
```

**Custom output path:**
```bash
poetry run python -m src.main burn song.mp4 song.ass --output final_karaoke.mkv
```

---

### `only-karaoke`

**Shortcut command** to extract karaoke subtitles without burning to video.

Equivalent to: `generate --extract-only --format ass --karaoke`

```bash
poetry run python -m src.main only-karaoke VIDEO [OPTIONS]
```

#### Arguments
- `VIDEO` (required) - Path to input video file

#### Options

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--model` | TEXT | `base` | Whisper model size |

#### Example

```bash
poetry run python -m src.main only-karaoke song.mp4
# Output: song.ass (karaoke subtitles only)
```

---

## Advanced Workflows

### Manual Pipeline Control

For fine-grained control, run each step individually:

```bash
# Step 1: Transcribe
poetry run python -m src.main transcribe song.mp4 --demucs --output transcript.json

# Step 2: Romanize
poetry run python -m src.main romanize transcript.json --output romaji.json

# Step 3: Format
poetry run python -m src.main format romaji.json --format ass --output song.ass

# Step 4: Burn
poetry run python -m src.main burn song.mp4 song.ass --output final.mkv
```

### Handling Live Videos (Spoken Interludes)

By default, the tool transcribes **everything**, including spoken words between songs. To remove these:

1.  **Transcribe first:**
    ```bash
    poetry run python -m src.main transcribe live_video.mp4 --output transcript.json
    ```

2.  **Edit the JSON:**
    Open `transcript.json` and manually remove the segments corresponding to the spoken parts.

3.  **Continue the pipeline:**
    ```bash
    poetry run python -m src.main romanize transcript.json --output romaji.json
    poetry run python -m src.main format romaji.json --output subs.ass
    poetry run python -m src.main burn live_video.mp4 subs.ass
    ```

### Performance Tips

- **Fast processing**: Use `--model tiny` or `--model base` (default)
- **Best accuracy**: Use `--model medium` or `--model large`
- **Music with heavy instrumentation**: Always use `--demucs`
- **Clean vocal tracks**: Skip `--demucs` for faster processing
- **Debugging transcription**: Use `--save-vocals` with `--demucs` to check isolated vocals
