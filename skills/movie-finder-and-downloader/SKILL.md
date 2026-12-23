---
name: movie-finder-and-downloader
description: Find downloadable movies, episodes, documentaries and videos from natural-language requests, then save and verify media files with the requested quality, language and organization. Use for requests to find or download video files.
---

# Movie Finder and Downloader

Turn the request into a title, year, type, season and episode if applicable, language, subtitle language, resolution, format and destination. Ask only when an ambiguity would materially change the selection. Defaults are in [config.json](config.json).

The [website directory](websites/README.md) groups reported and user-supplied sites by name. Read relevant `site.json` files as discovery leads. Entries are unverified and do not establish download permission.

For an explicitly requested adult-video search, the [adult website directory](websites/adult/README.md) contains additional unverified leads. Listings do not establish download permission.

## Find and verify

1. Start with the user's supplied listing when present. Otherwise search with the title, year, language and quality. Consult the publisher, YouTube, archives and relevant entries in the website directory. Use the agent's web search and browser tools when available. The optional catalog search is `python scripts/search.py --title "Title" --year 2020 --language en --height 1080`.
2. Open candidate pages and compare title, year, language, quality and runtime. Check the source's permission information when available. Record it as unknown if it cannot be established. Catalog entries alone do not verify a file.
3. For a user-supplied third-party listing, use [redirects and mirrors](references/redirects-and-mirrors.md). Inspect new tabs for the matching file, return from unrelated notices or ads, and try another listed mirror when one fails. Use official offline options for protected services without circumventing access controls or browser warnings.
4. Wait for a download to finish and verify the saved file. If no working candidate remains, report the blocker and available viewing options.

## Save and verify

Run the helper from the skill directory, using the media URL and its source page. Supply the known license or `unknown` when it cannot be established.

```sh
python scripts/download.py --title "Big Buck Bunny" --year 2008 --url "MEDIA_URL" --source-page "LICENSE_PAGE" --license "CC BY 3.0" --format mp4
```

For episodes add `--kind episode --season 1 --episode 2 --episode-title "Episode title"`. Use `--root` to override the configured library. On Windows the default is `D:\Movies`; other systems default to `Movies` in the current directory. The helper creates folders, preserves existing files, resumes when the server supplies a matching validator, and verifies the video before publishing the final filename.

Use `--subtitle-url` and `--subtitle-language` for an available SRT or VTT sidecar. Choose the matching audio and resolution at the source. The helper reports actual dimensions when available and rejects files over `--max-height` if specified. `--format` can request a remux when ffmpeg is installed. Read [README.md](README.md) for installation and [examples](references/examples.md) for usage.

Report the final path, size, source page, license or permission, and actual media properties. Include attribution required by the license. If the host cannot write to the requested drive, use an accessible workspace and disclose the location. If execution or web access is unavailable, provide verified links and commands the user can run.
