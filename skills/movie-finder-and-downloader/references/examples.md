# Examples

Natural-language requests for the agent include “Find the English 1080p download of Big Buck Bunny (2008)” and “Download season 1 episode 2 of this open documentary series with English subtitles.” The agent checks the source's permission and available tracks first.

```sh
python scripts/search.py --title "Big Buck Bunny" --year 2008 --language en --height 1080
python scripts/download.py --title "Episode title" --kind episode --series "Series name" --year 2020 --season 1 --episode 2 --url "https://example.org/video.mp4" --source-page "https://example.org/license" --license "CC BY 4.0" --subtitle-url "https://example.org/en.vtt" --subtitle-language en --root "D:\Movies"
```

The example.org URLs are placeholders. Use a verified publisher link. For a real public sample, see the command in [test-report.md](test-report.md).
