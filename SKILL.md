---
name: movie-download
description: Download an authorized movie or video from a direct media URL or a site supported by yt-dlp. Use when the user requests a local video file, including a preferred resolution such as 1080p.
---

# Movie download

Use the bundled script for a single authorized video. Confirm the title, URL, desired quality and destination from the request. Default to at most 1080p and a `downloads` directory in the current workspace.

1. Check that Python 3 and `yt-dlp` are available. The README lists installation commands. Merging separate audio and video streams may require `ffmpeg`.
2. Run `python scripts/download.py URL --output downloads --height 1080` from this skill directory. Quote URLs in the shell. Use `--list-formats` first when audio language or available quality matters.
3. For a specific available format, pass its selector with `--format`. Language availability depends on the source. If a page is unsupported, request an authorized direct media URL or use the provider's official download feature.
4. Wait for the command to finish. Report the saved path and actual quality when known. On failure, report the error and retry a transient failure once. Partial downloads may be resumed by rerunning the same command.

Download only content the user is authorized to save. Do not bypass DRM, paywalls, login restrictions, CAPTCHAs or browser security warnings. Do not run files obtained from download pages. Avoid ad buttons and unexpected installers.

