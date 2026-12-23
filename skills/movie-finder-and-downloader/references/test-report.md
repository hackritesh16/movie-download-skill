# Test report

Tested on Windows with Python 3.14 on 23 December 2026.

## Public sample

- Source page: [MDN video example](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/video)
- File: [flower.mp4](https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4)
- License context: [MDN CC0 video examples](https://github.com/mdn/interactive-examples/tree/main/live-examples/media/cc0-videos)
- Result: 1,128,375 bytes, 960 × 540, MP4, validated by the built-in MP4 structure check.
- SHA-256: `0CD83D944A6CA7822B4A8306CECC60A36E859B041F6702C6A1AD9EAD78924451`

The sample was downloaded twice to a temporary library. The second run created a numbered filename and both files had the same hash. The built-in check verifies container structure and a video track. It does not decode every frame.

To repeat from the skill directory

```sh
python scripts/download.py --title "Flower sample" --kind video --url "https://interactive-examples.mdn.mozilla.net/media/cc0-videos/flower.mp4" --source-page "https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/video" --license "CC0 sample in MDN interactive examples" --root "./sample-library"
```

## Other checks

- The skill metadata passed the skill-creator validator.
- Unit tests cover path naming, existing files, range resumption, ignored ranges, invalid responses, media structure and search ranking.
- Internet Archive catalog search returned results for Big Buck Bunny. Wikimedia Commons returned a temporary busy response during the live test, which the script reported as an error. Retry later or use another source.
- Full-frame decoding and FFmpeg remuxing were not tested because FFmpeg and ffprobe were unavailable in this environment.
