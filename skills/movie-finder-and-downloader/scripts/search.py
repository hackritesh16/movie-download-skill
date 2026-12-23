"""Search public video catalogs for leads. Verify permission on each source page."""

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request

from download import CONFIG, request


def get_json(base, params):
    url = base + "?" + urllib.parse.urlencode(params, doseq=True)
    with request(url) as response:
        data = json.load(response)
    if "error" in data:
        raise ValueError(data["error"].get("info", str(data["error"])))
    return data


def plain(value):
    if isinstance(value, list):
        return ", ".join(plain(v) for v in value)
    return html.unescape(re.sub(r"<[^>]*>", "", str(value or ""))).strip()


def archive(title, limit):
    phrase = title.replace("\\", "\\\\").replace('"', '\\"')
    data = get_json("https://archive.org/advancedsearch.php", {
        "q": f'mediatype:movies AND title:"{phrase}"',
        "fl[]": ["identifier", "title", "year", "language", "licenseurl"],
        "rows": limit, "output": "json",
    })
    return [{"title": plain(d.get("title")), "year": plain(d.get("year")),
             "language": plain(d.get("language")), "license": plain(d.get("licenseurl")),
             "page": "https://archive.org/details/" + urllib.parse.quote(d["identifier"], safe=""),
             "provider": "Internet Archive"}
            for d in data.get("response", {}).get("docs", []) if d.get("identifier")]


def commons(title, limit):
    data = get_json("https://commons.wikimedia.org/w/api.php", {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"filetype:video {title}", "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata",
        "iiextmetadatafilter": "LicenseShortName|LicenseUrl|Artist|DateTimeOriginal|Language",
    })
    results = []
    for page in data.get("query", {}).get("pages", {}).values():
        info = (page.get("imageinfo") or [{}])[0]
        if not info.get("mime", "").startswith("video/"):
            continue
        meta = info.get("extmetadata", {})
        def field(key):
            return plain(meta.get(key, {}).get("value"))
        results.append({"title": page.get("title", "").removeprefix("File:"),
                        "year": field("DateTimeOriginal")[:4],
                        "language": field("Language"),
                        "license": field("LicenseShortName"),
                        "license_url": field("LicenseUrl"),
                        "creator": field("Artist"), "page": info.get("descriptionurl"),
                        "media_url": info.get("url"), "height": info.get("height"),
                        "provider": "Wikimedia Commons"})
    return results


def rank(items, year, language, height):
    def score(item):
        y = str(item.get("year") or "")
        lang = str(item.get("language") or "").lower()
        h = item.get("height") or 0
        return (bool(year and y.startswith(str(year))),
                bool(language and language.lower() in lang),
                bool(height and h and h <= height), -abs(height - h) if height and h else 0)
    return sorted(items, key=score, reverse=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--title", required=True)
    p.add_argument("--year", type=int)
    p.add_argument("--language")
    p.add_argument("--height", type=int, default=1080)
    p.add_argument("--provider", choices=["all", "archive", "commons"], default="all")
    p.add_argument("--limit", type=int, default=CONFIG["catalog_limit"])
    a = p.parse_args()
    if not 1 <= a.limit <= 50 or a.height < 1:
        p.error("Limit must be 1–50 and height must be positive")
    results, errors = [], []
    for name, fn in [("archive", archive), ("commons", commons)]:
        if a.provider not in ("all", name):
            continue
        try:
            results.extend(fn(a.title, a.limit))
        except (OSError, ValueError, KeyError) as exc:
            errors.append({"provider": name, "error": str(exc)})
    print(json.dumps({"candidates": rank(results, a.year, a.language, a.height),
                      "errors": errors, "permission_verified": False},
                     indent=2, ensure_ascii=False))
    return int(bool(errors) and not results)


if __name__ == "__main__":
    sys.exit(main())
