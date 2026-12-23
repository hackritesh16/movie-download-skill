---
name: movie-finder-and-downloader
description: Find authorized downloadable movies, episodes, documentaries and videos from natural-language requests, then save and verify media files with the requested quality, language and organization. Use for requests to find or download video files.
---

# Movie Finder and Downloader

Turn the request into a title, year, type, season and episode if applicable, language, subtitle language, resolution, format and destination. Ask only when an ambiguity would materially change the selection. Defaults are in [config.json](config.json).

The [website directory](websites/README.md) groups reported and user-supplied sites by name. Read relevant `site.json` files as discovery leads. Entries are unverified and do not establish download permission.

For an explicitly requested adult-video search, the [adult website directory](websites/adult/README.md) contains additional unverified leads. Listings do not establish download permission.

## Find and verify

1. Search the web with the title, year and requested language and quality. Check the publisher or creator's official page first, then official YouTube channels, public-domain archives, Wikimedia Commons and other sources explicitly permitting downloads. Use the agent's web search and browser tools when available. The optional catalog search is `python scripts/search.py --title "Title" --year 2020 --language en --height 1080`.
2. Open candidate pages and verify the title, edition, year, language, quality and the publisher's download permission. Catalog entries and search snippets alone do not establish permission. Check the item's license and restrictions. YouTube's in-app offline feature does not provide a portable file. Use a publisher-provided file link or the official offline option where appropriate.
3. Prefer a direct media download offered by the publisher. Follow ordinary redirects and page links. Avoid advertising buttons, unexpected installers and misleading files. Do not circumvent access controls, DRM, paywalls, CAPTCHAs or browser warnings. Do not run downloaded files.
4. If a candidate is unavailable, try another authorized source. If no authorized file is available, explain what was found and link legitimate viewing options. Do not claim a download succeeded without verification.

## Save and verify

Run the helper from the skill directory, using the verified media URL and the page that establishes permission.

```sh
python scripts/download.py --title "Big Buck Bunny" --year 2008 --url "MEDIA_URL" --source-page "LICENSE_PAGE" --license "CC BY 3.0" --format mp4
```

For episodes add `--kind episode --season 1 --episode 2 --episode-title "Episode title"`. Use `--root` to override the configured library. On Windows the default is `D:\Movies`; other systems default to `Movies` in the current directory. The helper creates folders, preserves existing files, resumes when the server supplies a matching validator, and verifies the video before publishing the final filename.

Use `--subtitle-url` and `--subtitle-language` for an authorized SRT or VTT sidecar. Choose the matching audio and resolution at the source. The helper reports actual dimensions when available and rejects files over `--max-height` if specified. `--format` can request a remux when ffmpeg is installed. Read [README.md](README.md) for installation and [examples](references/examples.md) for usage.

Report the final path, size, source page, license or permission, and actual media properties. Include attribution required by the license. If the host cannot write to the requested drive, use an accessible workspace and disclose the location. If execution or web access is unavailable, provide verified links and commands the user can run.
