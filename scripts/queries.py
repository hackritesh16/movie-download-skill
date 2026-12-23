"""Print web search queries for an agent to discover video sources."""

import argparse

# User-supplied leads are unverified. Domain ownership and availability can change.
DOMAINS = (
    "new7.moviesdrive.cyou", "moviesdrives.bid", "filmyfly.immo", "filmyfly.ml",
    "youtube.com", "archive.org", "vimeo.com", "dailymotion.com",
    "commons.wikimedia.org", "loc.gov",
)


def make_queries(title):
    title = " ".join(title.replace('"', "").split())
    if not title:
        raise ValueError("A title is required")
    return [f'"{title}" video download', f'"{title}" official full video download'] + [
        f'site:{domain} "{title}"' for domain in DOMAINS
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("title")
    args = parser.parse_args()
    try:
        print("\n".join(make_queries(args.title)))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

