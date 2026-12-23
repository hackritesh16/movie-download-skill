---
name: movie-download
description: Find authorized movies, episodes and videos, download available media and organize it under D:\Movies on Windows. Use for video discovery and saving requests.
---

# Find and download media

Identify the title, year, language, quality and episode details when relevant. The [website directory](skills/movie-finder-and-downloader/websites/README.md) contains unverified discovery leads grouped by site. Default to 1080p and `D:\Movies\<title>\` on Windows. Use an explicit `--root` on other platforms.

1. Search the web for the title and requested language. Start with the publisher or creator, then check relevant sources in [the source guide](skills/movie-finder-and-downloader/references/websites.md). Generate search terms with `python scripts/queries.py "TITLE" --year 2020 --language Hindi --height 1080`. Omit unknown options.
2. Search Internet Archive and Wikimedia Commons with `python skills/movie-finder-and-downloader/scripts/search.py --title "TITLE"`. Search official YouTube channels and other publisher pages with the agent's web tools. Verify the individual title, license or permission, runtime, audio and available resolution on the source page.
3. Prefer a publisher-provided file. Follow ordinary download links and redirects. Use the provider's official offline feature for protected services when available. Avoid installers, ads and misleading buttons. Do not bypass access controls or browser warnings.
4. For a verified direct file, use the packaged downloader as shown in [the package README](skills/movie-finder-and-downloader/README.md). For an authorized yt-dlp-supported URL, use `python scripts/download.py "URL" --title "TITLE" --height 1080`. For multiple verified candidates, use `python scripts/try_sources.py --title "TITLE" --sources sources.txt`. Try another authorized candidate if one fails.
5. Verify the saved path and available media properties. Report the source and permission or license, including required attribution. If no authorized download is available, provide legitimate viewing options and explain the limitation.

Python 3.10+ is required. The root yt-dlp helpers require yt-dlp and may need ffmpeg. The packaged direct downloader uses the standard library. A host must have permission to write to the destination.
