"""Generate web searches for publisher-authorized and openly licensed videos."""

import argparse

SOURCES = (
    ("youtube.com", "official"),
    ("vimeo.com", "download"),
    ("archive.org", "public domain"),
    ("commons.wikimedia.org", "video license"),
    ("loc.gov", "rights"),
    ("studio.blender.org", "open movie"),
    ("images.nasa.gov", "video"),
    ("archives.gov", "motion pictures"),
    ("dvidshub.net", "video"),
    ("europeana.eu", "rights"),
    ("dp.la", "rights"),
    ("nps.gov", "video"),
    ("pexels.com", "video license"),
    ("pixabay.com", "video license"),
)


def make_queries(title, year=None, language=None, height=None):
    title = " ".join(title.replace('"', '').split())
    if not title:
        raise ValueError("A title is required")
    if year is not None and not 1000 <= year <= 9999:
        raise ValueError("Year must have four digits")
    if height is not None and height < 1:
        raise ValueError("Height must be positive")
    phrase = f'"{title}"' + (f" {year}" if year else "")
    preferences = " ".join(str(x) for x in (language, f"{height}p" if height else None) if x)
    queries = [f"{phrase} official full video download", f"{phrase} open license video"]
    if preferences:
        queries.insert(0, f"{phrase} {preferences} official download")
    queries.extend(f"site:{domain} {phrase} {hint}" for domain, hint in SOURCES)
    return queries


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title")
    parser.add_argument("--year", type=int)
    parser.add_argument("--language")
    parser.add_argument("--height", type=int)
    args = parser.parse_args()
    try:
        print("\n".join(make_queries(args.title, args.year, args.language, args.height)))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

