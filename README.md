# Movie Finder and Downloader

The complete installable ChatGPT skill is in [skills/movie-finder-and-downloader](skills/movie-finder-and-downloader/README.md). It includes catalog search, Windows library organization, resumable direct downloads, media validation, examples and a public-sample test report.

The original repository skill and scripts remain available below.

---

# Movie download skill

A portable AI skill for finding video sources, trying candidates and organizing files. On Windows the default destination is `D:\Movies\<title>`. Other platforms require `--root` or `--output`.

## Setup

Install Python 3.10+, yt-dlp and, for separate audio/video streams, ffmpeg.

```sh
python -m pip install -U yt-dlp
```

Copy this repository into your agent's skills directory as `movie-download`, or point your agent at `SKILL.md`. The agent needs its own web search or browser to discover pages. The scripts do not crawl the entire internet.

## Search and download

```sh
python scripts/queries.py "Movie Title 2025"
python scripts/sites.py --list
python scripts/sites.py --check "URL"
python scripts/download.py "URL" --title "Movie Title 2025"
```

For multiple candidates, write one URL per line in `sources.txt` and run

```sh
python scripts/try_sources.py --title "Movie Title 2025" --sources sources.txt --min-minutes 60 --max-attempts 20
```

The helper checks title and optional duration before attempting downloads. Use `--skip-title-check` only after manually verifying an opaque source. Use `--root "D:/Movies"` or another path to override the default. If a direct file is unsupported by yt-dlp

```sh
python scripts/download_file.py "DIRECT_URL" --title "Movie Title 2025" --name "movie.mkv"
```

Direct downloads resume when the server supports ranges. An optional `--sha256` checks a known checksum. Existing completed files are not overwritten.

## Website directory

Open [WEBSITE_LINKS.md](WEBSITE_LINKS.md) or download [website-links.html](website-links.html) for clickable links. See [research sources](RESEARCH_SOURCES.md) for coverage and limitations.

Browse the [website folders](skills/movie-finder-and-downloader/websites/README.md) for unverified discovery leads and their sources. The directory includes user-supplied addresses and publicly reported site names. It does not guarantee a working download.

## Coverage and limits

The query helper generates searches for official publishers, YouTube, Vimeo, Internet Archive, Wikimedia Commons, government archives and stock video sources. Use `--year`, `--language` and `--height` to refine the first query.

The [source guide](skills/movie-finder-and-downloader/references/websites.md) lists discovery sources and explains how to verify individual download permissions. The [packaged skill](skills/movie-finder-and-downloader/README.md) includes catalog search and a direct-file downloader.

The [yt-dlp supported-sites list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) describes technical support. Availability, language and resolution vary by title. Protected services may offer their own offline feature. See [redirects and mirrors](skills/movie-finder-and-downloader/references/redirects-and-mirrors.md) for user-supplied listings and file hosts.

## Tests

```sh
python -m unittest discover -s tests -v
```
