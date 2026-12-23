# Movie download skill

A portable `SKILL.md` and Python helper for downloading a single authorized video from a direct URL or a site supported by yt-dlp. The default is the best available format up to 1080p when the source reports its height. Some direct files do not report resolution.

## Setup

Install Python 3 and yt-dlp. Install ffmpeg separately if the source requires merging audio and video.

```sh
python -m pip install -U yt-dlp
```

Copy this repository folder into your agent's skills directory as `movie-download`, or point an agent that supports `SKILL.md` at this folder. Other agents can read `SKILL.md` and run the helper directly.

## Usage

From the repository directory, replace `URL` with an authorized video link.

```sh
python scripts/download.py "URL" --list-formats
python scripts/download.py "URL" --height 1080 --output downloads
python scripts/download.py "URL" --format "FORMAT_ID" --output downloads
```

The helper uses yt-dlp's normal resume behavior. It does not guarantee support for every site or audio language. Check available formats before choosing a language-specific track. A downloaded file may be MP4, MKV or another source format.

Use the official download feature for protected services. The helper does not bypass DRM or access restrictions.

## Tests

```sh
python -m unittest discover -s tests
```

## Supported sites

The helper uses the extractors included in your installed yt-dlp version. Browse the [upstream supported-sites list](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) for names and examples, including YouTube, Vimeo and Internet Archive. Support varies by URL and can change.

```sh
python scripts/sites.py --list
python scripts/sites.py --check "URL"
```

The list is generated locally from yt-dlp. The check requests metadata without downloading the video. Update yt-dlp with `python -m pip install -U yt-dlp` to refresh the available extractors. Some sites use the generic extractor and may work even if they are not listed. A successful check does not guarantee a completed download.
