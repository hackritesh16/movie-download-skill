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

## Coverage and limits

Search queries include the user-supplied leads `new7.moviesdrive.cyou`, `moviesdrives.bid`, `filmyfly.immo` and `filmyfly.ml`, plus YouTube, Internet Archive, Vimeo, Dailymotion, Wikimedia Commons and the Library of Congress. These are search hints. They are not verified download integrations, and some may be unavailable or lack authorized files.

The [yt-dlp supported-sites list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) changes over time. Update yt-dlp to refresh local extractors. Some pages require a browser or cannot be downloaded. Protected services may offer their own offline feature. Use only content you are authorized to download.

## Tests

```sh
python -m unittest discover -s tests -v
```

