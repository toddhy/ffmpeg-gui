# Video Clipper Pro

GUI for FFmpeg video trimming with an embedded VLC (`python-vlc`) player preview, timeline scrubbing, and clip-range export.

## Setup

1. Download [ffmpeg](https://ffmpeg.org/download.html) and unzip to project folder. 
2. Install **VLC Media Player** matching your Python architecture (64-bit VLC for 64-bit Python).
3. Create and populate the virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

4. Run the app (or launch `video_capture.bat`, which prefers `.venv\Scripts\python.exe`):

```powershell
.\.venv\Scripts\python.exe -u video_clipper_gui.py
```

## VLC Keyboard Shortcuts

Shortcuts are active whenever focus is not inside a text entry box (`Escape` always exits fullscreen):

- `Space` — Play / pause preview
- `Left` / `Right` — Seek `-5s` / `+5s`
- `Shift+Left` / `Shift+Right` — Seek `-1s` / `+1s`
- `Ctrl+Left` / `Ctrl+Right` — Seek `-30s` / `+30s`
- `Up` / `Down` — Increase / decrease preview volume by `5%`
- `[` / `]` — Decrease / increase playback speed (`0.25x` to `2.0x`)
- `M` — Toggle mute
- `F` / `F11` — Toggle fullscreen preview
- `Escape` — Exit fullscreen preview

## FFmpeg Export Flags

The underlying FFmpeg clip export uses these flags:

```powershell
.\ffmpeg.exe -i $input_path -ss $start -to $end -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 128k $output_file
```

Additional options (FFmpeg path, `loudnorm` volume normalization, mute `-an`, `MP4`/`GIF` format, Windows `h264_mf` GPU acceleration, and console output) are available inside the collapsible **Advanced & Console** drawer.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
