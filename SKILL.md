---
name: movie-download
description: Find and download authorized movies, videos or direct files using web search, supported sources and fallback attempts. Organize downloads under D:\Movies\Title on Windows.
---

# Find and download media

Run commands from the skill directory. Respect the current environment's filesystem permissions.

1. Identify the requested title, year, language, quality and destination. Default to 1080p and `D:\Movies\<title>` on Windows. If D: is unavailable, report it and use a destination the user specifies. On other platforms pass `--root`.
2. If web search is available, run `python scripts/queries.py "TITLE"` for search queries. Search broadly first, then use relevant site queries and alternate title spellings. Search results are leads, not verified files. The user-supplied domains in the query helper may change or be unavailable.
3. Check results for the requested title, year, language and full runtime. Prefer authorized sources. Use the provider's normal download links or supported media pages. If needed, use the browser to follow ordinary download links and inspect redirects. Never run installers or bypass DRM, paywalls, CAPTCHAs or browser security warnings.
4. Put candidate media URLs, one per line, in a UTF-8 file. Run `python scripts/try_sources.py --title "TITLE" --sources sources.txt --min-minutes 60` for a feature film. Omit or adjust the minimum for short videos. The helper checks metadata, skips mismatched titles and tries up to eight candidates by default. Set `--max-attempts` to cover the full candidate list. Add `--root` to change the destination.
5. If sources fail, search for more relevant results and try new URLs. Avoid repeating failed links indefinitely. If a verified direct file URL is unsupported by yt-dlp, use `python scripts/download_file.py "URL" --title "TITLE" --name "filename.ext"`. This saves the file without running it.
6. Verify the saved path and actual quality and audio when available. Report failures honestly. The scripts cannot access every site or guarantee a 1080p or Hindi track.

## Tools

Python 3.10+ and yt-dlp are needed for video extraction. ffmpeg may be needed to merge streams. See README.md for setup. Run `python scripts/sites.py --list` to see installed extractors or `--check URL` to inspect a video without downloading. Agents without web search can use URLs supplied by the user.

