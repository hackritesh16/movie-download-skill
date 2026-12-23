# Movie Finder and Downloader

An installable, portable `SKILL.md` package for compatible ChatGPT/Codex agents. It finds video sources, downloads direct media files and organizes verified files into a library.

## Install

In an eligible ChatGPT workspace, open **Plugins → Skills → Add → Upload from your computer** and select the ZIP package. Review the installation prompt and workspace permissions. See the [ChatGPT Skills guide](https://help.openai.com/en/articles/20001066-skills-in-chatgpt).

Extract the archive. Copy the entire `movie-finder-and-downloader` folder into the skills directory supported by your agent, or import the folder through its skill manager. For Codex, the usual location is `$CODEX_HOME/skills/` or `~/.codex/skills/`. Restart or refresh the agent if needed. Other ChatGPT environments must support custom skills and access to the package files. A chat without skill installation support can still use the instructions and scripts manually.

## Requirements and permissions

- Python 3.10 or newer. The scripts use the standard library.
- Internet access for search and downloads, and permission to write to the library directory. Windows defaults to `D:\Movies`. Edit `config.json` or pass `--root` to choose another location.
- A web search/browser tool for discovering official pages and checking permissions. Catalog search alone cannot establish download rights.
- `ffprobe` from FFmpeg is recommended for video metadata and non-MP4 validation. `ffmpeg` is needed to remux to a different container. Without ffprobe, MP4 files receive structural validation only.
- No accounts, API keys or paid services are required by the scripts. Provider terms and geographic availability still apply.

## Quick start

```sh
python scripts/search.py --title "Big Buck Bunny" --year 2008 --language en --height 1080
python scripts/download.py --help
python -m unittest discover -s tests -v
```

The agent checks source information when available and records unknown permissions as unknown. Search results are leads, not licenses. See [redirects and mirrors](references/redirects-and-mirrors.md) for browser navigation. Direct HTTPS media downloads are supported. Streaming manifests, DRM, account-only streams, paywalls and offline-only app downloads are outside the helper's scope. Downloading a video does not grant rights to redistribute it.

Movies use `Title (Year)/Title (Year).mp4`. Episodes use `Series (Year)/Season 01/Series - S01E02 - Episode title.mp4`. Existing files receive a numbered suffix. Partial files and resume metadata remain alongside the destination until completion. A changed or non-resumable source may need a fresh transfer.

See [examples](references/examples.md) and [test report](references/test-report.md). The catalog integrations use [Internet Archive](https://archive.org/advancedsearch.php) and [Wikimedia Commons](https://www.mediawiki.org/wiki/API:Search). Their metadata can be incomplete or incorrect. YouTube and official publisher searches are performed by the agent's web tools.

See the [source guide](references/websites.md) for official and openly licensed discovery sources and the checks required for each title.
